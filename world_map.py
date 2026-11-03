"""Geographic prediction, observation and benchmark map layers."""
from html import escape
from pathlib import Path
import folium
from folium import plugins
from branca.element import Element
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.vrt import WarpedVRT
from map_sources import GIBS_WMS, FLOOD_LAYER, validate_nasa_date


def read_map_grid(path, max_size=1400):
    with rasterio.open(path) as src:
        with WarpedVRT(src, crs="EPSG:4326", resampling=Resampling.nearest) as vrt:
            scale = min(1.0, max_size / max(vrt.width, vrt.height))
            shape = max(1, int(vrt.height * scale)), max(1, int(vrt.width * scale))
            values = vrt.read(1, out_shape=shape)
            valid = vrt.read_masks(1, out_shape=shape) > 0
            b = vrt.bounds
    return values, valid, [[b.bottom, b.left], [b.top, b.right]]


def add_raster_layer(m, path, name, palette, opacity=0.6, show=True):
    values, valid, bounds = read_map_grid(path)
    rgba = np.zeros((*values.shape, 4), dtype=np.uint8)
    for value, color in palette.items():
        rgba[(values == value) & valid] = [*color, 255]
    layer = folium.raster_layers.ImageOverlay(rgba, bounds=bounds, name=name, opacity=opacity, show=show)
    layer.add_to(m)
    return layer, bounds


