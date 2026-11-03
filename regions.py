"""Named test AOIs and DEM-derived projection selection."""
import math
from pathlib import Path
import rasterio
from rasterio.warp import transform
from project_paths import DATA_DIR, region_slug

# Rectangular research AOIs around city centres, not municipal boundaries.
CITY_AOIS = {
    "bengaluru": {"name": "Bengaluru", "state": "Karnataka", "bounds": [77.48, 12.85, 77.72, 13.09]},
    "hyderabad": {"name": "Hyderabad", "state": "Telangana", "bounds": [78.36, 17.27, 78.60, 17.51]},
    "kochi": {"name": "Kochi", "state": "Kerala", "bounds": [76.17, 9.86, 76.41, 10.10]},
    "coimbatore": {"name": "Coimbatore", "state": "Tamil Nadu", "bounds": [76.84, 10.90, 77.08, 11.14]},
    "vijayawada": {"name": "Vijayawada", "state": "Andhra Pradesh", "bounds": [80.52, 16.40, 80.76, 16.64]},
    "mysuru": {"name": "Mysuru", "state": "Karnataka", "bounds": [76.52, 12.18, 76.76, 12.42]},
}


def utm_crs(longitude, latitude):
    if not (-180 <= longitude <= 180 and -80 <= latitude <= 84):
        raise ValueError("Location is outside the supported UTM latitude range")
    zone = min(60, max(1, math.floor((longitude + 180) / 6) + 1))
    return f"EPSG:{32600 + zone if latitude >= 0 else 32700 + zone}"


def surface_utm_crs(source):
    if source.crs is None:
        raise ValueError("DEM needs a declared CRS")
    longitude, latitude = transform(source.crs, "EPSG:4326",
        [(source.bounds.left + source.bounds.right) / 2], [(source.bounds.bottom + source.bounds.top) / 2])
    return utm_crs(longitude[0], latitude[0])


def target_crs_for_region(region, data_dir=None):
    slug = region_slug(region)
    path = Path(data_dir or DATA_DIR) / f"dem_{slug}.tif"
    if path.is_file():
        with rasterio.open(path) as source:
            return surface_utm_crs(source)
    if slug in CITY_AOIS:
        west, south, east, north = CITY_AOIS[slug]["bounds"]
        return utm_crs((west + east) / 2, (south + north) / 2)
    # Legacy planning before DEM availability; execution still checks the actual DEM.
    return "EPSG:32644"
