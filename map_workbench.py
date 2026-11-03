"""UI-independent map and reference-comparison operations."""
import json
import re
from pathlib import Path
from uuid import uuid4
from html import escape

from project_paths import OUTPUT_DIR
from world_map import create_interactive_map, map_iframe
from map_sources import nasa_flood_metadata, search_copernicus
from benchmark import compare_benchmark


def list_runs():
    choices = []
    paths = sorted(OUTPUT_DIR.glob("*/analysis.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    for path in paths:
        try:
            result = json.loads(path.read_text(encoding="utf-8"))
            if Path(result["outputs"]["final_output"]).is_file():
                choices.append((f"{result['region']} · {path.parent.name}", path.parent.name))
        except (ValueError, OSError, KeyError):
            continue
    return choices


def load_run(run_id):
    if not run_id or not re.fullmatch(r"[a-z0-9_]+_[a-f0-9]{12}", run_id):
        raise ValueError("Choose a completed analysis first")
    path = OUTPUT_DIR / run_id / "analysis.json"
    if not path.is_file():
        raise ValueError("Analysis no longer exists; refresh the analysis list")
    return json.loads(path.read_text(encoding="utf-8"))


def render_world_map(run_id, observation_date="", show_nasa=False, opacity=0.55):
    run = load_run(run_id)
    outputs = run["outputs"]
    path = create_interactive_map(run["region"], outputs["final_output"],
        thresholds=outputs["stats"]["hand_thresholds"], observation_date=observation_date,
        show_nasa=show_nasa, opacity=opacity,
        output_path=Path(outputs["output_dir"]) / f"world_map_{uuid4().hex[:8]}.html")
    status = f"**{run['region']}**: georeferenced prediction over street/satellite basemaps. Use the top-right controls to toggle layers and the opacity slider to see the ground beneath."
    if show_nasa:
        status += f"\n\nNASA MODIS flood composite ending **{observation_date}** is enabled. This is a visual observation layer; it does not produce benchmark scores. Clouds, missing observations and permanent water need interpretation."
    status += "\n\nPrediction coverage is bounded by its DEM. Panning the world map does not generate predictions elsewhere."
    if run.get("hazard_mode") in {"coastal", "compound"}:
        status += " Coastal DEMs can include open water classified as high susceptibility; use an appropriate land/observation AOI when evaluating exposure."
    return map_iframe(path), status, [path]


def initial_map():
    runs = list_runs()
    if not runs:
        return runs, None, "", False, "Run an analysis to place predictions on the world map.", ""
    latest, nasa, status = "", False, ""
    try:
        latest = nasa_flood_metadata()["latest"]
    except RuntimeError as exc:
        status = str(exc)
    html, message, _ = render_world_map(runs[0][1], latest, nasa)
    return runs, runs[0][1], latest, nasa, message + ("\n\n" + status if status else ""), html


def compare_uploaded(run_id, reference, flood_codes, dry_codes, prediction_classes,
                     coverage, full_extent, layer, event_date, source, show_nasa, satellite_date, opacity):
    if not reference:
        raise ValueError("Upload an observed flood GeoTIFF or polygon dataset first")
    run = load_run(run_id)
    outputs = run["outputs"]
    report = compare_benchmark(outputs["final_output"], reference,
        flood_values=flood_codes, dry_values=dry_codes, prediction_values=prediction_classes,
        coverage_path=coverage, complete_extent=full_extent, vector_layer=layer or None,
        event_date=event_date.strip(), source_label=source.strip() or Path(reference).name)
    path = create_interactive_map(run["region"], outputs["final_output"],
        thresholds=outputs["stats"]["hand_thresholds"], observation_date=satellite_date,
        show_nasa=show_nasa, opacity=opacity, reference_path=report["reference_tif"],
        coverage_path=report["coverage_tif"], difference_path=report.get("difference_tif"),
        output_path=Path(report["report_json"]).parent / "comparison_map.html")
    text = f"### Benchmark comparison: {escape(report['source'])}\n\nGrid: {report['grid']}. Joint valid cells: {report['joint_valid_cells']:,}.\n\n"
    if "metrics" in report:
        text += "| IoU | Precision | Recall | F1 | Accuracy |\n|---|---|---|---|---|\n"
        text += "| " + " | ".join("undefined" if report["metrics"][k] is None else f"{report['metrics'][k]:.3f}"
                                   for k in ("iou", "precision", "recall", "f1", "accuracy")) + " |\n\n"
        text += " · ".join(f"{k}: {report['metrics'][k]:,}" for k in ("TP", "TN", "FP", "FN"))
    for warning in report["warnings"]:
        text += f"\n\n- {warning}"
    files = [report[k] for k in ("reference_tif", "coverage_tif", "difference_tif", "report_json") if k in report] + [path]
    return map_iframe(path), text, files


def find_benchmarks(query):
    events = search_copernicus(query)
    if not events:
        return "No matching public flood activations were returned by the Copernicus API. Try a country or another event name; the catalog is not a complete global flood archive."
    rows = ["| Event | Date | Countries | Metadata |", "|---|---|---|---|"]
    for event in events[:40]:
        code = str(event["code"])
        name = escape(str(event["name"])).replace("|", " ").replace("\n", " ")
        countries = escape(str(event["countries"])).replace("|", " ")
        rows.append(f"| {name} ({code}) | {str(event['eventTime'])[:10]} | {countries} | [Products / AOIs](https://rapidmapping.emergency.copernicus.eu/backend/dashboard-api/public-activations/?code={code}) |")
    return "\n".join(rows) + "\n\nDownload the observed-event flood polygons and their observation AOI from the product metadata. Verify place, acquisition date and flood label definitions. A catalog match alone does not establish spatial overlap."


def render_context_layer(run, layer_path, name):
    outputs = run["outputs"]
    path = create_interactive_map(run["region"], outputs["final_output"],
        thresholds=outputs["stats"]["hand_thresholds"], vector_layers=[{"path": layer_path, "name": name}],
        output_path=Path(layer_path).parent / "context_map.html")
    return map_iframe(path), path


def building_overlay(run_id, uploaded, provider):
    if not uploaded:
        raise ValueError("Upload a building footprint extract")
    from exposure import screen_buildings
    run = load_run(run_id)
    report = screen_buildings(run, uploaded, provider)
    html, path = render_context_layer(run, report["geojson"], "Building centroid exposure")
    text = f"**{report['total_buildings']:,} buildings** screened at their projected polygon centroids. "
    text += " · ".join(f"{key}: {value:,}" for key, value in report["counts"].items())
    text += "\n\n" + report["warning"] + " The map displays at most 10,000 footprints; the report counts the entire imported AOI."
    return html, text, [path, report["geojson"], report["report_json"]]


def microsoft_catalog(run_id):
    from exposure import microsoft_tiles, run_bounds
    rows = microsoft_tiles(run_bounds(load_run(run_id)))
    lines = ["| Country | Quadkey | Download |", "|---|---|---|"]
    for row in rows[:40]:
        lines.append(f"| {row.get('Location', '')} | {row.get('QuadKey', '')} | [Microsoft tile]({row.get('Url', '')}) |")
    return "\n".join(lines) + "\n\nMicrosoft Global ML Building Footprints, CDLA-Permissive-2.0. Select a returned country/quadkey to download and screen (maximum 150 MB per tile), or upload a clipped extract."


def microsoft_overlay(run_id, quadkey, country):
    from exposure import download_microsoft_tile
    run = load_run(run_id)
    report = download_microsoft_tile(run, quadkey.strip(), country.strip())
    html, path = render_context_layer(run, report["geojson"], "Microsoft building centroid exposure")
    return html, json.dumps(report, indent=2), [path, report["geojson"], report["report_json"]]


def osm_overlay(run_id, bounds_text):
    from exposure import fetch_osm_waterways, run_bounds
    from shapely.geometry import box
    run = load_run(run_id)
    try:
        bounds = [float(value) for value in bounds_text.split(",")]
        if len(bounds) != 4 or not (-180 <= bounds[0] < bounds[2] <= 180 and -90 <= bounds[1] < bounds[3] <= 90):
            raise ValueError()
    except ValueError as exc:
        raise ValueError("Enter west,south,east,north in longitude/latitude") from exc
    if not box(*bounds).intersects(box(*run_bounds(run))):
        raise ValueError("Waterway AOI does not intersect the selected prediction")
    from regions import CITY_AOIS
    from project_paths import region_slug
    slug = region_slug(run["region"])
    state = CITY_AOIS.get(slug, {}).get("state")
    prefer_local = state == "Tamil Nadu" or slug in {"trichy", "chennai"}
    data = fetch_osm_waterways(bounds, prefer_local=prefer_local)
    folder = Path(run["outputs"]["output_dir"]) / f"osm_{uuid4().hex[:8]}"
    folder.mkdir()
    target = folder / "waterways.geojson"
    target.write_text(json.dumps(data), encoding="utf-8")
    html, path = render_context_layer(run, target, "OpenStreetMap observed waterways")
    return html, f"{len(data['features'])} OSM river/stream/canal features. © OpenStreetMap contributors, ODbL. Local extracts are preferred when available (snapshot date may be unknown); otherwise Overpass is queried. These are mapped waterways, not observed flood extents.", [path, str(target)]


def render_audit(run_id):
    from provenance import export_provenance
    run = load_run(run_id)
    paths = export_provenance(run)
    svg = Path(paths["workflow_dag"]).read_text(encoding="utf-8")
    audit = json.loads(Path(paths["provenance_json"]).read_text(encoding="utf-8"))
    return '<div style="max-height:550px;overflow:auto">' + svg + '</div>', audit