def create_interactive_map(region, risk_path=None, thresholds=None, observation_date=None,
                           show_nasa=False, opacity=0.55, reference_path=None,
                           difference_path=None, coverage_path=None, output_path=None, vector_layers=None):
    if not risk_path:
        raise ValueError("Pass the risk raster returned by the analysis")
    thresholds = thresholds or {"low_hand": 2, "high_hand": 5}
    risk_path = Path(risk_path)
    m = folium.Map(location=[12, 79], tiles=None, control_scale=True, prefer_canvas=True)
    folium.TileLayer("OpenStreetMap", name="Streets / place names", show=False).add_to(m)
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri, Maxar, Earthstar Geographics and the GIS User Community",
        name="Satellite basemap (Esri)", max_zoom=19, show=True).add_to(m)
    prediction, bounds = add_raster_layer(m, risk_path, "Prediction: all susceptibility classes",
        {1: [46, 204, 113], 2: [243, 156, 18], 3: [231, 76, 60]}, opacity)
    high, _ = add_raster_layer(m, risk_path, "Prediction: high only", {3: [231, 76, 60]}, opacity, False)
    folium.Rectangle(bounds, color="#25354d", weight=2, fill=False,
        tooltip="Prediction DEM extent; panning elsewhere does not run an analysis").add_to(m)
    if show_nasa:
        observation_date = validate_nasa_date(observation_date)
        observed = folium.raster_layers.WmsTileLayer(
            url=GIBS_WMS, layers=FLOOD_LAYER, name=f"NASA observed flood: {observation_date} (3-day)",
            fmt="image/png", transparent=True, version="1.1.1", time=observation_date,
            attr="NASA GIBS / LANCE MODIS", overlay=True, opacity=0.8)
        observed.add_to(m)
    if reference_path:
        add_raster_layer(m, reference_path, "Benchmark: observed flooded", {1: [20, 112, 255]}, 0.85)
    if coverage_path:
        add_raster_layer(m, coverage_path, "Benchmark observation coverage", {1: [30, 100, 160]}, 0.15, False)
    if difference_path:
        add_raster_layer(m, difference_path, "Agreement: TP / TN / FP / FN",
            {1: [46, 204, 113], 2: [180, 190, 200], 3: [255, 165, 0], 4: [150, 55, 215]}, 0.85, False)
    for item in vector_layers or []:
        import json
        collection = json.loads(Path(item["path"]).read_text(encoding="utf-8"))
        collection["features"] = collection.get("features", [])[:10000]
        for feature in collection["features"]:
            feature["properties"] = {key: escape(str(value)) if isinstance(value, str) else value
                for key, value in feature.get("properties", {}).items() if key in {"name", "waterway", "risk_class", "source_provider"}}
        def vector_style(feature):
            risk = feature.get("properties", {}).get("risk_class")
            color = {1: "#2ecc71", 2: "#f39c12", 3: "#e74c3c"}.get(risk, "#2b9cff")
            return {"color": color, "weight": 2, "fillOpacity": 0.3}
        folium.GeoJson(collection, name=item["name"], style_function=vector_style).add_to(m)
    m.fit_bounds(bounds)
    folium.LayerControl(collapsed=True).add_to(m)
    plugins.Fullscreen().add_to(m)
    plugins.MousePosition(position="bottomright", separator=" | ", prefix="Lat / Lon:").add_to(m)
    plugins.MeasureControl(position="topleft").add_to(m)
    folium.LatLngPopup().add_to(m)
    low, upper = thresholds["low_hand"], thresholds["high_hand"]
    observation = f"NASA composite ending {escape(observation_date)}; clouds/coverage can limit observations." if show_nasa else "Satellite flood overlay is off."
    legend = f"""<div class="gt-map-legend">
    <div class="gt-map-eyebrow">HAND SUSCEPTIBILITY</div>
    <div class="gt-map-classes"><span><i style="background:#e74c3c"></i>High ≤ {low}m</span><span><i style="background:#f39c12"></i>Medium ≤ {upper}m</span><span><i style="background:#2ecc71"></i>Low &gt; {upper}m</span></div>
    <label>Prediction opacity <input aria-label="Prediction opacity" type="range" min="0" max="1" step="0.05" value="{opacity}"
    oninput="{prediction.get_name()}.setOpacity(this.value);{high.get_name()}.setOpacity(this.value)"></label><br>
    <details><summary>About these layers</summary>{observation}<br>Benchmark: blue. Agreement: green TP, grey TN, orange FP, purple FN.<br>
    <small>Susceptibility is not event inundation. Basemap imagery is not a benchmark.</small>
    {('<br><img alt="NASA flood product legend" src="https://gibs.earthdata.nasa.gov/legends/MODIS_Flood_H.png" width="270" height="135">') if show_nasa else ''}
    </details></div>"""
    m.get_root().html.add_child(Element(legend))
    m.get_root().header.add_child(Element('''<style>
    .leaflet-container {font-family:'Segoe UI',Arial,sans-serif;background:#e7eee7;}
    .leaflet-control-layers {border:1px solid #d8e3d9!important;border-radius:10px!important;box-shadow:0 3px 14px #193b2920!important;font:12px/1.7 'Segoe UI',Arial,sans-serif;}
    .leaflet-control-layers-expanded {padding:12px 15px!important;}
    .leaflet-control-zoom,.leaflet-control-fullscreen,.leaflet-control-measure {border:1px solid #d7e2d8!important;border-radius:8px!important;overflow:hidden;box-shadow:0 2px 8px #193b2915!important;}
    .leaflet-control-zoom a {color:#345d44!important;}
    .leaflet-control-attribution {font-size:8px!important;background:#ffffffe3!important;}
    .gt-map-legend {position:fixed;bottom:24px;left:14px;z-index:9999;background:#ffffffed;padding:13px 15px;border:1px solid #dbe4db;border-radius:10px;max-width:265px;box-shadow:0 4px 20px #24452c12;color:#49604f;font:11px/1.7 'Segoe UI',Arial,sans-serif;}
    .gt-map-eyebrow {font-size:9px;letter-spacing:1.3px;font-weight:700;color:#657c68;margin-bottom:8px;}
    .gt-map-classes {display:flex;gap:9px;flex-wrap:wrap;margin-bottom:9px;font-size:10px;}
    .gt-map-classes i {display:inline-block;width:7px;height:7px;border-radius:2px;margin-right:4px;}
    .gt-map-legend label {display:block;color:#788a79;font-size:10px;}
    .gt-map-legend input {display:block;width:100%;margin:6px 0 9px;accent-color:#27744f;height:3px;}
    .gt-map-legend summary {cursor:pointer;color:#6d8271;font-size:10px;}
    .gt-map-legend details {max-height:220px;overflow:auto;}
    #map-status {position:fixed;top:12px;left:50%;transform:translateX(-50%);z-index:999;background:#fffffff0;padding:6px 12px;border:1px solid #e0e8e0;border-radius:30px;font:10px 'Segoe UI',Arial,sans-serif;color:#6b806d;max-width:60%;text-align:center;pointer-events:none;}
    </style>'''))
    m.get_root().html.add_child(Element('<div id="map-status">TERRAIN SCREEN · GEOREFERENCED AOI</div>'))
    if show_nasa:
        m.get_root().script.add_child(Element(f"""
        document.addEventListener('DOMContentLoaded', function() {{
        {observed.get_name()}.on('tileerror', function() {{
            document.getElementById('map-status').textContent='NASA tiles could not load. Check network/date; a blank layer does not mean no flooding.';
        }});
        }});
        """))
    m.get_root().script.add_child(Element(f"""
        document.addEventListener('DOMContentLoaded', function() {{
        new ResizeObserver(function() {{ {m.get_name()}.invalidateSize(); }}).observe(document.getElementById('{m.get_name()}'));
        }});
    """))
    out = Path(output_path) if output_path else risk_path.parent / "flood_risk_interactive.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    m.save(str(out))
    return str(out)


def map_iframe(path):
    html = Path(path).read_text(encoding="utf-8")
    return f'<iframe title="GeoThink real-world map" srcdoc="{escape(html, quote=True)}" style="width:100%;height:650px;border:0;border-radius:10px" sandbox="allow-scripts allow-same-origin allow-popups allow-downloads" referrerpolicy="no-referrer"></iframe>'
