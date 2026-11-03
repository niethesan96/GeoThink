"""Observed vector context and building-centroid susceptibility screening."""
import csv
import gzip
from html import escape
import io
import json
import math
from pathlib import Path
from uuid import uuid4

import geopandas as gpd
import httpx
import numpy as np
import rasterio
from rasterio.warp import transform_bounds
from shapely.geometry import LineString, Polygon, box, shape

from project_paths import DATA_DIR

MS_CATALOG = "https://minedbuildings.z5.web.core.windows.net/global-buildings/dataset-links.csv"
OSM_API = "https://overpass-api.de/api/interpreter"


def run_bounds(run):
    with rasterio.open(run["outputs"]["final_output"]) as src:
        return transform_bounds(src.crs, "EPSG:4326", *src.bounds, densify_pts=21)


def quadkey_bounds(key):
    x = y = 0
    for position, digit in enumerate(str(key)):
        bit = 1 << (len(str(key)) - position - 1)
        if digit in "13": x |= bit
        if digit in "23": y |= bit
    n = 2 ** len(str(key))
    lon = lambda value: value / n * 360 - 180
    lat = lambda value: math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * value / n))))
    return lon(x), lat(y + 1), lon(x + 1), lat(y)


def microsoft_tiles(bounds):
    cache = DATA_DIR / "source_cache" / "microsoft_building_links.csv"
    if not cache.exists():
        response = httpx.get(MS_CATALOG, timeout=45, follow_redirects=True)
        response.raise_for_status()
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(response.text, encoding="utf-8")
    footprint = box(*bounds)
    rows = []
    reader = csv.DictReader(cache.read_text(encoding="utf-8-sig").splitlines())
    if not {"QuadKey", "Location", "Url"} <= set(reader.fieldnames or []):
        raise ValueError("Microsoft catalog response did not contain the expected dataset columns")
    for row in reader:
        key = row.get("QuadKey")
        if key and box(*quadkey_bounds(key)).intersects(footprint):
            rows.append(row)
    return rows


def import_buildings(path, bounds, provider="User supplied footprints", max_features=200000):
    path = Path(path)
    area = box(*bounds)
    if path.name.lower().endswith((".gz", ".geojsonl", ".ndjson")):
        opener = gzip.open if path.suffix.lower() == ".gz" else open
        features = []
        with opener(path, "rt", encoding="utf-8") as source:
            for line in source:
                if not line.strip():
                    continue
                feature = json.loads(line)
                if not feature.get("geometry"):
                    continue
                geometry = shape(feature["geometry"])
                if geometry.intersects(area):
                    features.append(feature)
                    if len(features) > max_features:
                        raise ValueError("Too many buildings in this AOI; clip the dataset to a smaller area")
        data = gpd.GeoDataFrame.from_features(features, crs="EPSG:4326") if features else gpd.GeoDataFrame(geometry=[], crs="EPSG:4326")
    else:
        data = gpd.read_file(path)
        if data.crs is None:
            raise ValueError("Building footprints need a CRS")
        data = data.to_crs("EPSG:4326")
        data = data.loc[data.geometry.intersects(area)].copy()
    if len(data) > max_features:
        raise ValueError("Too many building features; clip before importing")
    if not data.geometry.geom_type.isin(["Polygon", "MultiPolygon"]).all():
        raise ValueError("Building footprints must be polygons")
    if not data.geometry.is_valid.all():
        raise ValueError("Building footprints contain invalid geometries")
    data["source_provider"] = provider
    return data


