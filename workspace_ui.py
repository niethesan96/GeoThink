"""Map-first Gradio workspace; GIS behavior stays in existing service modules."""
from pathlib import Path
from html import escape
import gradio as gr

from project_paths import DATA_DIR, region_slug
from map_workbench import (initial_map, load_run, render_world_map, compare_uploaded, find_benchmarks,
    building_overlay, microsoft_catalog, microsoft_overlay, osm_overlay, render_audit)
from ui_presenters import saved_run_choices, metric_cards, map_heading, status_badge, overview, downloadable_files


BRAND = '''<div class="gt-header"><div class="gt-brand"><div class="gt-mark" aria-hidden="true"><svg width="29" height="29" viewBox="0 0 32 32" fill="none"><path d="M4 23c7-2 3-11 12-12 7-1 5 7 12 5M4 28c12-2 5-12 14-13 5-1 5 7 10 6M4 17c5-1 4-11 13-11 8 0 6 6 11 5M12 28c5-2 2-8 8-8 4 0 3 5 8 6" stroke="#ecfaf0" stroke-width="1.6" stroke-linecap="round"/></svg></div><div><div class="gt-brand-name">GeoThink</div><div class="gt-brand-sub">Flood susceptibility workspace</div></div></div><div class="gt-header-right"><span class="gt-badge"><span class="gt-dot"></span>{cities} city AOIs loaded</span><a class="gt-new-link" id="jump-to-analysis" href="#new-analysis">New analysis ↗</a></div></div>'''


def safe(function):
    def callback(*args):
        try:
            return function(*args)
        except Exception as exc:
            raise gr.Error(str(exc)) from exc
    return callback


