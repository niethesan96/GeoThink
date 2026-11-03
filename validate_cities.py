"""Reproducible multi-city integration checks using real DEMs.

These are software/data-integrity checks, not flood-accuracy benchmarks.
"""
import argparse
import asyncio
import csv
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import time

import numpy as np
import rasterio
from rasterio.warp import transform_bounds

from project_paths import DATA_DIR, OUTPUT_DIR, region_slug
from regions import CITY_AOIS, target_crs_for_region


def inspect_result(result):
    outputs = result["outputs"]
    checks = {}
    with rasterio.open(outputs["final_output"]) as src:
        risk = src.read(1)
        profile = src.profile.copy()
        checks["only_documented_classes"] = set(np.unique(risk)) <= {0, 1, 2, 3}
        checks["correct_utm_zone"] = str(src.crs) == target_crs_for_region(result["region"])
        bounds = transform_bounds(src.crs, "EPSG:4326", *src.bounds)
    grids = []
    for key in ("dem_path", "filled_dem_path", "flow_dir_path", "flow_acc_path", "streams_path", "hand_path"):
        with rasterio.open(outputs[key]) as src:
            grids.append(src.crs == profile["crs"] and src.shape == risk.shape and src.transform.almost_equals(profile["transform"]))
    checks["aligned_processing_grids"] = all(grids)
    from scipy.ndimage import binary_erosion
    with rasterio.open(outputs["flow_dir_path"]) as src:
        direction = src.read(1)
        valid_direction = src.read_masks(1) > 0
    interior = binary_erosion(valid_direction, structure=np.ones((3, 3)), border_value=0)
    interior_outlets = int(((direction == 0) & interior).sum())
    checks["no_interior_flow_sinks"] = interior_outlets == 0
    with rasterio.open(outputs["hand_path"]) as src:
        hand = src.read(1)
        valid_hand = (src.read_masks(1) > 0) & np.isfinite(hand)
    checks["finite_nonnegative_hand"] = bool(valid_hand.any() and np.all(hand[valid_hand] >= -1e-4))
    with rasterio.open(outputs["streams_path"]) as src:
        streams = (src.read(1) == 1) & (src.read_masks(1) > 0)
    checks["nonempty_drainage"] = bool(streams.any())
    common_streams = streams & valid_hand
    checks["stream_hand_zero"] = bool(common_streams.any() and np.allclose(hand[common_streams], 0, atol=1e-3))
    checks["classified_cells_exist"] = bool(np.isin(risk, [1, 2, 3]).any())
    stats = outputs["stats"]
    checks["statistics_match_raster"] = all(int((risk == code).sum()) == stats[name]
        for code, name in ((1, "low_risk_cells"), (2, "medium_risk_cells"), (3, "high_risk_cells")))
    checks["all_artifacts_exist"] = all(Path(outputs[key]).is_file() for key in
        ("final_output", "map_image", "interactive_map", "provenance_json", "workflow_dag"))
    checks["all_steps_observed"] = len([event for event in result["execution_events"] if event["status"] == "succeeded"]) == len(result["workflow"]["steps"])
    valid = risk > 0
    classified_pct = round(100 * float(valid.mean()), 3)
    return {"checks": checks, "passed": all(checks.values()), "processing_crs": str(profile["crs"]),
        "shape": list(risk.shape), "bounds_wgs84": list(bounds), "pixel_size_m": list((abs(profile["transform"].a), abs(profile["transform"].e))),
        "classified_pct": classified_pct, "classified_cells": int(valid.sum()),
        "coverage_status": "partial" if classified_pct < 95 else "near_complete",
        "coverage_warning": "Unclassified cells are not observed dry/safe. Drainage paths that exit the DEM without meeting the extracted network have no HAND class; use a larger catchment DEM and validated drainage parameters before operational interpretation." if classified_pct < 95 else None,
        "high_pct_of_classified": round(100 * int((risk == 3).sum()) / max(1, int(valid.sum())), 3),
        "stream_cells": int(streams.sum()), "hand_min": float(hand[valid_hand].min()),
        "interior_flow_outlets": interior_outlets,
        "hand_max": float(hand[valid_hand].max())}


