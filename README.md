# GeoThink

Convert a flood-related natural-language request into a validated GIS workflow,
execute it on a local DEM, and inspect the resulting susceptibility map.

## Run on Windows

The supplied `venv` is ready to use:

```powershell
cd D:\geothink
.\venv\Scripts\python.exe app.py
```

Open <http://127.0.0.1:7860>. Enter `Find flood-prone areas near rivers` and select
`Trichy`, `Chennai`, `Bengaluru`, `Hyderabad`, `Kochi`, `Coimbatore`, `Vijayawada` or `Mysuru`. The region picker lists loaded DEMs. `Tiruchirappalli`, `Madras`, `Bangalore`, `Cochin` and `Mysore` are recognized aliases.
The first import can take a while; a full-resolution Trichy analysis takes about
1–2 minutes on this machine. Progress appears in the pipeline logs.

Alternatively, use `./run.ps1` for the web app or `./run.ps1 -Api` for the API.
The API documentation is at <http://127.0.0.1:8000/docs>.

For a fresh Python 3.11+ environment:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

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

For another region, add `data/dem_<region_slug>.tif`. DEMs must contain elevation
in metres and a valid CRS/NoData mask. UTM 44N was used for
the legacy Tamil Nadu data. The current planner derives the metric UTM zone from the DEM centre (zone 43 for Bengaluru/Kochi, zone 44 for Hyderabad/Vijayawada). Execution rejects a workflow that requests a mismatched UTM zone.

## Pipeline and outputs

1. Librarian retrieves relevant GIS documentation.
2. Director builds a JSON plan, using an LLM or an explicitly labeled template.
3. Validator checks operation support, ordering and transitive dependencies.
4. Executor loads/reprojects the DEM, fills depressions, resolves D8 flow over
   flats, accumulates upstream area, extracts drainage, computes downstream
   connected HAND, classifies susceptibility and exports the results.
5. Internal metrics assess coverage and consistency. Optional LLM runtime
   repair preserves completed steps and resumes from a failed operation.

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

## API

```powershell
.\venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
Invoke-RestMethod -Uri http://127.0.0.1:8000/execute -Method Post `
  -ContentType application/json `
  -Body '{"query":"Find flood zones near rivers","region":"Trichy"}'
```

`GET /health`, `GET /regions`, `POST /validate` and `POST /execute` are supported.
Execution returns structured statistics, the workflow, a run ID and download
URLs under `/artifacts/<run_id>/<filename>`. GIS work runs in a worker thread so
the HTTP event loop remains responsive. Keep this local research service bound
to localhost; it has no user authentication or job scheduler.

## Validation

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

Tests cover basin filling and mass conservation, slope-aware D8 selection,
connected-drainage HAND, NoData, cycle detection, real raster execution, output
isolation, schema errors, API input handling and runtime resumption.
Full-size Trichy and Chennai smoke runs also produce example artifacts in
`outputs/`.

## Scientific scope

