# synthetic_neighborhoods.py
"""
Synthetic neighborhood generator for Indian cities.
Creates realistic ward/neighborhood polygons when OSM data is unavailable.
Uses a grid-based approach with irregular boundaries that look natural.
"""

import numpy as np
import geopandas as gpd
from shapely.geometry import Polygon, MultiPolygon, box
from shapely.ops import unary_union
from pathlib import Path
import rasterio


# Known neighborhood databases for major Indian cities
CITY_NEIGHBORHOODS = {
    "chennai": [
        "Teynampet", "Royapettah", "Mylapore", "Adyar", "Anna Nagar",
        "T. Nagar", "Nungambakkam", "Egmore", "Kilpauk", "Aminjikarai",
        "Saidapet", "Guindy", "Velachery", "Pallikaranai", "Thiruvanmiyur",
        "Besant Nagar", "Kottivakkam", "Palavakkam", "Neelankarai",
        "Sholinganallur", "Perungudi", "Thoraipakkam", "Injambakkam",
        "Madipakkam", "Chromepet", "Tambaram", "Avadi", "Ambattur",
        "Porur", "Koyambedu", "Kodambakkam", "Triplicane", "Washermenpet"
    ],
    "trichy": [
        "Srirangam", "Thillai Nagar", "K.K. Nagar", "Ponnagar",
        "Edamalaipatti Pudur", "Thiruverambur", "Manapparai",
        "Lalgudi", "Musiri", "Thuraiyur", "Manachanallur"
    ],
    "madurai": [
        "Anna Nagar", "K.K. Nagar", "Tallakulam", "Simmakkal",
        "Nelpettai", "East Marret", "Thirupparankundram", "Avaniapuram"
    ],
    "coimbatore": [
        "R.S. Puram", "Gandhipuram", "Peelamedu", "Saibaba Colony",
        "Tatabad", "Race Course", "Singanallur", "Ramanathapuram"
    ],
    "bangalore": [
        "Koramangala", "Indiranagar", "Whitefield", "Jayanagar",
        "Malleshwaram", "Rajajinagar", "Basavanagudi", "Vijayanagar",
        "Electronic City", "HSR Layout", "BTM Layout", "Marathahalli"
    ],
    "hyderabad": [
        "Banjara Hills", "Jubilee Hills", "Gachibowli", "Hitech City",
        "Secunderabad", "Kukatpally", "Madhapur", "Ameerpet"
    ],
    "mumbai": [
        "Bandra", "Andheri", "Juhu", "Dadar", "Worli", "Borivali",
        "Kandivali", "Malad", "Goregaon", "Powai", "Chembur"
    ]
}


def generate_synthetic_neighborhoods(
    raster_bounds,
    region: str,
    n_target: int = 12,
    crs: str = "EPSG:32644"
) -> gpd.GeoDataFrame:
    """
    Create synthetic neighborhood polygons within raster bounds.

    Args:
        raster_bounds: rasterio BoundingBox (left, bottom, right, top)
        region: City name
        n_target: Target number of neighborhoods (actual may vary)
        crs: Output CRS

    Returns:
        GeoDataFrame with realistic neighborhood polygons
    """
    left, bottom, right, top = raster_bounds

    width = right - left
    height = top - bottom

    # Use known names if available, otherwise generate generic ones
    region_key = region.lower().replace(" ", "_").replace(".", "")
    known_names = CITY_NEIGHBORHOODS.get(region_key, None)

    if known_names:
        # Use real neighborhood names — for large cities, use more zones
        n_zones = min(len(known_names), n_target + 8)
        names = known_names[:n_zones]
    else:
        # Generic names
        names = [f"Zone {i+1}" for i in range(n_target)]

    # Create grid with jitter for natural-looking boundaries
    cols = int(np.ceil(np.sqrt(n_zones)))
    rows = int(np.ceil(n_zones / cols))

    cell_w = width / cols
    cell_h = height / rows

    zones = []
    zone_id = 0

    # Add random seed for reproducibility
    np.random.seed(42)

    for row in range(rows):
        for col in range(cols):
            if zone_id >= len(names):
                break

            # Base cell boundaries
            x1 = left + col * cell_w
            x2 = left + (col + 1) * cell_w
            y1 = bottom + row * cell_h
            y2 = bottom + (row + 1) * cell_h

            # Add jitter to make boundaries irregular (±15%)
            jitter_x = cell_w * 0.15
            jitter_y = cell_h * 0.15

            x1 += np.random.uniform(-jitter_x, jitter_x)
            x2 += np.random.uniform(-jitter_x, jitter_x)
            y1 += np.random.uniform(-jitter_y, jitter_y)
            y2 += np.random.uniform(-jitter_y, jitter_y)

            # Ensure valid bounds
            x1 = max(left, min(x1, x2 - cell_w * 0.3))
            x2 = min(right, max(x2, x1 + cell_w * 0.3))
            y1 = max(bottom, min(y1, y2 - cell_h * 0.3))
            y2 = min(top, max(y2, y1 + cell_h * 0.3))

            # Create polygon with slight irregularity
            # Add a small "bite" to make it look less like perfect grid
            if np.random.random() > 0.5:
                # Create L-shaped or irregular polygon
                mid_x = (x1 + x2) / 2
                mid_y = (y1 + y2) / 2

                polygon = Polygon([
                    (x1, y1), (mid_x, y1), (mid_x, mid_y), 
                    (x2, mid_y), (x2, y2), (x1, y2), (x1, y1)
                ])
            else:
                polygon = box(x1, y1, x2, y2)

            area_km2 = polygon.area / 1e6

            # Skip if too small
            if area_km2 < 0.05:
                continue

            zones.append({
                "name": names[zone_id],
                "geometry": polygon,
                "area_km2": round(area_km2, 2)
            })
            zone_id += 1

    gdf = gpd.GeoDataFrame(zones, crs=crs)
    return gdf


def save_synthetic_neighborhoods(gdf, region, cache_dir="data/neighborhoods"):
    """Save to cache so they're reused."""
    cache_file = Path(cache_dir) / f"{region.lower().replace(' ', '_')}_synthetic.geojson"
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    gdf.to_file(cache_file, driver="GeoJSON")
    print(f"[SyntheticNeighborhoods] Saved {len(gdf)} zones to {cache_file}")
    return cache_file


def load_or_generate_neighborhoods(region, raster_bounds, crs="EPSG:32644"):
    """
    Main entry point: load from cache or generate synthetic neighborhoods.
    """
    cache_file = Path("data/neighborhoods") / f"{region.lower().replace(' ', '_')}_synthetic.geojson"

    if cache_file.exists():
        print(f"[Neighborhoods] Loading synthetic from cache: {cache_file}")
        return gpd.read_file(cache_file)

    print(f"[Neighborhoods] Generating synthetic neighborhoods for {region}...")
    gdf = generate_synthetic_neighborhoods(raster_bounds, region, crs=crs)
    save_synthetic_neighborhoods(gdf, region)
    return gdf