def write_report(folder, records):
    payload = {"created": datetime.now(timezone.utc).isoformat(),
        "purpose": "Functional integration and geospatial data-integrity tests, not observed flood accuracy",
        "limitations": ["Passed means software/data-integrity checks passed; it does not imply full spatial coverage or accurate flood prediction.",
            "City rectangles are research AOIs, not official administrative boundaries.",
            "New city DEMs are blended Terrain Tiles samples, not independently verified uniform SRTM 30m.",
            "Coastal AOIs can contain open water; percentages are classified raster cells, not land exposure.",
            "No observed event ground truth was supplied, so no measured flood IoU/accuracy is claimed."],
        "runs": records}
    (folder / "city_validation.json").write_text(json.dumps(payload, indent=2, allow_nan=False), encoding="utf-8")
    fields = ["city", "state", "engine", "planner_mode", "status", "processing_crs", "classified_pct", "seconds", "output_dir", "error"]
    with (folder / "city_validation.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)
    lines = ["# South India city integration validation", "", payload["purpose"], "",
        "| City | State | Engine | Planner | CRS | Classified raster coverage | Coverage | Integrity checks | Seconds |",
        "|---|---|---|---|---|---:|---|---|---:|"]
    for row in records:
        lines.append(f"| {row['city']} | {row['state']} | {row['engine']} | {row.get('planner_mode', '')} | {row.get('processing_crs', '')} | {row.get('classified_pct', '')}% | {row.get('coverage_status', '')} | {row['status']} | {row['seconds']} |")
    lines += ["", "## Interpretation", ""] + ["- " + text for text in payload["limitations"]]
    for row in records:
        lines += ["", f"## {row['city']} / {row['engine']} / {row.get('planner_mode', '')}", "",
            f"Artifacts: `{row.get('output_dir', '')}`", "", "```json", json.dumps(row, indent=2), "```"]
    (folder / "city_validation.md").write_text("\n".join(lines), encoding="utf-8")


def render_contact_sheet(folder, records):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Patch
    from matplotlib.ticker import MaxNLocator
    selected = [row for row in records if row["status"] == "passed" and row["engine"] == "whitebox" and row["planner_mode"] == "local"]
    if not selected:
        return
    columns = 4
    rows = (len(selected) + columns - 1) // columns
    fig, axes = plt.subplots(rows, columns, figsize=(16, 4 * rows), squeeze=False)
    for ax, row in zip(axes.flat, selected):
        with rasterio.open(row["risk_raster"]) as src:
            raster = src.read(1, out_shape=(350, 350), resampling=rasterio.enums.Resampling.nearest)
            extent = [src.bounds.left, src.bounds.right, src.bounds.bottom, src.bounds.top]
        ax.imshow(raster, cmap=ListedColormap(["#e9edf1", "#2ecc71", "#f0b73e", "#df5b54"]), vmin=0, vmax=3, extent=extent)
        ax.set_title(f"{row['city']} ({row['state']})\n{row['processing_crs']} | classified {row['classified_pct']}%", fontsize=10)
        ax.tick_params(labelsize=7)
        ax.xaxis.set_major_locator(MaxNLocator(nbins=4))
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
        ax.set_xlabel("Easting (m)", fontsize=8)
        ax.set_ylabel("Northing (m)", fontsize=8)
    for ax in list(axes.flat)[len(selected):]:
        ax.set_visible(False)
    fig.legend(handles=[Patch(color=color, label=label) for color, label in
        (("#df5b54", "High susceptibility"), ("#f0b73e", "Medium"), ("#2ecc71", "Low"), ("#e9edf1", "Unclassified"))],
        loc="lower center", ncol=4)
    fig.suptitle("GeoThink: real-DEM integration checks across South Indian city AOIs", fontsize=16)
    fig.text(0.5, 0.055, "Functional tests only. Heuristic susceptibility, mixed-source DEMs, no event accuracy claim. Coastal open water is not land-masked.", ha="center", fontsize=9)
    fig.tight_layout(rect=[0, 0.09, 1, 0.94])
    fig.savefig(folder / "city_maps.png", dpi=140)
    plt.close(fig)


async def main(cities, fallback_checks=False, llm_check=False):
    from agents import GeoThinkOrchestrator
    records = []
    folder = OUTPUT_DIR / ("city_validation_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S"))
    folder.mkdir(parents=True, exist_ok=True)
    cases = [(name, "whitebox", "local") for name in cities]
    if fallback_checks:
        cases += [("bengaluru", "numpy", "local"), ("kochi", "numpy", "local")]
    if llm_check:
        cases += [("bengaluru", "whitebox", "auto")]
    for name, engine, mode in cases:
        slug = region_slug(name)
        info = CITY_AOIS.get(slug, {"name": slug.title(), "state": "Tamil Nadu"})
        os.environ["GEOTHINK_ENGINE"] = engine
        os.environ["GEOTHINK_PLANNER"] = mode
        started = time.monotonic()
        row = {"city": info["name"], "state": info["state"], "engine": engine, "requested_planner_mode": mode}
        try:
            result = await GeoThinkOrchestrator().run(f"Identify flood-prone areas near drainage in {info['name']}",
                info["name"], enable_runtime_repair=False)
            row.update(inspect_result(result))
            row.update({"status": "passed" if row["passed"] else "failed_checks", "planner_mode": result["planner_mode"],
                "output_dir": result["outputs"]["output_dir"], "risk_raster": result["outputs"]["final_output"],
                "conditioning": result["outputs"].get("conditioning"),
                "dem_source": result["outputs"]["dem_source"], "warnings": result["warnings"]})
        except Exception as exc:
            row.update({"status": "failed", "error": f"{type(exc).__name__}: {exc}"})
        row["seconds"] = round(time.monotonic() - started, 2)
        records.append(row)
        write_report(folder, records)
        print(f"CITY_RESULT {json.dumps({key:row.get(key) for key in ('city','engine','planner_mode','status','processing_crs','classified_pct','seconds','error')})}", flush=True)
    render_contact_sheet(folder, records)
    print(f"CITY_REPORT {folder}", flush=True)
    return all(row["status"] == "passed" for row in records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cities", nargs="+", default=["trichy", "chennai", *CITY_AOIS])
    parser.add_argument("--fallback-checks", action="store_true")
    parser.add_argument("--llm-check", action="store_true")
    args = parser.parse_args()
    raise SystemExit(0 if asyncio.run(main(args.cities, args.fallback_checks, args.llm_check)) else 1)
