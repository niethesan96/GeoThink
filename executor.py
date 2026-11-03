# executor.py
import numpy as np
import rasterio
import rasterio.warp as warp
from rasterio.enums import Resampling
from pathlib import Path
from typing import Optional
from schemas import GISWorkflow, GISOperation
from scipy import ndimage

from project_paths import DATA_DIR, OUTPUT_DIR, region_slug
from uuid import uuid4
import json
import os
import time
from datetime import datetime, timezone

OUTPUT_DIR.mkdir(exist_ok=True)


def _find_latest_risk_raster(output_dir: Path = OUTPUT_DIR) -> Optional[Path]:
    """
    Find the most recent flood risk raster, accounting for Windows
    file-lock fallbacks (_tmp.tif suffixes).

    Checks in priority order:
    1. flood_risk_clipped.tif (clipped to boundary)
    2. flood_risk.tif (canonical name)
    3. flood_risk_tmp.tif (Windows lock fallback)
    4. Any flood_risk_*.tif (other temp fallbacks)

    Returns None if no risk raster found.
    """
    candidates = [
        output_dir / "flood_risk_clipped.tif",
        output_dir / "flood_risk.tif",
        output_dir / "flood_risk_tmp.tif",
    ]

    for p in candidates:
        if p.exists():
            return p

    # Fallback: any flood_risk_*.tif
    fallbacks = sorted(output_dir.glob("flood_risk_*.tif"), 
                       key=lambda p: p.stat().st_mtime, reverse=True)
    if fallbacks:
        return fallbacks[0]

    return None


def _safe_remove(path: Path):
    """
    Attempt to delete a file, silently ignoring errors.
    On Windows, GDAL raises PermissionError when it tries to unlink
    a previously-written GeoTIFF that is still referenced by the OS.
    Writing to a temp path and then replacing sidesteps this entirely.
    """
    try:
        if path.exists():
            path.unlink()
    except (PermissionError, OSError):
        pass


def _safe_out_path(desired: Path) -> Path:
    """
    Return a path that is safe to pass to rasterio.open(..., "w").

    Strategy on Windows: rasterio/GDAL holds file locks even after the
    context manager closes. Rather than trying to unlink the existing file
    (which raises PermissionError on Windows), we always write to a unique
    temp path in the same directory and then attempt an atomic rename back
    to the desired name once the write is complete.

    Callers do NOT need to check for _tmp suffixes because the rename is
    handled here via _finalize_out_path().
    """
    import uuid
    stem   = desired.stem
    suffix = desired.suffix
    # Always write to a new unique sibling — never touch an existing file
    tmp = desired.parent / f"{stem}_{uuid.uuid4().hex[:8]}{suffix}"
    return tmp


def _finalize_out_path(tmp: Path, desired: Path) -> Path:
    """
    Rename tmp → desired after a successful write.
    If the rename fails (Windows still holding the old lock), silently
    keep the tmp path and return it so callers always get a valid path.
    """
    _safe_remove(desired)
    try:
        tmp.rename(desired)
        return desired
    except (PermissionError, OSError):
        return tmp

class WorkflowExecutionError(RuntimeError):
    def __init__(self, step, cause, context, completed_steps):
        super().__init__(f"Step {step.step_id} ({step.operation.value}) failed: {cause}")
        self.failed_step_id = step.step_id
        self.failed_operation = step.operation.value
        self.context = dict(context)
        self.completed_steps = list(completed_steps)


