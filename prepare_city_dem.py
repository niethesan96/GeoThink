"""Download real public terrain tiles and prepare reproducible city research AOIs.

Mapzen/Terrain Tiles is a blended elevation product; output sampling does not
establish its native sensor resolution. Existing DEMs are never overwritten.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import time
from uuid import uuid4

import httpx
import numpy as np
import rasterio
from rasterio.merge import merge
from rasterio.transform import from_bounds
from rasterio.warp import reproject, transform_bounds, Resampling

from project_paths import DATA_DIR, region_slug
from regions import CITY_AOIS

TILE_URL = "https://elevation-tiles-prod.s3.amazonaws.com/geotiff/{z}/{x}/{y}.tif"


def tile_xy(lon, lat, zoom):
    count = 2 ** zoom
    x = math.floor((lon + 180) / 360 * count)
    y = math.floor((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * count)
    return x, y


def tiles_for_bounds(bounds, zoom=12):
    west, south, east, north = bounds
    x0, y0 = tile_xy(west, north, zoom)
    x1, y1 = tile_xy(east - 1e-10, south + 1e-10, zoom)
    result = [(zoom, x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
    if len(result) > 64:
        raise ValueError("AOI needs more than 64 terrain tiles; select a smaller AOI")
    return result


def download_tile(tile):
    zoom, x, y = tile
    url = TILE_URL.format(z=zoom, x=x, y=y)
    target = DATA_DIR / "terrain_tiles" / str(zoom) / str(x) / f"{y}.tif"
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        last_error = None
        for attempt in range(3):
            temporary = target.with_name(f"{y}.{uuid4().hex[:8]}.part")
            try:
                response = httpx.get(url, timeout=40, follow_redirects=True)
                response.raise_for_status()
                if len(response.content) > 5_000_000:
                    raise ValueError("Terrain tile exceeds expected size")
                temporary.write_bytes(response.content)
                with rasterio.open(temporary) as source:
                    if source.crs is None or source.count != 1:
                        raise ValueError("Downloaded tile has invalid raster metadata")
                temporary.replace(target)
                target.with_suffix(".headers.json").write_text(json.dumps({
                    "last_modified": response.headers.get("last-modified"),
                    "etag": response.headers.get("etag"), "url": url,
                }), encoding="utf-8")
                break
            except (httpx.HTTPError, ValueError, rasterio.errors.RasterioIOError) as exc:
                last_error = exc
                if attempt == 2:
                    raise RuntimeError(f"Terrain tile download failed: {url}: {exc}") from exc
                time.sleep(0.5 * (attempt + 1))
            finally:
                if temporary.exists():
                    temporary.unlink()
    return target


def prepare_city(city, zoom=12):
    slug = region_slug(city)
    if slug not in CITY_AOIS:
        raise ValueError(f"Unknown city AOI: {city}")
    target = DATA_DIR / f"dem_{slug}.tif"
    metadata_path = target.with_suffix(".source.json")
    if target.exists():
        return json.loads(metadata_path.read_text(encoding="utf-8")) if metadata_path.exists() else {
            "city": slug, "path": str(target), "source": "Existing local DEM; provenance not recorded"}
    info = CITY_AOIS[slug]
    tiles = tiles_for_bounds(info["bounds"], zoom)
    print(f"[DEM] {info['name']}: retrieving {len(tiles)} real terrain tiles", flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        paths = list(pool.map(download_tile, tiles))
    sources = [rasterio.open(path) for path in paths]
    try:
        native_bounds = transform_bounds("EPSG:4326", sources[0].crs, *info["bounds"], densify_pts=21)
        mosaic, mosaic_transform = merge(sources, bounds=native_bounds, nodata=-32768, dtype="float32")
        west, south, east, north = info["bounds"]
        width, height = round((east - west) * 3600), round((north - south) * 3600)
        affine = from_bounds(west, south, east, north, width, height)
        output = np.full((height, width), -32768, dtype="float32")
        reproject(mosaic[0], output, src_transform=mosaic_transform, src_crs=sources[0].crs,
            src_nodata=-32768, dst_transform=affine, dst_crs="EPSG:4326", dst_nodata=-32768,
            resampling=Resampling.bilinear)
        if not np.any(np.isfinite(output) & (output != -32768)):
            raise ValueError("Terrain service produced no valid elevation samples")
        temporary = target.with_name(target.stem + ".preparing.tif")
        with rasterio.open(temporary, "w", driver="GTiff", width=width, height=height,
            count=1, crs="EPSG:4326", transform=affine, dtype="float32", nodata=-32768,
            compress="deflate") as destination:
            destination.write(output, 1)
            destination.update_tags(source="Mapzen Terrain Tiles on AWS", units="metres",
                sampling="one arc-second output grid; not a native-resolution claim")
        temporary.replace(target)
        metadata = {"city": info["name"], "state": info["state"], "slug": slug,
            "path": str(target), "bounds_wgs84": info["bounds"], "aoi_type": "Rectangular city-centred research AOI, not municipal boundary",
            "source": "Mapzen Terrain Tiles, elevation-tiles-prod AWS Open Data",
            "source_catalog": "https://registry.opendata.aws/terrain-tiles/",
            "attribution": "Global ETOPO1 terrain data: NOAA; global GMTED2010 and SRTM terrain data courtesy of USGS; Mapzen/Terrain Tiles",
            "attribution_details": "https://github.com/tilezen/joerd/blob/master/docs/attribution.md",
            "downloaded_at": datetime.now(timezone.utc).isoformat(), "tile_zoom": zoom,
            "acquisition_date": "Not inferred from download time; source terrain is historical/blended",
            "output_sampling": "1 arc-second, bilinear resampling; mixed-source elevation, not independently verified SRTM 30m",
            "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
            "tiles": [{"url": TILE_URL.format(z=z, x=x, y=y), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
                      for (z, x, y), path in zip(tiles, paths)]}
        metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        return metadata
    finally:
        for source in sources:
            source.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cities", nargs="*", default=list(CITY_AOIS))
    arguments = parser.parse_args()
    for name in arguments.cities:
        result = prepare_city(name)
        print(f"[DEM] Ready: {result['path']}", flush=True)
