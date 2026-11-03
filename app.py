# app.py
import gradio as gr
import asyncio
import json
import threading
import queue
from pathlib import Path
from agents import GeoThinkOrchestrator

try:
    from visual_demo import VisualDemoTracker, create_demo_mode_callback
    VISUAL_DEMO_AVAILABLE = True
except ImportError:
    VISUAL_DEMO_AVAILABLE = False

try:
    from multi_region import MultiRegionComparator, run_dual_region_analysis
    MULTI_REGION_AVAILABLE = True
except ImportError:
    MULTI_REGION_AVAILABLE = False

from map_workbench import (initial_map, list_runs, render_world_map, compare_uploaded, find_benchmarks,
    building_overlay, microsoft_catalog, microsoft_overlay, osm_overlay, render_audit)
from world_map import map_iframe

orchestrator = GeoThinkOrchestrator()


def checked_map_callback(function):
    def callback(*args):
        try:
            return function(*args)
        except Exception as exc:
            raise gr.Error(str(exc)) from exc
    return callback


def run_geothink_on_map(query, region, observation_date="", show_satellite=False, opacity=0.55):
    for event in run_geothink(query, region):
        if event[2]:
            run_id = Path(event[2]).parent.name
            try:
                html, status, maps = render_world_map(run_id, observation_date, show_satellite, opacity)
            except Exception as exc:
                html, status, maps = render_world_map(run_id)
                status += f"\n\nSatellite observations could not be enabled: {exc}"
            yield (*event, html, gr.update(choices=list_runs(), value=run_id), status, "", maps)
        else:
            yield (*event, gr.skip(), gr.skip(), gr.skip(), gr.skip(), gr.skip())


def update_world_map(*args):
    return (*render_world_map(*args), "")


def run_geothink(query: str, region: str, demo_mode: bool = True):
    if not query.strip():
        yield "Please enter a query.", "", None, "", []
        return

    log_queue  = queue.Queue()
    done_event = threading.Event()
    result_box = {}

    # Visual demo tracker
    tracker = None
    demo_callback = None
    if demo_mode and VISUAL_DEMO_AVAILABLE:
        tracker = VisualDemoTracker()
        demo_callback = create_demo_mode_callback(tracker)

    def log_cb(msg: str):
        log_queue.put(msg)
        if demo_callback:
            demo_callback(msg)

    def run_async():
        async def _run():
            try:
                result = await orchestrator.run(
                    query        = query,
                    region       = region,
                    log_callback = log_cb
                )
                result_box["result"] = result
            except Exception as e:
                result_box["error"] = str(e)
                log_cb(f"\n[ERROR] {str(e)}")
            finally:
                done_event.set()
        asyncio.run(_run())

    threading.Thread(target=run_async, daemon=True).start()

    collected_logs = []

    while not done_event.is_set():
        try:
            msg = log_queue.get(timeout=0.1)
            collected_logs.append(msg)
            demo_html = ""
            if tracker:
                demo_html = tracker.render_progress_html()
            yield "\n".join(collected_logs), "", None, demo_html, []
        except queue.Empty:
            continue

    while not log_queue.empty():
        try:
            msg = log_queue.get_nowait()
            collected_logs.append(msg)
        except queue.Empty:
            break

    if "error" in result_box:
        demo_html = ""
        if tracker and VISUAL_DEMO_AVAILABLE:
            from visual_demo import AgentStatus
            tracker.overall_status = AgentStatus.FAILED
            demo_html = tracker.render_progress_html()
        yield "\n".join(collected_logs), f"**Error:** {result_box['error']}", None, demo_html, []
        return

    result    = result_box["result"]
    cot       = result.get("cot_log", [])
    outputs   = result.get("outputs", {})
    agents    = result.get("agents_used", [])
    reasoning = result.get("reasoning", "")

    high = medium = low = 0
    import ast
    stats_raw = result.get("outputs", {}).get("stats", {})

    if isinstance(stats_raw, str):
        try:
            stats_raw = ast.literal_eval(stats_raw)
        except Exception:
            stats_raw = {}

    high   = stats_raw.get("high_risk_cells",   0) if isinstance(stats_raw, dict) else 0
    medium = stats_raw.get("medium_risk_cells",  0) if isinstance(stats_raw, dict) else 0
    low    = stats_raw.get("low_risk_cells",     0) if isinstance(stats_raw, dict) else 0
    total      = high + medium + low or 1
    
    # Get terrain info if available
    terrain_type = stats_raw.get("terrain_type", "plains") if isinstance(stats_raw, dict) else "plains"
    thresholds = stats_raw.get("hand_thresholds", {}) if isinstance(stats_raw, dict) else {}
    
    stats_text = f"""
## Results for {region} ({terrain_type.capitalize()} Terrain)

**Agents:** {' → '.join(agents)}

**Reasoning:** {reasoning}

### Flood Risk Classification (HAND)
| Risk Level | Cells | % of classified cells |
|------------|-------|------------|
| 🔴 High    | {high:,} | {100*high/total:.1f}% |
| 🟡 Medium  | {medium:,} | {100*medium/total:.1f}% |
| 🟢 Low     | {low:,} | {100*low/total:.1f}% |

### Output Files
"""
    for key, path in outputs.items():
        if key != "stats":
            stats_text += f"- `{key}`: `{path}`\n"

    # ── INTERNAL METRICS ──
    metrics_text = ""
    try:
        from metrics_evaluator import FloodRiskEvaluator

        evaluator = FloodRiskEvaluator(output_dir=outputs["output_dir"])
        report = evaluator.evaluate(region=region)

        score_emoji = "🟢" if report.overall_quality_score >= 80 else "🟡" if report.overall_quality_score >= 60 else "🔴"

        metrics_text = f"""
**Classified coverage:** {report.valid_cells:,} / {report.total_cells:,} raster cells ({report.coverage_pct}%). Unclassified cells are not observed dry or safe.

### {score_emoji} Quality Score: {report.overall_quality_score}/100 ({report.confidence_level} Confidence)

| Metric | Score | Status |
|--------|-------|--------|
| Coverage | {report.coverage_pct}% | {'✅' if report.coverage_pct > 95 else '⚠️'} |
| Hydrological Validity | {report.stream_correlation_score}/100 | {report.hydrological_validity} |
| Class Balance | {report.class_balance_score}/100 | {'✅' if report.class_balance_score > 70 else '⚠️'} |
| HAND Quality | {'✅' if report.hand_negative_pct < 5 else '❌'} | {report.hand_negative_pct}% negative |

**Terrain:** {report.terrain_type.capitalize()} | **Thresholds:** {report.threshold_low}m / {report.threshold_high}m
"""
        if report.warnings:
            metrics_text += "\n**Warnings:**\n"
            for w in report.warnings[:3]:
                metrics_text += f"- ⚠️ {w}\n"

    except Exception as e:
        print(f"[App] Metrics evaluation failed: {e}")

    stats_text += metrics_text


    # ── NEIGHBORHOOD STATS ──
    # SKIPPED: OSM neighborhood fetching disabled to prevent timeouts
    neighborhood_table = ""
    # if NEIGHBORHOOD_AVAILABLE:
    #     try:
    #         fetcher = NeighborhoodFetcher()
    #         neighborhoods = fetcher.fetch_neighborhoods(region)
    #         ...
    #     except Exception as e:
    #         print(f"[App] Neighborhood stats failed: {e}")

    stats_text += "\n**Planner:** " + result.get("planner_mode", "llm") + "\n"
    for warning in result.get("warnings", []):
        stats_text += f"\n- {warning}\n"
    stats_text += "\n### Workflow\n```json\n" + json.dumps(result.get("workflow", {}), indent=2) + "\n```\n"
    image_path = result.get("outputs", {}).get("map_image") or _generate_map(region, terrain_type, thresholds, output_dir=outputs["output_dir"], risk_raster=outputs["final_output"])

    # Build demo HTML with repair timeline and summary
    demo_html = ""
    if tracker:
        demo_html = tracker.render_progress_html()
        demo_html += tracker.render_repair_timeline()
        demo_html += tracker.render_summary_card()

    files = [value for value in outputs.values() if isinstance(value, str) and Path(value).is_file()]
    files.append(str(Path(outputs["output_dir"]) / "analysis.json"))
    yield "\n".join(collected_logs), stats_text, image_path, demo_html, files