async def execute_workflow(workflow: GISWorkflow, dispatch_override=None, initial_context=None, completed_steps=None) -> dict:
    """
    Execute every step in a validated workflow sequentially.
    Each step's outputs are stored in `context` and passed
    as inputs to the next step that needs them.
    """
    context = dict(initial_context or {})
    context.setdefault("region", region_slug(workflow.region))
    context.setdefault("engine", os.getenv("GEOTHINK_ENGINE", "auto"))
    if context["engine"] == "auto":
        from whitebox_engine import whitebox_binary
        context["engine"] = "whitebox" if whitebox_binary() else "numpy"
    if context["engine"] not in {"numpy", "whitebox"}:
        raise ValueError("GEOTHINK_ENGINE must be auto, numpy or whitebox")
    context.setdefault("output_dir", str(OUTPUT_DIR / f"{context['region']}_{uuid4().hex[:12]}"))
    Path(context["output_dir"]).mkdir(parents=True, exist_ok=True)
    cot_log = []
    events = list(context.get("_execution_events", []))
    context["_execution_events"] = events
    completed_steps = list(completed_steps or [])

    print(f"\n[Executor] Starting execution: {len(workflow.steps)} steps")

    for step in workflow.steps:
        if step.step_id in completed_steps:
            continue
        print(f"[Executor] Step {step.step_id}: {step.operation.value}")
        cot_log.append(
            f"Step {step.step_id} ({step.operation.value}): {step.description}"
        )

        try:
            started = time.monotonic()
            dispatch_fn = dispatch_override if dispatch_override else _dispatch
            result = dispatch_fn(step, context)
            context.update(result)
            completed_steps.append(step.step_id)
            events.append({"step_id": step.step_id, "operation": step.operation.value,
                "status": "succeeded", "timestamp": datetime.now(timezone.utc).isoformat(),
                "duration_seconds": round(time.monotonic() - started, 4),
                "inputs": step.inputs, "outputs": result})
            print(f"[Executor] Step {step.step_id} done → {result}")

        except Exception as e:
            events.append({"step_id": step.step_id, "operation": step.operation.value,
                "status": "failed", "timestamp": datetime.now(timezone.utc).isoformat(),
                "error": str(e), "inputs": step.inputs})
            error_msg = f"Step {step.step_id} ({step.operation.value}) failed: {e}"
            print(f"[Executor] ERROR: {error_msg}")
            raise WorkflowExecutionError(step, e, context, completed_steps) from e

    print(f"[Executor] All steps complete")
    return {
        "status":  "success",
        "region":  workflow.region,
        "cot_log": cot_log,
        "outputs": {k: v for k, v in context.items() if not k.startswith("_")},
        "workflow": workflow.model_dump(mode="json"),
        "execution_events": events,
    }


def _dispatch(step, context: dict) -> dict:
    """
    Route each step to the correct function.
    Returns a dict of output key → file path.
    """

    op = step.operation

    if op == GISOperation.FETCH_DEM:
        return _fetch_dem(step, context)

    elif op == GISOperation.REPROJECT:
        return _reproject(step, context)

    elif op == GISOperation.CLIP_TO_BOUNDARY:
        return _clip_to_boundary(step, context)

    elif op == GISOperation.GENERATE_HILLSHADE:
        return _hillshade(step, context)

    elif op == GISOperation.FILL_DEPRESSIONS:
        return _fill_depressions(step, context)

    elif op == GISOperation.FLOW_DIRECTION:
        return _flow_direction(step, context)

    elif op == GISOperation.FLOW_ACCUMULATION:
        return _flow_accumulation(step, context)

    elif op == GISOperation.EXTRACT_STREAMS:
        return _extract_streams(step, context)

    elif op == GISOperation.HAND_ANALYSIS:
        return _hand_analysis(step, context)

    elif op == GISOperation.THRESHOLD_CLASSIFY:
        return _threshold_classify(step, context)

    elif op == GISOperation.VECTOR_OVERLAY:
        return _vector_overlay(step, context)

    elif op == GISOperation.EXPORT_RESULT:
        return _export_result(step, context)

    else:
        raise NotImplementedError(f"Operation {op.value} is not supported by the local engine")


# ─────────────────────────────────────────────
# Individual step implementations
# ─────────────────────────────────────────────

def _fetch_dem(step, context):
    """
    In a full system this would download from OpenTopography API.
    For the MVP we use the local dem_{region}.tif if available,
    falling back to the generic dem.tif.
    """
    # Determine region from the workflow context
    region = region_slug(context.get("region", "trichy"))

    # Try region-specific DEM first (e.g. dem_chennai.tif, dem_trichy.tif)
    dem_path = DATA_DIR / f"dem_{region}.tif"

    if not dem_path.exists():
        raise FileNotFoundError(
            f"DEM file not found at {dem_path}. "
            f"Please download a DEM for {region} and save it as "
            f"data/dem_{region}.tif (or data/dem.tif)"
        )

    with rasterio.open(dem_path) as src:
        print(f"[fetch_dem] DEM loaded: {src.width}x{src.height} "
              f"pixels, CRS={src.crs}, "
              f"bounds={src.bounds}")

    metadata_path = dem_path.with_suffix(".source.json")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8")) if metadata_path.exists() else {
        "source": "Existing local DEM; original provenance not recorded", "path": str(dem_path)}
    return {"dem_path": str(dem_path), "source_dem_path": str(dem_path), "region": region, "dem_source": metadata}