def screen_buildings(run, path, provider="User supplied footprints"):
    data = import_buildings(path, run_bounds(run), provider)
    if data.empty:
        raise ValueError("No building footprints overlap this analysis")
    with rasterio.open(run["outputs"]["final_output"]) as src:
        projected = data.to_crs(src.crs)
        points = projected.geometry.centroid
        values = np.array([int(sample[0]) for sample in src.sample(zip(points.x, points.y))])
    data["risk_class"] = np.where(np.isin(values, [1, 2, 3]), values, 0)
    output_dir = Path(run["outputs"]["output_dir"]) / f"exposure_{uuid4().hex[:8]}"
    output_dir.mkdir(parents=True)
    geojson = output_dir / "building_exposure.geojson"
    data.to_file(geojson, driver="GeoJSON")
    report = {"source": provider, "source_file": path.name if isinstance(path, Path) else Path(path).name,
        "method": "Risk raster sampled at projected building polygon centroid",
        "counts": {label: int((data["risk_class"] == code).sum()) for code, label in
                   ((0, "unclassified"), (1, "low"), (2, "medium"), (3, "high"))},
        "total_buildings": len(data), "geojson": str(geojson),
        "warning": "Exposure screen only; counts do not represent observed flooding, damage or affected population."}
    report_path = output_dir / "exposure_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    report["report_json"] = str(report_path)
    return report


def download_microsoft_tile(run, quadkey, country="India", max_bytes=150_000_000):
    matches = [row for row in microsoft_tiles(run_bounds(run))
               if row.get("QuadKey") == quadkey and row.get("Location", "").casefold() == country.casefold()]
    if len(matches) != 1:
        raise ValueError("Choose one quadkey/country returned by the Microsoft catalog for this analysis")
    target = DATA_DIR / "building_tiles" / f"{country.lower().replace(' ', '_')}_{quadkey}.geojsonl.gz"
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        temporary = target.with_suffix(".part")
        try:
            with httpx.stream("GET", matches[0]["Url"], timeout=60, follow_redirects=True) as response:
                response.raise_for_status()
                if int(response.headers.get("content-length", "0")) > max_bytes:
                    raise ValueError("This tile exceeds the 150 MB download limit; supply a clipped extract instead")
                size = 0
                with temporary.open("wb") as stream:
                    for chunk in response.iter_bytes():
                        size += len(chunk)
                        if size > max_bytes:
                            raise ValueError("Download exceeded the 150 MB limit")
                        stream.write(chunk)
            temporary.replace(target)
        finally:
            if temporary.exists():
                temporary.unlink()
    return screen_buildings(run, target, "Microsoft Global ML Building Footprints (CDLA-Permissive-2.0)")


def fetch_osm_waterways(bounds, prefer_local=True):
    west, south, east, north = bounds
    local = DATA_DIR / "tamilnadu" / "gis_osm_waterways_free_1.shp"
    if prefer_local and local.exists():
        data = gpd.read_file(local, bbox=(west, south, east, north)).to_crs("EPSG:4326")
        data["source_provider"] = "OpenStreetMap local extract (snapshot date not recorded)"
        columns = [column for column in ("osm_id", "name", "fclass", "source_provider", "geometry") if column in data.columns]
        return json.loads(data[columns].to_json(na="null"))
    if (east - west) * (north - south) > 0.04:
        raise ValueError("For the public OSM service choose an AOI smaller than 0.04 square degrees (roughly 20 km per side)")
    query = f'[out:json][timeout:30];way["waterway"~"river|stream|canal"]({south},{west},{north},{east});out geom;'
    response = httpx.get(OSM_API, params={"data": query}, timeout=45,
        headers={"Accept": "application/json", "User-Agent": "GeoThink-research/1.0"})
    response.raise_for_status()
    payload = response.json()
    if payload.get("remark"):
        raise RuntimeError(f"OSM service returned an incomplete result: {payload['remark']}")
    features = []
    for way in payload.get("elements", []):
        coordinates = [(point["lon"], point["lat"]) for point in way.get("geometry", [])]
        if len(coordinates) > 1:
            features.append({"type": "Feature", "geometry": LineString(coordinates).__geo_interface__,
                "properties": {"osm_id": way["id"], "name": way.get("tags", {}).get("name", "Unnamed waterway"),
                    "waterway": way.get("tags", {}).get("waterway"), "source_provider": "OpenStreetMap contributors"}})
    return {"type": "FeatureCollection", "features": features}