from map_renderer import _generate_map


# ── MULTI-REGION COMPARISON ──
def run_multi_region(
    query_a: str, region_a: str,
    query_b: str, region_b: str
):
    """Run side-by-side analysis of two regions."""
    if not query_a.strip() or not query_b.strip():
        yield "Please enter queries for both regions.", "", None, ""
        return

    log_queue = queue.Queue()
    done_event = threading.Event()
    result_box = {}

    def log_cb(msg: str):
        log_queue.put(msg)

    def run_async():
        async def _run():
            try:
                comp = MultiRegionComparator()

                # Region A
                log_cb(f"\n{'='*50}")
                log_cb(f"🔄 DUAL ANALYSIS: {region_a} vs {region_b}")
                log_cb(f"{'='*50}")
                log_cb(f"\n[1/2] Analyzing {region_a}...")

                result_a = await orchestrator.run(
                    query=query_a, region=region_a, log_callback=log_cb
                )
                comp.add_result(region_a, result_a)

                # Region B
                log_cb(f"\n[2/2] Analyzing {region_b}...")
                result_b = await orchestrator.run(
                    query=query_b, region=region_b, log_callback=log_cb
                )
                comp.add_result(region_b, result_b)

                # Compare
                comparison = comp.compare_two_regions(region_a, region_b)
                comparison_text = comp.format_comparison_table(comparison)

                # Generate map
                map_path = comp.generate_side_by_side_map(region_a, region_b)

                result_box["comparison"] = comparison_text
                result_box["map"] = map_path

            except Exception as e:
                result_box["error"] = str(e)
                log_cb(f"\n[ERROR] {str(e)}")
            finally:
                done_event.set()

        asyncio.run(_run())

    threading.Thread(target=run_async, daemon=True).start()

    collected_logs = []
    while not done_event.is_set():
        try:
            msg = log_queue.get(timeout=0.1)
            collected_logs.append(msg)
            yield "\n".join(collected_logs), "", None, ""
        except queue.Empty:
            continue

    while not log_queue.empty():
        try:
            msg = log_queue.get_nowait()
            collected_logs.append(msg)
        except queue.Empty:
            break

    if "error" in result_box:
        yield "\n".join(collected_logs), f"**Error:** {result_box['error']}", None, ""
        return

    yield (
        "\n".join(collected_logs),
        result_box["comparison"],
        result_box.get("map"),
        ""
    )


def create_ui():
    from workspace_ui import build_workspace
    return build_workspace(run_geothink, run_multi_region)


if __name__ == "__main__":
    import os
    from ui_style import workspace_theme, CSS, JS
    if os.getenv("GEOTHINK_EMBEDDED_WORKER", "1") != "0":
        from jobs import start_worker
        start_worker()
    ui = create_ui()
    ui.queue(default_concurrency_limit=1).launch(
        server_name=os.getenv("GEOTHINK_HOST", "127.0.0.1"),
        server_port=int(os.getenv("GEOTHINK_PORT", "7860")),
        share=False, inbrowser=False,
        theme=workspace_theme(), css=CSS, js=JS, footer_links=[],
    )