def _reproject(step, context):
    """
    Reproject the DEM to UTM Zone 44N (EPSG:32644).
    Uses _safe_out_path to avoid Windows file-lock errors when the
    output file already exists from a previous run.
    """
    src_path   = context.get("dem_path")
    target_crs = step.inputs.get("target_crs", step.crs)

    if not src_path:
        raise ValueError("reproject needs dem_path in context")

    region = context.get("region", "unknown")
    desired_path = Path(context["output_dir"]) / f"dem_reprojected_{region}.tif"
    out_path = _safe_out_path(desired_path)

    with rasterio.open(src_path) as src:
        from regions import surface_utm_crs
        expected_crs = surface_utm_crs(src)
        if target_crs != expected_crs:
            raise ValueError(f"DEM-centred projection is {expected_crs}, but the workflow requested {target_crs}")
        if str(src.crs) == target_crs:
            print(f"[reproject] Already in {target_crs}, skipping")
            return {"dem_path": src_path, "processing_crs": target_crs}

        transform, width, height = warp.calculate_default_transform(
            src.crs, target_crs,
            src.width, src.height,
            *src.bounds
        )

        profile = src.profile.copy()
        profile.update(
            crs=target_crs,
            transform=transform,
            width=width,
            height=height,
            nodata=-9999,
            dtype="float32"
        )

        with rasterio.open(out_path, "w", **profile) as dst:
            warp.reproject(
                source=rasterio.band(src, 1),
                destination=rasterio.band(dst, 1),
                src_crs=src.crs,
                dst_crs=target_crs,
                resampling=Resampling.bilinear
            )

    out_path = _finalize_out_path(out_path, desired_path)
    print(f"[reproject] Reprojected to {target_crs} → {out_path}")
    return {"dem_path": str(out_path), "processing_crs": target_crs}


def _read_surface(path):
    with rasterio.open(path) as src:
        values = src.read(1).astype(np.float64)
        valid = (src.read_masks(1) > 0) & np.isfinite(values)
        return values, valid, src.profile.copy()


def _write_surface(context, filename, values, profile, nodata, dtype):
    path = Path(context["output_dir"]) / filename
    profile.update(dtype=dtype, nodata=nodata, count=1)
    with rasterio.open(path, "w", **profile) as dst:
        dst.write(values.astype(dtype), 1)
    return str(path)


def _fill_depressions(step, context):
    from hydrology import priority_flood
    values, valid, profile = _read_surface(context["dem_path"])
    if not valid.any():
        raise ValueError("DEM contains no valid elevation cells")
    if context.get("engine") == "whitebox":
        from whitebox_engine import fill_with_whitebox
        whitebox_path = fill_with_whitebox(context["dem_path"], context["output_dir"])
        values, valid, profile = _read_surface(whitebox_path)
        if not valid.any():
            raise ValueError("WhiteboxTools produced no valid filled elevation cells")
        return {"filled_dem_path": whitebox_path,
            "conditioning": json.loads(Path(context["output_dir"], "conditioning.json").read_text(encoding="utf-8"))}
    filled, parents = priority_flood(values, valid)
    filled[~valid] = -9999
    context["_flat_direction"] = parents
    return {"filled_dem_path": _write_surface(context, "dem_filled.tif", filled,
                                               profile, -9999, "float32")}


def _flow_direction(step, context):
    if context.get("engine") == "whitebox":
        from whitebox_engine import run_whitebox
        path = run_whitebox("D8Pointer", {"dem": context["filled_dem_path"]},
            context["output_dir"], "flow_direction.tif", ("--esri_pntr",))
        return {"flow_dir_path": path}
    from hydrology import flow_direction, priority_flood
    values, valid, profile = _read_surface(context["filled_dem_path"])
    parents = context.get("_flat_direction")
    if parents is None:
        _, parents = priority_flood(values, valid)
    transform = profile["transform"]
    direction = flow_direction(values, valid, parents, abs(transform.a), abs(transform.e))
    # 0 denotes a valid outlet. 255 denotes NoData.
    direction[~valid] = 255
    return {"flow_dir_path": _write_surface(context, "flow_direction.tif", direction,
                                             profile, 255, "uint8")}


