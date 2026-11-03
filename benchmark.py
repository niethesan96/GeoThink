"""Compare classified predictions with explicit observed flood labels/coverage."""
import json
import math
from datetime import date
from pathlib import Path
from uuid import uuid4

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.features import rasterize
from rasterio.warp import reproject, transform_bounds
from rasterio.windows import Window, from_bounds


def class_values(value):
    try:
        result = {int(v.strip()) for v in str(value).split(",") if v.strip()}
    except ValueError as exc:
        raise ValueError("Class codes must be comma-separated integers") from exc
    if not result:
        raise ValueError("Specify at least one class code")
    return result


def polygons(path, crs, layer=None):
    path = Path(path)
    source = f"zip://{path}" if path.suffix.lower() == ".zip" else str(path)
    if path.suffix.lower() in {".gpkg", ".zip"} and not layer:
        import pyogrio
        layers = pyogrio.list_layers(source)
        if len(layers) > 1:
            raise ValueError("This vector dataset has multiple layers; specify the flood polygon layer name")
    data = gpd.read_file(source, **({"layer": layer} if layer else {}))
    if data.crs is None:
        raise ValueError("Reference polygons need a declared CRS")
    data = data.loc[data.geometry.notna() & ~data.geometry.is_empty].copy()
    if not data.geometry.geom_type.isin(["Polygon", "MultiPolygon"]).all() or not data.geometry.is_valid.all():
        raise ValueError("Reference must contain valid flood polygons only")
    return list(data.to_crs(crs).geometry)


def write_grid(path, values, profile, nodata):
    profile = {key: profile[key] for key in ("crs", "transform", "width", "height")}
    with rasterio.open(path, "w", driver="GTiff", count=1, dtype="uint8", nodata=nodata,
                       compress="deflate", **profile) as dst:
        dst.write(values.astype("uint8"), 1)
    return str(path)