This project performs **terrain-based flood susceptibility screening**. HAND
uses drainage-connected flow paths, following [Nobre et al. (2011)](https://www.sciencedirect.com/science/article/pii/S0022169411002599).
Depression filling follows [Priority-Flood, Barnes et al. (2014)](https://rbarnes.org/sci/2014_depressions.pdf).
Drainage is DEM-derived; a query mentioning a river does not select a mapped
named river. Cells whose drainage paths leave the DEM before reaching an
extracted stream remain unclassified.

Thresholds and the hazard classifier are heuristic. Coastal indicators adjust
screening thresholds, but the engine does not simulate tides, storm surge,
rainfall, discharge, flood depth or flood probability. Internal scores describe
consistency, not accuracy against observed floods. External validation requires
observed flood extents; the existing `evaluation.py` contains comparison helpers.
No land/water mask is supplied with the DEMs. In particular, Chennai's DEM
includes open sea at zero elevation: those cells can be classified high. Counts
describe raster cells rather than exposed land, buildings or population. Supply
an appropriate polygon boundary for clipping before interpreting land exposure.

PyQGIS is not required or implemented. FAISS is the active documentation retriever; `build_index.py` rebuilds its index. Default normalized TF-IDF embeddings are deterministic lexical vectors and require no sentence-transformer download. Neighborhood and landmark helpers
are optional and are not presented as observed validation data.


## World map and observed flood benchmarks

The **Workspace** tab opens on a completed analysis. It embeds a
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


## Completion against the initial project plan

See [PLAN_IMPLEMENTATION.md](PLAN_IMPLEMENTATION.md) for the presentation-to-code
mapping and the difference between implemented capabilities and external
validation/deployment requirements. The user selected FastAPI/Gradio in place
of adding a second Django/Streamlit interface.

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

The map's context accordion adds mapped waterways using the supplied local OSM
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

### Docker / PostGIS / Postman

On a host with Docker installed:

```powershell
docker compose up --build
```

The composition starts PostGIS, the API at localhost:8000, a dedicated worker and
the UI at localhost:7860. Data and outputs are shared from the project folders.
The image installs the official Whitebox executable during construction.
Use an appropriate `POSTGRES_PASSWORD` in the environment for non-demo use;
services publish only localhost ports by default. Docker is not installed in the
current execution environment, so an actual container/PostGIS deployment has not
been verified here. SQLite, queue behavior and source-level deployment files are
checked locally.

Import `postman/GeoThink.postman_collection.json` into Postman to exercise health,
regions, synchronous execution, durable jobs, cancellation/retry and spatial run
search. Real benchmark agreement still requires an observed flood reference with
known acquisition date, class definitions and observation coverage.


## South India city validation

The completed eight-AOI test matrix, coverage results, numerical defect analysis
and map gallery are in [the South India validation report](reports/SOUTH_INDIA_VALIDATION.md).

`prepare_city_dem.py` downloads and caches real, public Terrain Tiles for six
registered city-centred rectangular AOIs. The original Trichy/Chennai DEMs are
preserved. Terrain Tiles are a blended historical elevation product; the output
one-arc-second sampling is not a claim that every underlying observation has
native 30 m resolution. Tile URLs, hashes, AOI bounds and attribution are saved
in `data/dem_<city>.source.json`.

```powershell
.\venv\Scripts\python.exe prepare_city_dem.py
.\venv\Scripts\python.exe validate_cities.py
# Optional extra checks of the NumPy fallback and an available LLM provider:
.\venv\Scripts\python.exe validate_cities.py --fallback-checks --llm-check
```

Validation covers Trichy, Chennai, Bengaluru, Hyderabad, Kochi, Coimbatore,
Vijayawada and Mysuru across five southern states. It checks projection choice,
processing-grid alignment, valid classes, HAND sign and stream values, counts,
audit events and exported artifacts. Reports are written to
`outputs/city_validation_<timestamp>/` as Markdown, JSON, CSV and a map gallery.
A successful integration check does not establish observed flood accuracy.
Unclassified cells remain unknown, and coastal water is not automatically land-masked.

The app generator and map rendering can also be checked for all eight cities
under a legacy Windows console encoding:

```powershell
$env:PYTHONIOENCODING = 'cp1252:strict'
.\venv\Scripts\python.exe validate_app_cities.py
Remove-Item Env:PYTHONIOENCODING
```

Results are saved in `reports/app_city_validation.json`. Console logging escapes
unsupported symbols instead of stopping the pipeline; UI logs retain Unicode.

The city tests found and fixed two problems: a Trichy-specific zone-44 planning
assumption, and rounded flat-drainage gradients in the installed WhiteboxTools
v2.0.0 float32 output. Conditioning now derives a representable increment (two
float32 ULPs at the input elevation magnitude) and records it in
`conditioning.json` and the run audit. This is a numerical routing correction;
flood thresholds were not calibrated or adjusted to improve coverage. A native
high-elevation plateau regression test checks that interior flow paths survive.


## Interface layout

The map-first workspace groups new analyses and saved results in the sidebar,
with coverage, classified-cell counts, susceptibility share and processing time
shown above the active map. Map layers, observed benchmarks and exposure tools
are expandable sections. Results, benchmark scores, context and execution logs
have separate detail tabs. City comparisons, durable jobs/history and audit
records remain available in the main navigation. On narrow screens, the map
appears before the sidebar; the header's New analysis link jumps to the inputs.
