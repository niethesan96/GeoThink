# GeoThink

**Natural-language GIS workflows for flood susceptibility mapping**

[![Explore the live GeoThink demo](https://img.shields.io/badge/Explore_live_demo-087765?style=for-the-badge)](https://niethesan96.github.io/GeoThink/)

[Run locally](#run-locally) · [Validation report](reports/SOUTH_INDIA_VALIDATION.md) · [Website source](https://github.com/niethesan96/GeoThink/tree/gh-pages)

GeoThink turns a question such as *“Find flood-prone areas near rivers and drainage”* into a sequence of GIS operations. It traces water flow across a digital elevation model (DEM), identifies low-lying terrain connected to drainage, and exports a map with the workflow and parameters used to produce it.

| | Browser demo | Local application |
|---|---|---|
| Data | Eight saved city analyses | Included DEMs or your own terrain data |
| Interaction | Search by city and layer, inspect a location, adjust opacity | Run new workflows, compare cities, upload observed flood extents |
| Outputs | Interactive layers and a city summary | GeoTIFFs, maps, benchmark scores and execution records |
| Requirements | Browser with internet access | Python 3.11, no API key required for local planning |

Try **High risk in Kochi** in the [demo](https://niethesan96.github.io/GeoThink/), then switch to **Mysuru streams** and click a location to inspect its classification. The browser uses keyword filters on saved results. The Python application performs the terrain analysis.

![GeoThink workspace showing Coimbatore's classified terrain over satellite imagery](reports/ui_workspace.jpg)

## Run locally

The following commands use Git Bash on Windows with Python 3.11 installed. If you already cloned the repository, start in its root directory and skip the first two lines.

```bash
git clone https://github.com/niethesan96/GeoThink.git
cd GeoThink
py -3.11 -m venv venv
source venv/Scripts/activate
python -m pip install -r requirements.txt
python app.py
```

On macOS or Linux, create the environment with `python3.11 -m venv venv` and activate it with `source venv/bin/activate`. Windows PowerShell users can launch the installed environment with `./run.ps1`.

1. Open [the workspace](http://127.0.0.1:7860/) and select **New analysis**.
2. Choose **Mysuru**, enter *“Find flood-prone areas near rivers and drainage”*, and select **Run analysis**.
3. Inspect the map and the class breakdown in **Overview**. Open **Export maps and data** to download the rasters or **Audit & methods** to inspect the workflow.

The included DEMs and cached documentation support local analysis. Interactive basemaps, satellite observations and external catalogs require internet access.

## How the analysis works

| Stage | What GeoThink does | Implementation |
|---|---|---|
| Retrieve | Ranks cached GIS documentation using TF-IDF vectors and FAISS. | [Retrieval](rag.py), [index](doc_index.py) |
| Plan | Converts the request into a JSON workflow using a local template or an optional language model. | [Agents](agents.py), [hazard classifier](hazard_classifier.py) |
| Validate | Checks supported operations, parameter ranges, dependencies and the projection for the selected DEM. | [Schemas](schemas.py), [regions](regions.py) |
| Execute | Reprojects the DEM, fills depressions, routes D8 flow, accumulates upstream cells and extracts streams. | [Executor](executor.py), [NumPy](hydrology.py), [WhiteboxTools](whitebox_engine.py) |
| Classify and audit | Computes height above drainage, assigns classes and records parameters, timing and outputs. | [Metrics](metrics_evaluator.py), [provenance](provenance.py) |

### Reading the map

Height Above Nearest Drainage (HAND) measures how far a terrain cell sits above the stream it drains into. The default river-screening workflow uses these thresholds. Check each run's recorded parameters because other hazard profiles can change them.

| Raster value | Class | HAND |
|---|---|---|
| 3 | High | Up to 2 m |
| 2 | Medium | Above 2 m through 5 m |
| 1 | Low | Above 5 m |
| 0 | Unclassified | Missing terrain or no connected stream within the study area |

**Susceptibility describes terrain.** The model does not simulate rainfall, river discharge, tides, storm surge or flood depth. A named river in the query does not select a specific mapped river. Coastal study areas can include open sea, particularly in Chennai. Use a land mask before estimating land exposure.

Methods draw on [Nobre et al. (2011), HAND](https://www.sciencedirect.com/science/article/pii/S0022169411002599) and [Barnes et al. (2014), Priority-Flood](https://rbarnes.org/sci/2014_depressions.pdf).

## South India validation

The recorded WhiteboxTools runs passed **11 integrity checks per city** across Bengaluru, Chennai, Coimbatore, Hyderabad, Kochi, Mysuru, Trichy and Vijayawada. Classified coverage ranged from **95.65% to 98.66%**. Coverage measures how many raster cells received a class. Measuring flood prediction accuracy requires an independently observed event.

![Terrain susceptibility maps for eight study areas in five South Indian states](reports/city_maps.png)

[Read the validation report](reports/SOUTH_INDIA_VALIDATION.md) · [Inspect the checks](reports/city_validation.json) · [Download the results table](reports/city_validation.csv)

The study areas are rectangles around cities. Six use blended historical Terrain Tiles data with source URLs, hashes and attribution in `data/dem_<city>.source.json`. Chennai and Trichy use the original project DEMs. Sampling at one arc-second does not guarantee uniform native 30 m resolution.

## Compare against observed flooding

Run an analysis or choose a saved result in **Workspace**. It embeds a
pan/zoom map with OpenStreetMap place names and Esri satellite basemaps,
a prediction extent boundary, coordinates, measurement, fullscreen, prediction
opacity and independent prediction/reference controls. Existing analyses can be
selected without rerunning GIS processing; new runs appear in the selector.
Panning elsewhere does not create predictions beyond the selected DEM.

Enable **NASA observed flood overlay**, choose a composite end date and
click **Apply map layers**. The application queries NASA GIBS WMS capabilities,
checks its advertised dates, then requests MODIS 3-day flood-composite tiles in
Web Mercator. Metadata is cached for 24 hours; a cached fallback is labeled in
the service metadata. Observation coverage can be limited by clouds and missing
images. A blank tile is not proof of dry land. The map includes NASA's legend.
NASA imagery is used for visual comparison only, never reverse-engineered into
binary labels or scores. Historical dates such as Chennai's December 2023 flood
can be inspected where advertised; the GIBS layer does not cover the 2015 event.

To calculate agreement against a downloaded benchmark:

1. Select a completed analysis and upload observed flood data: a classified
   GeoTIFF, flooded-polygon GeoJSON/GPKG or a zipped shapefile. Select the flood
   layer by name when an archive or GPKG has multiple layers.
2. Enter the dataset's actual flooded and dry class codes. Other class codes and
   NoData are excluded. For example, a product that labels permanent water and
   unknown pixels separately must not have those classes listed as dry land.
3. Supply the reference event/acquisition date and source name. For polygon
   references, supply the survey/observation AOI or explicitly confirm that the
   full prediction extent was observed. Without coverage, polygons are overlaid
   but no scores are calculated. Use a suitable AOI to exclude sea or unobserved
   areas from land-exposure comparisons.
4. Choose high-only or high-plus-medium prediction classes and click
   **Overlay benchmark and calculate agreement**. The map adds observed flooding,
   observation coverage and a TP/TN/FP/FN agreement layer. Downloads include
   aligned reference and coverage rasters, the agreement GeoTIFF, JSON report and
   map HTML in a separate `benchmark_<id>/` directory.

For raster references, scores use the reference raster's native grid over the
spatial overlap. Predictions and validity masks are nearest-neighbour aligned to
that grid, so a coarse reference is not presented as millions of independent
fine-resolution observations. Polygon references use the prediction grid. Only
jointly valid observations/predictions contribute to pixel-based IoU, precision,
recall, F1 and accuracy. Undefined ratios are reported as undefined. These are
threshold-agreement metrics against the supplied event; susceptibility remains
an uncalibrated terrain screen rather than an event inundation model.

**Find public benchmark datasets** searches the public Copernicus Rapid Mapping
API for flood events and links product/AOI metadata. Catalog results do not
establish overlap or guarantee coverage of a particular region. Download
observed-event polygons and their observation AOI, not basemap hydrography or a
forecast product. NASA labeled data downloads can require an Earthdata login.

Provider references:
- [NASA GIBS WMS](https://gibs.earthdata.nasa.gov/wms/epsg3857/best/wms.cgi?SERVICE=WMS&REQUEST=GetCapabilities)
- [NASA LANCE flood products and product guides](https://www.earthdata.nasa.gov/global-flood-product)
- [Copernicus public activation/product API documentation](https://mapping.emergency.copernicus.eu/about/how-to-harvest-cems-mapping-data/emergency-response-data/)

## Configuration

Copy `.env.example` to `.env` only when creating a new configuration. Preserve an
existing `.env`. No API key is required for the reproducible local planner.

- `GEOTHINK_PLANNER=auto` uses Groq when `GROQ_API_KEY` is set, otherwise the local
  flood-screening template. Provider failures fall back to the local template
  and are reported in the result. `local` always uses the template.
- `FIRECRAWL_API_KEY` is optional. RAG indexes the full cached GIS manuals with FAISS/TF-IDF and returns source IDs and URLs. Use the audit panel to request a Firecrawl refresh; refresh outcomes and cache timestamps are reported.
- `GEOTHINK_ENGINE=auto` (default) selects an installed WhiteboxTools executable, otherwise the built-in NumPy engine. `numpy` forces the built-in Priority-Flood/D8 implementation.
  `whitebox` invokes installed native tools for depression filling, ESRI D8 direction, flow accumulation and elevation above streams (HAND). Install the Python package
  with `pip install whitebox` and supply its executable before selecting it.
  GeoThink does not download an executable during analysis.

To supply terrain for another region, add `data/dem_<region_slug>.tif`. DEMs must contain elevation
in metres and a valid CRS/NoData mask. UTM 44N was used for
the legacy Tamil Nadu data. The current planner derives the metric UTM zone from the DEM centre (zone 43 for Bengaluru/Kochi, zone 44 for Hyderabad/Vijayawada). Execution rejects a workflow that requests a mismatched UTM zone.

### Files produced by a run

Every run owns `outputs/<region>_<unique_id>/`. Results from different requests
cannot overwrite one another. The web app provides downloads for:

- The susceptibility GeoTIFF (`0` unclassified, `1` low, `2` medium, `3` high).
- Filled DEM, D8 directions, flow accumulation, streams and HAND GeoTIFFs.
- A PNG map and an interactive HTML map with a WGS84-reprojected overlay.
- `analysis.json` with the executed workflow, planner mode, thresholds, logs,
  warnings and metrics; `results.json` with raster output paths and counts.

The interactive HTML map uses external Folium/Leaflet assets and basemap tiles;
opening it requires internet access. Static maps and raster analysis work offline.
The comparison tab uses each run's returned artifact paths.

## REST API

In a second terminal, activate the same environment and start FastAPI.

```bash
source venv/Scripts/activate
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Open [interactive API documentation](http://127.0.0.1:8000/docs) or run this request from another Git Bash terminal.

```bash
curl -X POST http://127.0.0.1:8000/execute \
  -H 'Content-Type: application/json' \
  -d '{"query":"Find flood zones near rivers","region":"Mysuru"}'
```

`GET /health`, `GET /regions`, `POST /validate` and `POST /execute` are supported.
Execution returns structured statistics, the workflow, a run ID and download
URLs under `/artifacts/<run_id>/<filename>`. GIS work runs in a worker thread so
the HTTP event loop remains responsive. Keep this local research service bound
to localhost; it has no user authentication.

### Persistence, jobs and provenance

Runs now save WGS84 extent metadata and full result records to
`data/geothink.sqlite3`, or PostgreSQL/PostGIS when `DATABASE_URL` is configured.
PostGIS uses geometry footprints and a GiST index. `/analyses?bbox=w,s,e,n`
searches overlapping runs. Audit exports include `workflow_dag.svg`,
`provenance.json`, retrieved manual passages, concise decisions and each tool's
parameters, outputs, duration and errors. Open the Audit & methods tab for the selected workspace analysis.

The **Jobs & History** tab or `POST /jobs` submits durable background work.
`GET /jobs`, `GET /jobs/<id>`, `POST /jobs/<id>/cancel` and
`POST /jobs/<id>/retry` provide inspection and control. Local submission starts
one embedded worker thread. `python worker.py` starts a dedicated worker;
`GEOTHINK_EMBEDDED_WORKER=0` makes API/UI submission queue-only. Claims are atomic
and PostgreSQL workers use `FOR UPDATE SKIP LOCKED`. Cancel requests take effect
between operations. Workers mark jobs with an expired 15-minute heartbeat as
interrupted at worker startup; retry creates a new job rather than pretending a
crashed process retained its in-memory GIS state.

### OSM and Microsoft footprints

The map's context accordion adds mapped waterways using an optional local OSM
extract first, then Overpass if no extract is available. Public Overpass requests
are limited to 0.04 square degrees and can fail due to provider availability.
Local extract snapshot dates are not assumed to be current.

The Microsoft catalog button queries the official Global ML Building Footprints
quadkey manifest for tiles overlapping the selected run. Select a returned
country/quadkey to download at most 150 MB of compressed data, or upload a
GeoJSON/GPKG/GeoJSONL/GZIP extract. Imported data are filtered to the DEM extent.
Counts sample susceptibility at projected building centroids; they are exposure
indicators, not damage estimates or ground-truth flood labels. Processing is
limited to 200,000 overlapping buildings, and map rendering to 10,000 footprints.

### Docker and PostGIS

Run `docker compose up --build` to start the UI, API, PostGIS and a dedicated worker. The [Compose configuration](compose.yaml) shares `data/` and `outputs/` across services and binds the UI and API to localhost. Set `POSTGRES_PASSWORD` before use. The container deployment has not been independently verified.

Use the [Postman collection](postman/GeoThink.postman_collection.json) to exercise the API. See the [implementation notes](PLAN_IMPLEMENTATION.md) for the project scope and remaining validation work.

## Tests and reproducibility

Run the test suite from the repository root with the environment activated.

```bash
python -m unittest discover -s tests -v
```

Tests cover basin filling and mass conservation, slope-aware D8 selection,
connected-drainage HAND, NoData, cycle detection, real raster execution, output
isolation, schema errors, API input handling and runtime resumption.

| Command | Purpose |
|---|---|
| `python build_index.py` | Rebuild the local documentation index. |
| `python prepare_city_dem.py` | Prepare the six Terrain Tiles study areas. Skip this when using the included DEMs. |
| `python validate_cities.py` | Run the full city checks with native WhiteboxTools installed. Reports go to `outputs/city_validation_<timestamp>/`. |
| `python validate_cities.py --fallback-checks --llm-check` | Include NumPy and automatic planner checks. |
| `PYTHONIOENCODING=cp1252:strict python validate_app_cities.py` | Check Windows console compatibility, UI logs and map generation in Git Bash. |

### Rebuild the demo layers

The [GitHub Pages branch](https://github.com/niethesan96/GeoThink/tree/gh-pages) contains the standalone viewer. The [exporter](demo-tools/export_maps.py) uses local rasters from the eight successful runs listed in [the app validation report](reports/app_city_validation.json). A fresh clone needs to generate those rasters first.

```bash
GEOTHINK_PLANNER=local python validate_app_cities.py
python demo-tools/export_maps.py
```

The first command refreshes the tracked validation report with local run paths. The second writes eight PNG layers and `cities.js` to `demo-tools/dist/`. Each pixel stores the susceptibility class in the two lowest bits and the drainage flag in the third bit. The viewer reads these values to style the map and inspect locations. Exporting files locally does not redeploy the website.