def compare_benchmark(risk_path, reference_path, *, flood_values="1", dry_values="0",
                      prediction_values="3", coverage_path=None, complete_extent=False,
                      vector_layer=None, event_date="", source_label="Uploaded benchmark",
                      output_dir=None):
    flood_codes, dry_codes = class_values(flood_values), class_values(dry_values)
    if event_date:
        try:
            event_date = date.fromisoformat(event_date).isoformat()
        except ValueError as exc:
            raise ValueError("Reference acquisition date must be YYYY-MM-DD") from exc
    if flood_codes & dry_codes:
        raise ValueError("Flood and dry class codes must be disjoint")
    positive = class_values(prediction_values)
    if not positive <= {1, 2, 3}:
        raise ValueError("Prediction classes must be selected from 1, 2, 3")
    with rasterio.open(risk_path) as prediction:
        if prediction.crs is None:
            raise ValueError("Prediction has no CRS")
        pred = prediction.read(1)
        pred_valid = (prediction.read_masks(1) > 0) & np.isin(pred, [1, 2, 3])
        pred_profile = prediction.profile.copy()
        pred_bounds = prediction.bounds
    vector = Path(reference_path).suffix.lower() not in {".tif", ".tiff"}
    warnings = ["This compares a terrain-susceptibility threshold with an observed event extent; it is not a calibrated event flood forecast."]
    score_allowed = True
    if vector:
        profile = pred_profile.copy()
        shapes = polygons(reference_path, profile["crs"], vector_layer)
        gt = rasterize([(shape, 1) for shape in shapes], out_shape=pred.shape,
                       transform=profile["transform"], fill=0, dtype="uint8") if shapes else np.zeros(pred.shape, "uint8")
        if not gt.any() and shapes and not (coverage_path or complete_extent):
            raise ValueError("Flood polygons do not overlap the prediction at its pixel resolution")
        observed_valid = np.ones(pred.shape, dtype=bool)
        if not coverage_path and not complete_extent:
            score_allowed = False
            observed_valid = gt.astype(bool)
            warnings.append("Overlay only: upload the survey/observation AOI or confirm full-extent coverage before scoring. Outside flood polygons is not automatically observed dry land.")
        grid_description = "prediction grid (polygon reference)"
    else:
        with rasterio.open(reference_path) as reference:
            if reference.crs is None:
                raise ValueError("Reference raster has no CRS")
            if reference.transform.b or reference.transform.d:
                raise ValueError("Reproject rotated reference rasters to a north-up grid first")
            bounds = transform_bounds(pred_profile["crs"], reference.crs, *pred_bounds, densify_pts=21)
            raw_window = from_bounds(*bounds, transform=reference.transform)
            left, top = max(0, math.floor(raw_window.col_off)), max(0, math.floor(raw_window.row_off))
            right = min(reference.width, math.ceil(raw_window.col_off + raw_window.width))
            bottom = min(reference.height, math.ceil(raw_window.row_off + raw_window.height))
            if right <= left or bottom <= top:
                raise ValueError("Reference and prediction have no spatial overlap")
            if (right - left) * (bottom - top) > 25_000_000:
                raise ValueError("Reference overlap exceeds 25 million cells; clip the reference before uploading")
            window = Window(left, top, right - left, bottom - top)
            labels = reference.read(1, window=window)
            observed_valid = (reference.read_masks(1, window=window) > 0) & np.isin(labels, list(flood_codes | dry_codes))
            gt = np.isin(labels, list(flood_codes)).astype("uint8")
            profile = reference.profile.copy()
            profile.update(transform=reference.window_transform(window), width=labels.shape[1], height=labels.shape[0])
        aligned_pred = np.zeros(gt.shape, "uint8")
        aligned_valid = np.zeros(gt.shape, "uint8")
        for source, destination in ((pred, aligned_pred), (pred_valid.astype("uint8"), aligned_valid)):
            reproject(source, destination, src_transform=pred_profile["transform"], src_crs=pred_profile["crs"],
                      dst_transform=profile["transform"], dst_crs=profile["crs"], resampling=Resampling.nearest)
        pred, pred_valid = aligned_pred, aligned_valid.astype(bool)
        grid_description = "reference raster native grid, prediction resampled with nearest neighbour"
    if coverage_path:
        coverage = polygons(coverage_path, profile["crs"])
        if not coverage:
            raise ValueError("Observation coverage polygon is empty")
        observed_valid &= rasterize([(shape, 1) for shape in coverage], out_shape=gt.shape,
            transform=profile["transform"], fill=0, dtype="uint8").astype(bool)
    valid = observed_valid & pred_valid
    if not valid.any():
        raise ValueError("No jointly observed and predicted cells. Check CRS, class codes, NoData and observation AOI.")
    out = Path(output_dir) if output_dir else Path(risk_path).parent / f"benchmark_{uuid4().hex[:10]}"
    out.mkdir(parents=True, exist_ok=True)
    observed = np.where(observed_valid, gt, 255).astype("uint8")
    result = {
        "status": "scored" if score_allowed else "overlay_only", "source": source_label,
        "event_date": event_date or None, "grid": grid_description,
        "prediction_classes": sorted(positive), "flood_classes": sorted(flood_codes), "dry_classes": sorted(dry_codes),
        "joint_valid_cells": int(valid.sum()), "warnings": warnings,
        "reference_tif": write_grid(out / "observed_flood.tif", observed, profile, 255),
        "coverage_tif": write_grid(out / "observed_coverage.tif", observed_valid, profile, 0),
    }
    if not event_date:
        warnings.append("Reference event date was not supplied; verify temporal relevance before interpreting agreement.")
    if score_allowed:
        predicted = np.isin(pred, list(positive))
        flooded = gt == 1
        tp = valid & predicted & flooded
        tn = valid & ~predicted & ~flooded
        fp = valid & predicted & ~flooded
        fn = valid & ~predicted & flooded
        counts = {key: int(mask.sum()) for key, mask in (("TP", tp), ("TN", tn), ("FP", fp), ("FN", fn))}
        a, b, c, d = (counts[key] for key in ("TP", "TN", "FP", "FN"))
        ratio = lambda n, denom: round(n / denom, 6) if denom else None
        result["metrics"] = {"iou": ratio(a, a + c + d), "precision": ratio(a, a + c),
            "recall": ratio(a, a + d), "f1": ratio(2 * a, 2 * a + c + d),
            "accuracy": ratio(a + b, a + b + c + d), **counts}
        diff = np.zeros(gt.shape, "uint8")
        for code, mask in enumerate((tp, tn, fp, fn), 1):
            diff[mask] = code
        result["difference_tif"] = write_grid(out / "agreement.tif", diff, profile, 0)
        if a + d == 0:
            warnings.append("No observed flooded cells in the evaluated overlap; recall is undefined.")
    report_path = out / "benchmark_report.json"
    result["report_json"] = str(report_path)
    report_path.write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")
    return result