def build_workspace(run_analysis, run_comparison):
    _, selected, satellite_day, nasa_on, initial_status, initial_html = initial_map()
    current = load_run(selected) if selected else None
    cities = [path.stem.removeprefix("dem_").replace("_", " ").title() for path in sorted(DATA_DIR.glob("dem_*.tif"))]
    default_city = current["region"].title() if current and current["region"].title() in cities else (cities[0] if cities else "Trichy")
    benchmark_empty = "Upload an observed flood reference in the sidebar to compare its extent with the selected analysis."

    with gr.Blocks(title="GeoThink · Spatial workspace", analytics_enabled=False, fill_width=True) as demo:
        gr.HTML(BRAND.replace("{cities}", str(len(cities))), elem_id="app-header")
        with gr.Tabs(elem_id="workspace-tabs", selected="workspace"):
            with gr.Tab("Workspace", id="workspace"):
                with gr.Row(elem_id="workspace-row"):
                    with gr.Column(scale=3, min_width=280, elem_id="analysis-sidebar"):
                        with gr.Column(min_width=0, elem_classes=["gt-panel"], elem_id="new-analysis"):
                            gr.HTML('<div class="gt-kicker">START AN ANALYSIS</div>')
                            gr.Markdown("### What would you like to explore?\nDescribe a flood or drainage question for a loaded city.")
                            city = gr.Dropdown(cities, value=default_city, label="City / research AOI", allow_custom_value=True)
                            query = gr.Textbox(label="Your question", lines=3, placeholder="Find flood-prone areas near drainage in this city.", value="Find flood-prone areas near rivers and drainage")
                            run_button = gr.Button("Run analysis  →", variant="primary", size="lg", elem_id="run-analysis")
                            gr.Markdown("Research AOIs use local terrain data. City outlines are not municipal boundaries.", elem_classes=["gt-side-note"])

                        with gr.Column(min_width=0, elem_classes=["gt-panel"]):
                            gr.Markdown("### Saved analyses")
                            saved = gr.Dropdown(saved_run_choices(), value=selected, label="Open a result", filterable=True)
                            with gr.Row():
                                refresh = gr.Button("Refresh list", size="sm", elem_classes=["gt-minor-button"])
                                load_city = gr.Button("Latest for city", size="sm", elem_classes=["gt-minor-button"])

                        with gr.Accordion("Map layers", open=False):
                            gr.Markdown("Street and satellite basemaps are available inside the map's layer control.")
                            opacity = gr.Slider(0, 1, value=0.55, step=0.05, label="Susceptibility overlay opacity")
                            nasa = gr.Checkbox(value=nasa_on, label="NASA observed flood overlay")
                            satellite_date = gr.Textbox(value=satellite_day, label="Composite ending", placeholder="YYYY-MM-DD")
                            apply_layers = gr.Button("Apply map layers", elem_classes=["gt-minor-button"])
                            gr.Markdown("NASA is a dated 3-day observation composite. It is a visual layer, not an automatic accuracy score.", elem_classes=["gt-side-note"])

                        with gr.Accordion("Validate with a benchmark", open=False):
                            gr.Markdown("Upload a matching observed flood extent. Score only the area actually observed.")
                            reference = gr.File(label="Observed flood reference", file_types=[".tif", ".tiff", ".geojson", ".gpkg", ".zip"], type="filepath")
                            coverage = gr.File(label="Observation AOI (optional)", file_types=[".geojson", ".gpkg", ".zip"], type="filepath")
                            reference_name = gr.Textbox(label="Source / event name", placeholder="Dataset and flood event")
                            reference_date = gr.Textbox(label="Observation date", placeholder="YYYY-MM-DD")
                            with gr.Accordion("Class codes and coverage", open=False):
                                flooded = gr.Textbox(value="1", label="Raster flooded classes")
                                dry = gr.Textbox(value="0", label="Raster dry classes")
                                prediction = gr.Dropdown([("High only", "3"), ("High + medium", "2,3")], value="3", label="Prediction threshold")
                                vector_layer = gr.Textbox(label="Vector layer name", placeholder="For multi-layer datasets")
                                full_extent = gr.Checkbox(False, label="Polygon survey covers the entire prediction AOI")
                                gr.Markdown("Unknown raster classes are excluded. Without a survey AOI or confirmed coverage, polygons are displayed without numerical scores.", elem_classes=["gt-side-note"])
                            benchmark_button = gr.Button("Compare with observations", variant="primary")
                            with gr.Accordion("Find public datasets", open=False):
                                gr.Markdown("[NASA LANCE](https://www.earthdata.nasa.gov/global-flood-product) · [Copernicus EMS](https://mapping.emergency.copernicus.eu/)\n\nMatch acquisition date, place and class definitions before comparing.")
                                catalog_query = gr.Textbox(label="Copernicus event search", placeholder="Country or event name")
                                catalog_button = gr.Button("Search events", size="sm")
                                catalog_results = gr.Markdown()

                        with gr.Accordion("Waterways and building exposure", open=False):
                            with gr.Tabs():
                                with gr.Tab("Waterways"):
                                    bounds = gr.Textbox(label="Waterway AOI", placeholder="west,south,east,north")
                                    osm_button = gr.Button("Load mapped waterways")
                                with gr.Tab("Buildings"):
                                    buildings = gr.File(label="Building footprints", file_types=[".geojson", ".gpkg", ".geojsonl", ".ndjson", ".gz"], type="filepath")
                                    provider = gr.Textbox(value="User supplied footprints", label="Footprint source")
                                    building_button = gr.Button("Screen building centroids")
                                    ms_find = gr.Button("Find Microsoft tiles", size="sm")
                                    ms_links = gr.Markdown()
                                    ms_key = gr.Textbox(label="Microsoft quadkey")
                                    ms_country = gr.Textbox(value="India", label="Catalog country")
                                    ms_download = gr.Button("Download tile and screen")
                            gr.Markdown("Exposure is a terrain screen at building centroids. It does not measure flood damage.", elem_classes=["gt-side-note"])

                    with gr.Column(scale=9, min_width=460, elem_id="map-column"):
                        metrics = gr.HTML(metric_cards(current), elem_id="workspace-metrics")
                        heading = gr.HTML(map_heading(current), elem_id="map-heading")
                        map_view = gr.HTML(initial_html or '<div class="gt-empty">Run your first analysis to place results on the map.</div>', elem_id="world-map")
                        gr.Markdown("**Map guide** · Pan and zoom to inspect terrain. Use the layer control to switch basemaps. Susceptibility is shown only inside the analysis AOI.", elem_id="map-help")
                        indicator = gr.HTML(status_badge("Saved result loaded. Choose another analysis or start a new one." if current else "Ready. Choose a city to begin."), elem_id="run-indicator")
                        with gr.Tabs(elem_classes=["gt-detail-tabs"], selected="overview") as result_tabs:
                            with gr.Tab("Overview", id="overview"):
                                overview_text = gr.Markdown(overview(current))
                                with gr.Accordion("Map interpretation and source notes", open=False):
                                    map_notes = gr.Markdown(initial_status)
                                with gr.Accordion("Export maps and data", open=False):
                                    exports = gr.File(value=downloadable_files(current), label="Analysis files", file_count="multiple")
                                    map_exports = gr.File(label="Current map / comparison files", file_count="multiple")
                                with gr.Accordion("Static terrain map", open=False):
                                    static_map = gr.Image(value=current["outputs"].get("map_image") if current else None, type="filepath", label="Susceptibility map")
                            with gr.Tab("Benchmark results", id="benchmark"):
                                scores = gr.Markdown(benchmark_empty)
                            with gr.Tab("Context layers", id="context"):
                                context_notes = gr.Markdown("Use the sidebar to add mapped waterways or building footprint exposure.")
                            with gr.Tab("Execution log", id="log"):
                                log = gr.Textbox(label="Pipeline activity", lines=14, interactive=False, autoscroll=True, elem_classes=["gt-log"])
                                pipeline_visual = gr.HTML()

            with gr.Tab("Compare cities", id="compare"):
                with gr.Group(elem_classes=["gt-workbench-card"]):
                    gr.Markdown("## Compare two city AOIs\nRun the same question for two cities and inspect their terrain-based susceptibility. Thresholds and AOI extents can differ; this is not a ranking of observed flood damage.")
                    with gr.Row():
                        with gr.Column():
                            city_a = gr.Dropdown(cities, value="Trichy" if "Trichy" in cities else default_city, label="City A")
                            question_a = gr.Textbox(value="Find flood-prone areas near drainage", label="Question A")
                        with gr.Column():
                            city_b = gr.Dropdown(cities, value="Chennai" if "Chennai" in cities else default_city, label="City B")
                            question_b = gr.Textbox(value="Find flood-prone areas near drainage", label="Question B")
                    compare_button = gr.Button("Run city comparison", variant="primary")
                    comparison_map = gr.Image(label="City comparison", type="filepath")
                    comparison_text = gr.Markdown()
                    with gr.Accordion("Comparison activity", open=False):
                        comparison_log = gr.Textbox(lines=12, label="Activity log", elem_classes=["gt-log"])
                        comparison_visual = gr.HTML()

            with gr.Tab("Jobs & history", id="jobs"):
                with gr.Group(elem_classes=["gt-workbench-card"]):
                    gr.Markdown("## Background analyses\nQueue a question and come back to its saved result. Cancellation takes effect between processing operations.")
                    with gr.Row():
                        job_city = gr.Dropdown(cities, value=default_city, label="City")
                        job_query = gr.Textbox(value="Find flood-prone areas near drainage", label="Question", scale=3)
                    queue_button = gr.Button("Queue analysis", variant="primary")
                    job_id = gr.Textbox(label="Job ID", placeholder="Queue a job or enter an existing ID")
                    with gr.Row():
                        refresh_job = gr.Button("Refresh status")
                        cancel_job = gr.Button("Cancel job")
                        refresh_history = gr.Button("Refresh history")
                    job_details = gr.JSON(label="Job status")
                    history_table = gr.Dataframe(headers=["City", "Status", "Question", "Created (UTC)", "Job ID"], interactive=False, label="Recent jobs")
                    with gr.Accordion("Persistent record details", open=False):
                        history_details = gr.JSON()

            with gr.Tab("Audit & methods", id="audit"):
                with gr.Group(elem_classes=["gt-workbench-card"]):
                    gr.Markdown("## Follow the evidence\nInspect the selected workspace analysis: its operation dependencies, retrieved documentation, execution timings and outputs. Internal consistency scores do not establish predictive accuracy.")
                    audit_button = gr.Button("Load audit for workspace analysis", variant="primary")
                    audit_graph = gr.HTML()
                    audit_data = gr.JSON(label="Evidence and execution record")
                    with gr.Accordion("Documentation index", open=False):
                        gr.Markdown("The local FAISS index retrieves source passages from cached GIS manuals. Refreshing external manuals requires an available documentation provider.")
                        refresh_manuals_button = gr.Button("Refresh manuals and rebuild index")
                        manual_status = gr.JSON(label="Refresh outcome")
                    gr.Markdown("### Method limits\nHAND is a terrain-based susceptibility screen. It does not simulate rainfall, river discharge, flood probability, tides or storm surge. Ground-truth comparisons require observed extent data, a known acquisition date, documented classes and observation coverage. Unclassified cells remain unknown; coastal AOIs may include open water.")

        gr.HTML('<div class="gt-footer"><span>GeoThink · Natural language to auditable GIS workflows</span><span>Research prototype · SASTRA, School of Computing</span></div>', elem_id="app-footer")

        # All view changes are driven by existing saved results and service functions.
        view_outputs = [map_view, metrics, heading, overview_text, map_notes, exports, map_exports,
                        static_map, scores, context_notes, indicator]

        def open_saved(run_id, date, observed, alpha):
            run = load_run(run_id)
            html, notes, files = render_world_map(run_id, date, observed, alpha)
            return (html, metric_cards(run), map_heading(run), overview(run), notes,
                    downloadable_files(run), files, run["outputs"].get("map_image"), benchmark_empty,
                    "No context overlay selected.", status_badge("Saved analysis loaded."))

        def open_city(region, date, observed, alpha):
            choices = saved_run_choices()
            match = next((run_id for _, run_id in choices if region_slug(load_run(run_id)["region"]) == region_slug(region)), None)
            if match is None:
                raise gr.Error("No saved result for this city yet. Run an analysis to create one.")
            return (*open_saved(match, date, observed, alpha), gr.update(choices=choices, value=match))

        saved.input(safe(open_saved), [saved, satellite_date, nasa, opacity], view_outputs)
        load_city.click(safe(open_city), [city, satellite_date, nasa, opacity], view_outputs + [saved])
        refresh.click(lambda: gr.update(choices=saved_run_choices()), outputs=saved, queue=False)

        def layers(run_id, date, observed, alpha):
            html, notes, files = render_world_map(run_id, date, observed, alpha)
            return html, notes, files, benchmark_empty, status_badge("Map layers updated.")
        apply_layers.click(safe(layers), [saved, satellite_date, nasa, opacity], [map_view, map_notes, map_exports, scores, indicator])

        def benchmark_view(*args):
            html, text, files = compare_uploaded(*args)
            return html, text, files, gr.update(selected="benchmark"), status_badge("Reference overlay ready. Agreement is scored only where observations and predictions are valid.")
        benchmark_button.click(safe(benchmark_view), [saved, reference, flooded, dry, prediction,
            coverage, full_extent, vector_layer, reference_date, reference_name, nasa, satellite_date, opacity],
            [map_view, scores, map_exports, result_tabs, indicator])
        catalog_button.click(safe(find_benchmarks), [catalog_query], [catalog_results])

        def context_view(function):
            def callback(*args):
                html, text, files = function(*args)
                return html, text, files, gr.update(selected="context"), status_badge("Context overlay loaded. This layer represents mapped features or exposure, not observed flood damage.")
            return safe(callback)
        osm_button.click(context_view(osm_overlay), [saved, bounds], [map_view, context_notes, map_exports, result_tabs, indicator])
        building_button.click(context_view(building_overlay), [saved, buildings, provider], [map_view, context_notes, map_exports, result_tabs, indicator])
        ms_find.click(safe(microsoft_catalog), [saved], [ms_links])
        ms_download.click(context_view(microsoft_overlay), [saved, ms_key, ms_country], [map_view, context_notes, map_exports, result_tabs, indicator])

        def analyze(question, region, date, observed, alpha):
            if not question.strip():
                raise gr.Error("Enter a flood or drainage question first.")
            for entry in run_analysis(question, region):
                activity, details, picture, visual, files = entry
                if picture:
                    run_id_value = Path(picture).parent.name
                    try:
                        view = open_saved(run_id_value, date, observed, alpha)
                        view = (*view[:-1], status_badge("Analysis complete. Your results and exports are ready."))
                    except Exception as exc:
                        view = open_saved(run_id_value, "", False, alpha)
                        view = (*view[:-1], status_badge(f"Analysis complete. Satellite layer unavailable: {exc}"))
                    yield (*view, activity, visual, gr.update(choices=saved_run_choices(), value=run_id_value),
                        gr.update(value="Run analysis  →", interactive=True), gr.update(selected="overview"))
                else:
                    failed = details.startswith("**Error:")
                    message = "Analysis failed. Inspect the execution log for details." if failed else "Processing terrain and drainage. The current map shows the last completed analysis."
                    state = "error" if failed else "running"
                    view = [gr.skip()] * len(view_outputs)
                    view[-1] = status_badge(message, state)
                    if failed:
                        view[3] = details
                    yield (*view, activity, visual, gr.skip(),
                        gr.update(value="Run analysis  →" if failed else "Analyzing…", interactive=failed),
                        gr.update(selected="log") if failed else gr.skip())
        run_button.click(analyze, [query, city, satellite_date, nasa, opacity],
            view_outputs + [log, pipeline_visual, saved, run_button, result_tabs], show_progress="minimal")

        compare_button.click(run_comparison, [question_a, city_a, question_b, city_b],
            [comparison_log, comparison_text, comparison_map, comparison_visual])

        def queue_work(question, region):
            from jobs import submit_job
            if not question.strip() or not (DATA_DIR / f"dem_{region_slug(region)}.tif").is_file():
                raise ValueError("Enter a question and choose a city with a loaded DEM.")
            result = submit_job(question, region)
            return result["job_id"], result
        def job_status(value):
            from storage import get_repository
            record = get_repository().job(value)
            if record is None:
                raise ValueError("No job found for that ID.")
            return record
        def stop_job(value):
            from storage import get_repository
            return get_repository().cancel_job(value)
        def history():
            from storage import get_repository
            repository = get_repository()
            rows = repository.jobs()
            table = [[row["region"], row["status"], row["query"], row["created"][:19].replace("T", " "), row["job_id"]] for row in rows]
            return table, {"jobs": rows, "analyses": repository.analyses()}
        queue_button.click(safe(queue_work), [job_query, job_city], [job_id, job_details])
        refresh_job.click(safe(job_status), [job_id], [job_details], queue=False)
        cancel_job.click(safe(stop_job), [job_id], [job_details], queue=False)
        refresh_history.click(safe(history), outputs=[history_table, history_details], queue=False)
        audit_button.click(safe(render_audit), [saved], [audit_graph, audit_data])
        async def refresh_manuals():
            from rag import refresh_documentation
            return await refresh_documentation()
        refresh_manuals_button.click(refresh_manuals, outputs=[manual_status])
    return demo