def _flow_accumulation(step, context):
    if context.get("engine") == "whitebox":
        from whitebox_engine import run_whitebox
        path = run_whitebox("D8FlowAccumulation", {"input": context["flow_dir_path"]},
            context["output_dir"], "flow_accumulation.tif", ("--pntr", "--esri_pntr", "--out_type=cells"))
        return {"flow_acc_path": path}
    from hydrology import accumulation
    values, valid, profile = _read_surface(context["flow_dir_path"])
    counts = accumulation(values, valid)
    counts[~valid] = -1
    return {"flow_acc_path": _write_surface(context, "flow_accumulation.tif", counts,
                                             profile, -1, "int32")}


def _extract_streams(step, context):
    """
    Extract stream network by thresholding flow accumulation.
    """
    flow_acc_path = context.get("flow_acc_path")
    if not flow_acc_path:
        raise ValueError("extract_streams needs flow_acc_path in context")

    desired_path = Path(context["output_dir"]) / "streams.tif"
    out_path = _safe_out_path(desired_path)

    with rasterio.open(flow_acc_path) as src:
        accumulation = src.read(1)
        profile      = src.profile.copy()

    # Choose an automatic threshold from contributing-area distribution.
    max_acc = int(accumulation.max())
    # Target: cells in top 5% of accumulation range → dense enough network
    # for smooth HAND, but still meaningful drainage paths
    flat_terrain = max_acc < 500  # coastal/flat DEM heuristic
    if flat_terrain:
        # On flat terrain use percentile-based threshold for dense network
        valid_acc = accumulation[accumulation > 0]
        default_threshold = max(1, int(np.percentile(valid_acc, 85))) if len(valid_acc) > 0 else 1
    else:
        default_threshold = max(5, min(500, max_acc // 20))
    threshold = float(step.inputs.get("threshold", default_threshold))
    if not np.isfinite(threshold) or threshold <= 0:
        raise ValueError("Stream threshold must be a positive number")
    print(f"[extract_streams] max_acc={max_acc}, flat_terrain={flat_terrain}, threshold={threshold}")

    streams = ((accumulation >= threshold) & (accumulation > 0)).astype(np.uint8)

    # Auto-fallback: keep halving until at least 0.5% of cells are streams
    while "threshold" not in step.inputs and streams.sum() < int((accumulation > 0).sum()) * 0.005 and threshold > 1:
        threshold = max(1, threshold // 2)
        streams = ((accumulation >= threshold) & (accumulation > 0)).astype(np.uint8)
        print(f"[extract_streams] Too few streams ({streams.sum()}), lowering threshold to {threshold}")

    streams[accumulation < 0] = 255
    profile.update(dtype=rasterio.uint8, nodata=255)
    with rasterio.open(out_path, "w", **profile) as dst:
        dst.write(streams, 1)

    stream_cells = int((streams == 1).sum())
    out_path = _finalize_out_path(out_path, desired_path)
    print(f"[extract_streams] Found {stream_cells} stream cells "
          f"(threshold={threshold}) → {out_path}")
    return {"streams_path": str(out_path), "stream_threshold": threshold}


def _hand_analysis(step, context):
    if context.get("engine") == "whitebox":
        from whitebox_engine import run_whitebox
        path = run_whitebox("ElevationAboveStream", {"dem": context["filled_dem_path"], "streams": context["streams_path"]},
            context["output_dir"], "hand.tif")
        return {"hand_path": path}
    from hydrology import hand
    elevation, valid, profile = _read_surface(context["filled_dem_path"])
    direction, flow_valid, _ = _read_surface(context["flow_dir_path"])
    streams, stream_valid, _ = _read_surface(context["streams_path"])
    values = hand(elevation, direction, streams == 1, valid & flow_valid & stream_valid)
    return {"hand_path": _write_surface(context, "hand.tif", values, profile, -9999, "float32")}


def _threshold_classify(step, context):
    """
    Classify flood risk using HAND values.

    Risk levels:
      3 = High risk   (HAND < low_hand)
      2 = Medium risk (low_hand <= HAND <= high_hand)
      1 = Low risk    (HAND > high_hand)
    """
    hand_path = context.get("hand_path")

    if not hand_path:
        raise ValueError("threshold_classify requires drainage-based HAND; elevation is not a substitute")

    # ── THRESHOLD RESOLUTION (priority order) ──────────────────────────
    # 1. Explicit step inputs (LLM-planned, highest priority)
    # 2. Hazard thresholds injected by HazardClassifier via context
    #    (coastal=0.5–1.5m, plains=0.5–2.0m, mountainous=2.0–5.0m)
    # 3. Hardcoded defaults (lowest priority)
    hazard_thresholds = context.get("hazard_thresholds", {})
    hazard_mode = context.get("hazard_mode", "unknown")

    default_low  = hazard_thresholds.get("low_hand",  2.0)
    default_high = hazard_thresholds.get("high_hand", 5.0)

    low_hand  = step.inputs.get("low_hand",  default_low)
    high_hand = step.inputs.get("high_hand", default_high)

    if not (0 <= low_hand < high_hand) or not np.isfinite(high_hand):
        raise ValueError("HAND thresholds must satisfy 0 <= low_hand < high_hand")

    if hazard_thresholds:
        print(f"[threshold_classify] Using {hazard_mode.upper()} hazard thresholds: "
              f"high<{low_hand}m | medium {low_hand}–{high_hand}m | low>{high_hand}m")
    else:
        print(f"[threshold_classify] Using default thresholds: "
              f"high<{low_hand}m | medium {low_hand}–{high_hand}m | low>{high_hand}m")

    region = context.get("region", "unknown")
    desired_path = Path(context["output_dir"]) / f"flood_risk_{region}.tif"
    out_path = _safe_out_path(desired_path)

    with rasterio.open(hand_path) as src:
        hand = src.read(1).astype(np.float32)
        nodata = src.nodata if src.nodata is not None else -9999
        profile = src.profile.copy()

    risk = np.zeros_like(hand, dtype=np.uint8)

    # HAND-based classification (lower HAND = higher flood risk)
    valid = np.isfinite(hand) & (hand != nodata) & (hand >= 0)
    risk[valid & (hand > high_hand)] = 1  # Low risk
    risk[valid & (hand > low_hand) & (hand <= high_hand)] = 2  # Medium risk
    risk[valid & (hand <= low_hand)] = 3  # High risk

    profile.update(dtype=rasterio.uint8, nodata=0)
    with rasterio.open(out_path, "w", **profile) as dst:
        dst.write(risk, 1)

    high = int((risk == 3).sum())
    medium = int((risk == 2).sum())
    low = int((risk == 1).sum())
    out_path = _finalize_out_path(out_path, desired_path)
    print(f"[threshold_classify] HAND-based risk map → {out_path}")
    print(f"  High risk   (HAND 0-{low_hand}m):   {high:,} cells")
    print(f"  Medium risk (HAND {low_hand}-{high_hand}m): {medium:,} cells")
    print(f"  Low risk    (HAND >{high_hand}m):    {low:,} cells")

    return {
        "risk_raster": str(out_path),
        "stats": {
            "high_risk_cells": high,
            "medium_risk_cells": medium,
            "low_risk_cells": low,
            "hazard_mode": hazard_mode,
            "hand_thresholds": {
                "low_hand": low_hand,
                "high_hand": high_hand,
            },
        }
    }


def _vector_overlay(step, context):
    """
    Overlay the flood risk raster with a vector boundary.
    """
    import geopandas as gpd
    from rasterio.mask import mask
    from shapely.geometry import mapping

    risk_path    = context.get("risk_raster")
    boundary_path = step.inputs.get(
        "boundary_path",
        str(DATA_DIR / "tamilnadu/gis_osm_places_a_free_1.shp")
    )
    place_name = step.inputs.get("place_name", context.get("region", "Trichy"))
    if place_name.lower() == "trichy":
        place_name = "Tiruchirappalli"

    if not risk_path:
        raise ValueError("vector_overlay needs risk_raster in context")

    if not Path(boundary_path).exists():
        raise FileNotFoundError(f"Boundary file not found: {boundary_path}")

    desired_path = Path(context["output_dir"]) / "flood_risk_clipped.tif"
    out_path = _safe_out_path(desired_path)

    gdf = gpd.read_file(boundary_path)
    print(f"[vector_overlay] Loaded {len(gdf)} features from shapefile")
    print(f"[vector_overlay] Columns: {list(gdf.columns)}")

    if "name" in gdf.columns:
        trichy = gdf[gdf["name"].str.contains(
            place_name, case=False, na=False, regex=False
        )]
    else:
        trichy = gpd.GeoDataFrame()

    if len(trichy) == 0:
        raise ValueError(f"No boundary found for {place_name}")

    print(f"[vector_overlay] Found {len(trichy)} matching features")

    with rasterio.open(risk_path) as src:
        raster_crs = src.crs

    trichy = trichy.to_crs(raster_crs)
    if not all(trichy.geometry.geom_type.isin(["Polygon", "MultiPolygon"])):
        raise ValueError("Clipping requires polygon boundaries")

    shapes = [mapping(geom) for geom in trichy.geometry]

    with rasterio.open(risk_path) as src:
        clipped, transform = mask(src, shapes, crop=True, nodata=0)
        profile = src.profile.copy()
        profile.update(
            transform=transform,
            width=clipped.shape[2],
            height=clipped.shape[1],
            nodata=0
        )

    with rasterio.open(out_path, "w", **profile) as dst:
        dst.write(clipped)

    print(f"[vector_overlay] Clipped risk map → {out_path}")
    return {"risk_raster_clipped": str(out_path)}


def _export_result(step, context):
    risk_path = (
        context.get("risk_raster_clipped") or
        context.get("risk_raster")
    )

    if not risk_path or not Path(risk_path).exists():
        raise FileNotFoundError(
            "No flood risk raster found to export."
        )

    with rasterio.open(risk_path) as src:
        risk = src.read(1)
    context.setdefault("stats", {}).update({
        "high_risk_cells": int((risk == 3).sum()),
        "medium_risk_cells": int((risk == 2).sum()),
        "low_risk_cells": int((risk == 1).sum()),
        "unclassified_cells": int((risk == 0).sum()),
        "total_raster_cells": int(risk.size),
    })
    size_kb = Path(risk_path).stat().st_size / 1024
    print(f"[export_result] Output ready: {risk_path} ({size_kb:.1f} KB)")
    manifest = Path(context["output_dir"]) / "results.json"
    manifest.write_text(json.dumps({k: v for k, v in context.items() if not k.startswith("_")}, indent=2), encoding="utf-8")
    return {"final_output": risk_path, "manifest": str(manifest)}


def _clip_to_boundary(step, context):
    import geopandas as gpd
    from rasterio.mask import mask
    boundary = step.inputs.get("boundary_path")
    if not boundary or not Path(boundary).is_file():
        raise FileNotFoundError("clip_to_boundary requires an existing polygon boundary_path")
    with rasterio.open(context["dem_path"]) as src:
        shapes = gpd.read_file(boundary).to_crs(src.crs)
        if not shapes.geometry.geom_type.isin(["Polygon", "MultiPolygon"]).all():
            raise ValueError("Clipping requires polygon boundaries")
        data, transform = mask(src, shapes.geometry, crop=True, nodata=-9999)
        profile = src.profile.copy()
        profile.update(width=data.shape[2], height=data.shape[1], transform=transform)
    return {"dem_path": _write_surface(context, "dem_clipped.tif", data[0], profile, -9999, "float32")}


def _hillshade(step, context):
    from matplotlib.colors import LightSource
    elevation, valid, profile = _read_surface(context["dem_path"])
    surface = np.where(valid, elevation, np.nanmedian(elevation[valid]))
    transform = profile["transform"]
    shade = LightSource(azdeg=315, altdeg=45).hillshade(
        surface, dx=abs(transform.a), dy=abs(transform.e))
    values = (shade * 254 + 1).astype(np.uint8)
    values[~valid] = 0
    return {"hillshade_path": _write_surface(context, "hillshade.tif", values, profile, 0, "uint8")}
