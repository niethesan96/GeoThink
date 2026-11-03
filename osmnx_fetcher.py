# osmnx_fetcher.py
"""
Neighborhood boundary fetcher using OSMnx / Overpass API.
Fetches sub-region boundaries (wards, neighborhoods, suburbs) and computes
per-neighborhood flood risk statistics.
"""

import numpy as np
import rasterio
import geopandas as gpd
from rasterio.features import rasterize
from pathlib import Path
from typing import List, Dict, Optional

# OSMnx is optional — graceful fallback if not installed
try:
    import osmnx as ox
    OSMNX_AVAILABLE = True
except ImportError:
    OSMNX_AVAILABLE = False
    print("[OSMnx] osmnx not installed. Using Overpass API fallback.")


class NeighborhoodFetcher:
    """
    Fetches neighborhood boundaries from OpenStreetMap.

    For Indian cities, OSM has:
    - place=suburb (neighborhoods like Anna Nagar, KK Nagar)
    - place=quarter (smaller areas)
    - admin_level=10 (municipal wards)
    """

    def __init__(self, cache_dir: str = "data/neighborhoods"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def fetch_neighborhoods(
        self,
        region: str,
        place_type: str = "suburb",
        buffer_km: float = 5.0
    ) -> Optional[gpd.GeoDataFrame]:
        """
        Fetch neighborhood boundaries for a region.

        Strategy (most reliable first):
        1. Local cache (GeoJSON from a prior run)
        2. Synthetic neighborhoods (always works, no network needed)
        3. OSMnx/Overpass (optional enhancement — skipped if it times out)

        Overpass is unreliable in production (rate limits, area size
        explosions, multi-minute hangs for large cities like Chennai).
        Synthetic neighborhoods are generated from the raster bounds and
        a hard-coded name database, giving instant, reproducible results.
        OSMnx is still attempted afterward to upgrade to real boundaries
        when the network is fast and the query area is small.
        """
        cache_file = self.cache_dir / f"{region.lower().replace(' ', '_')}_{place_type}.geojson"

        # ── 1. Local cache (fastest) ────────────────────────────────────
        if cache_file.exists():
            print(f"[Neighborhoods] Loading from cache: {cache_file}")
            return gpd.read_file(cache_file)

        # ── 2. Synthetic neighborhoods (always available) ───────────────
        # Import here to avoid circular dependency
        try:
            from synthetic_neighborhoods import load_or_generate_neighborhoods
            import rasterio
            # Try to find any existing risk raster to get proper bounds/CRS
            risk_candidates = [
                Path("outputs/flood_risk_clipped.tif"),
                Path("outputs/flood_risk.tif"),
            ]
            raster_path = next((p for p in risk_candidates if p.exists()), None)

            if raster_path:
                with rasterio.open(raster_path) as src:
                    synth = load_or_generate_neighborhoods(
                        region, src.bounds, str(src.crs)
                    )
                if synth is not None and len(synth) > 0:
                    print(f"[Neighborhoods] Using synthetic boundaries "
                          f"({len(synth)} zones) for {region}")
                    # Cache so next run is instant
                    synth.to_file(cache_file, driver="GeoJSON")
                    # Optionally try to upgrade with real OSMnx data (non-blocking)
                    self._try_osmnx_upgrade(
                        region, place_type, buffer_km, cache_file
                    )
                    return synth
        except Exception as e:
            print(f"[Neighborhoods] Synthetic generation failed: {e}")

        # ── 3. OSMnx direct (last resort, may be slow) ─────────────────
        return self._fetch_from_osmnx(region, place_type, buffer_km, cache_file)

    def _try_osmnx_upgrade(
        self,
        region: str,
        place_type: str,
        buffer_km: float,
        cache_file: Path,
    ):
        """
        Fire-and-forget OSMnx fetch in a background thread.
        If it succeeds it silently overwrites the cache for future runs.
        If it fails or times out (60s) it is ignored — synthetic stays.
        """
        if not OSMNX_AVAILABLE:
            return

        import threading

        def _bg():
            try:
                gdf = self._fetch_from_osmnx(
                    region, place_type, buffer_km, cache_file, timeout=60
                )
                if gdf is not None and len(gdf) > 0:
                    print(f"[Neighborhoods] OSMnx upgrade succeeded "
                          f"({len(gdf)} real boundaries cached)")
            except Exception:
                pass  # silently ignore — synthetic remains

        t = threading.Thread(target=_bg, daemon=True)
        t.start()

    def _fetch_from_osmnx(
        self,
        region: str,
        place_type: str,
        buffer_km: float,
        cache_file: Path,
        timeout: int = 30,
    ) -> Optional[gpd.GeoDataFrame]:
        """Core OSMnx fetch logic, now with timeout guard and area clamping."""
        if not OSMNX_AVAILABLE:
            print("[Neighborhoods] OSMnx not available, cannot fetch boundaries")
            return None

        try:
            print(f"[Neighborhoods] Fetching OSMnx boundaries for {region}...")

            gdf_city = ox.geocode_to_gdf(region)
            if gdf_city.empty:
                print(f"[Neighborhoods] Could not geocode {region}")
                return None

            bounds = gdf_city.total_bounds

            # Clamp buffer for large cities to prevent Overpass area overflow
            city_w_km = (bounds[2] - bounds[0]) * 111.0
            city_h_km = (bounds[3] - bounds[1]) * 111.0
            city_area_km2 = city_w_km * city_h_km

            # ── HARD ABORT for very large cities (Chennai, Mumbai, etc.) ──
            if city_area_km2 > 400:
                print(f"[Neighborhoods] City too large ({city_area_km2:.0f} km²), "
                      f"OSMnx would hang. Using synthetic neighborhoods.")
                return None
            # ─────────────────────────────────────────────────────────────

            if city_area_km2 > 500:
                buffer_km = min(buffer_km, 1.0)
                print(f"[Neighborhoods] Large city ({city_area_km2:.0f} km²), "
                      f"clamping buffer to {buffer_km} km")

            # Raise Overpass max area to suppress subdivision warnings
            ox.settings.max_query_area_size = 2_500_000_000

            buffer_deg = buffer_km / 111.0
            north = bounds[3] + buffer_deg
            south = bounds[1] - buffer_deg
            east  = bounds[2] + buffer_deg
            west  = bounds[0] - buffer_deg

            gdf = None

            # Strategy 1: admin boundaries
            for admin_level in ["8", "9", "10", "7"]:
                try:
                    tags = {"boundary": "administrative", "admin_level": admin_level}
                    result = ox.features_from_bbox(bbox=(north, south, east, west), tags=tags)
                    if not result.empty:
                        polys = result[result.geometry.type.isin(["Polygon", "MultiPolygon"])]
                        if len(polys) >= 3:
                            gdf = polys.copy()
                            print(f"[Neighborhoods] Found {len(gdf)} admin_level={admin_level} boundaries")
                            break
                except Exception:
                    continue

            # Strategy 2: place tags fallback
            if gdf is None or gdf.empty:
                try:
                    tags = {"place": ["suburb", "quarter", "neighbourhood", "village", "town"]}
                    result = ox.features_from_bbox(bbox=(north, south, east, west), tags=tags)
                    if not result.empty:
                        gdf = result[result.geometry.type.isin(["Polygon", "MultiPolygon"])].copy()
                        print(f"[Neighborhoods] Found {len(gdf)} place boundaries (fallback)")
                except Exception:
                    pass

            if gdf is None or gdf.empty:
                return None

            gdf = gdf[gdf.geometry.type.isin(["Polygon", "MultiPolygon"])].copy()

            if "name" in gdf.columns:
                gdf["name"] = gdf["name"].fillna("Unnamed")
            else:
                gdf["name"] = "Unnamed"

            gdf_proj = gdf.to_crs(epsg=32644)
            gdf["area_km2"] = gdf_proj.area / 1e6
            gdf = gdf[["name", "geometry", "area_km2"]].reset_index(drop=True)
            gdf = gdf[(gdf["area_km2"] > 0.1) & (gdf["area_km2"] < 50)]

            if len(gdf) == 0:
                return None

            gdf.to_file(cache_file, driver="GeoJSON")
            print(f"[Neighborhoods] OSMnx: {len(gdf)} boundaries cached to {cache_file}")
            return gdf

        except Exception as e:
            print(f"[Neighborhoods] OSMnx fetch failed: {e}")
            return None

    def compute_neighborhood_stats(
        self,
        neighborhoods: gpd.GeoDataFrame,
        risk_raster_path: str
    ) -> List[Dict]:
        """
        Compute flood risk statistics for each neighborhood.

        Args:
            neighborhoods: GeoDataFrame with name and geometry columns
            risk_raster_path: Path to flood risk raster (1=low, 2=medium, 3=high)

        Returns:
            List of dicts with name, area, and risk percentages
        """
        if not Path(risk_raster_path).exists():
            print("[Neighborhoods] Risk raster not found")
            return []

        stats = []

        with rasterio.open(risk_raster_path) as src:
            risk = src.read(1)
            transform = src.transform
            crs = src.crs
            nodata = src.nodata or 0

            # Reproject neighborhoods to raster CRS
            neighborhoods = neighborhoods.to_crs(crs)

            for idx, row in neighborhoods.iterrows():
                name = row["name"]
                geom = row.geometry

                # Rasterize this neighborhood
                mask = rasterize(
                    [(geom, 1)],
                    out_shape=risk.shape,
                    transform=transform,
                    fill=0,
                    dtype=np.uint8
                )

                # Extract risk values within neighborhood
                neighborhood_risk = risk[mask == 1]
                valid = neighborhood_risk[neighborhood_risk != nodata]

                if len(valid) == 0:
                    continue

                total = len(valid)
                high = int((valid == 3).sum())
                medium = int((valid == 2).sum())
                low = int((valid == 1).sum())

                stats.append({
                    "name": name,
                    "total_cells": total,
                    "high_risk_cells": high,
                    "medium_risk_cells": medium,
                    "low_risk_cells": low,
                    "high_risk_pct": round(100 * high / total, 1),
                    "medium_risk_pct": round(100 * medium / total, 1),
                    "low_risk_pct": round(100 * low / total, 1),
                    "area_km2": round(row.get("area_km2", 0), 2),
                    "risk_score": round((high * 3 + medium * 2 + low * 1) / total, 2)
                })

        # Sort by risk score (descending)
        stats.sort(key=lambda x: x["risk_score"], reverse=True)

        print(f"[Neighborhoods] Computed stats for {len(stats)} neighborhoods")
        return stats

    def get_top_risk_neighborhoods(
        self,
        stats: List[Dict],
        n: int = 5,
        min_high_pct: float = 10.0
    ) -> List[Dict]:
        """Get top N neighborhoods by flood risk."""
        filtered = [s for s in stats if s["high_risk_pct"] >= min_high_pct]
        return filtered[:n]


def format_neighborhood_table(stats: List[Dict]) -> str:
    """Format neighborhood stats as a markdown table."""
    if not stats:
        return "No neighborhood data available."

    lines = [
        "### Neighborhood Risk Rankings",
        "",
        "| Rank | Neighborhood | Area (km²) | High Risk | Medium Risk | Low Risk | Risk Score |",
        "|------|-------------|------------|-----------|-------------|----------|------------|"
    ]

    for i, s in enumerate(stats[:15], 1):  # Top 15
        high_bar = "█" * int(s["high_risk_pct"] / 5)
        row = (
            f"| {i} | **{s['name']}** | {s['area_km2']} | "
            f"{s['high_risk_pct']}% {high_bar} | "
            f"{s['medium_risk_pct']}% | "
            f"{s['low_risk_pct']}% | {s['risk_score']:.2f} |"
        )
        lines.append(row)

    result = "\n".join(lines)
    return result