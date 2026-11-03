"""Presentation of actual run data without exposing file paths as the main UI."""
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

from project_paths import OUTPUT_DIR, region_slug
from regions import CITY_AOIS
from map_workbench import list_runs, load_run


def saved_run_choices():
    result = []
    for _, run_id in list_runs():
        run = load_run(run_id)
        stamp = datetime.fromtimestamp((OUTPUT_DIR / run_id / "analysis.json").stat().st_mtime,
            timezone.utc).astimezone(timezone(timedelta(hours=5, minutes=30)))
        result.append((f"{run['region'].title()} · {stamp.strftime('%d %b, %H:%M')} IST", run_id))
    return result


def numbers(run):
    stats = run["outputs"].get("stats", {})
    total = sum(stats.get(key, 0) for key in ("high_risk_cells", "medium_risk_cells", "low_risk_cells"))
    raster_total = stats.get("total_raster_cells") or run.get("metrics_summary", {}).get("coverage", {}).get("total_cells") or total
    coverage = 100 * total / max(1, raster_total)
    return stats, total, raster_total, coverage


def metric_cards(run):
    if not run:
        return '<div class="gt-metrics">' + ''.join('<div class="gt-metric"><div class="gt-metric-label">' + label + '</div><div class="gt-metric-value">—</div><div class="gt-metric-note">Run an analysis to begin</div></div>' for label in ["Classified cells", "Mapped coverage", "High susceptibility", "Processing time"]) + '</div>'
    stats, total, raster_total, coverage = numbers(run)
    compact = f"{total / 1_000_000:.2f}M" if total >= 1_000_000 else (f"{total / 1000:.1f}k" if total >= 1000 else f"{total:,}")
    high = 100 * stats.get("high_risk_cells", 0) / max(1, total)
    cards = [("Classified cells", compact, "of the selected AOI", ""),
             ("Mapped coverage", f"{coverage:.1f}%", "of all AOI raster cells", ""),
             ("High susceptibility", f"{high:.1f}%", "of classified cells", "risk"),
             ("Processing time", f"{run.get('pipeline_time_sec', 0):.1f}s", "for this saved analysis", "")]
    return '<div class="gt-metrics">' + ''.join(f'<div class="gt-metric"><div class="gt-metric-label">{label}</div><div class="gt-metric-value {style}">{value}</div><div class="gt-metric-note">{note}</div></div>' for label,value,note,style in cards) + '</div>'


def map_heading(run):
    if not run:
        title, meta = "Your analysis workspace", "Choose a city and describe the area you want to explore"
        status = "Ready to begin"
    else:
        slug = region_slug(run["region"])
        title = escape(run["region"].title())
        state = CITY_AOIS.get(slug, {}).get("state", "Tamil Nadu" if slug in {"trichy", "chennai"} else "")
        crs = run["outputs"].get("processing_crs") or next((step["inputs"].get("target_crs", step["crs"]) for step in run["workflow"]["steps"] if step["operation"] == "reproject"), "")
        meta = escape(" · ".join(filter(None, [state, "City-centred research AOI", crs])))
        status = "Saved analysis"
    return f'<div class="gt-map-heading"><div><h2>{title}</h2><div class="gt-map-meta">{meta}</div></div><span class="gt-ready"><span class="gt-dot"></span>{status}</span></div>'


def status_badge(message="Ready. Choose a city or open a saved analysis.", mode="ready"):
    return f'<div class="gt-run-status {mode}" role="status">{escape(message)}</div>'


def overview(run):
    if not run:
        return "Choose a city, describe your question, and run an analysis. Your coverage and susceptibility summary will appear here."
    stats, total, raster_total, coverage = numbers(run)
    text = f"### Susceptibility summary\n\n{run.get('reasoning', '')}\n\n"
    text += "| Class | Raster cells | Share of classified cells |\n|---|---:|---:|\n"
    for name, key in (("High", "high_risk_cells"), ("Medium", "medium_risk_cells"), ("Low", "low_risk_cells")):
        value = stats.get(key, 0)
        text += f"| {name} | {value:,} | {100 * value / max(1, total):.1f}% |\n"
    thresholds = stats.get("hand_thresholds", {})
    text += f"\n**Coverage:** {coverage:.1f}% of the AOI raster. Unclassified cells are unknown, not dry or safe.\n\n"
    text += f"**HAND thresholds:** high ≤ {thresholds.get('low_hand', '—')} m; medium ≤ {thresholds.get('high_hand', '—')} m. "
    text += f"**Planner:** {run.get('planner_mode', 'unknown')}.\n\n"
    text += "Terrain-based susceptibility is a screening result. Compare it with a matching observed flood event before interpreting predictive accuracy."
    if run.get("hazard_mode") in {"coastal", "compound"}:
        text += " Coastal AOIs can include open water; use a land or observation boundary when evaluating exposure."
    return text


def downloadable_files(run):
    if not run:
        return []
    files = [value for value in run["outputs"].values() if isinstance(value, str) and Path(value).is_file()]
    analysis = Path(run["outputs"]["output_dir"]) / "analysis.json"
    if analysis.is_file():
        files.append(str(analysis))
    return list(dict.fromkeys(files))
