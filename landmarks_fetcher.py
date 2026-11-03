# landmarks_fetcher.py
"""
Key landmarks fetcher for GeoThink.
Fetches major geographic features (rivers, roads, railways) from OpenStreetMap
and overlays them on flood risk maps for context and recognizability.
"""
import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# OSMnx optional
try:
    import osmnx as ox
    OSMNX_AVAILABLE = True
except ImportError:
    OSMNX_AVAILABLE = False


class LandmarksFetcher:
    """
    Fetches key landmarks from OpenStreetMap for a given region.

    Landmark types:
    - Rivers: waterway=river (Cauvery, Kaveri, etc.)
    - Major roads: highway=primary, trunk, motorway
    - Railways: railway=rail
    - Lakes/reservoirs: natural=water, water=reservoir
    """

    def __init__(self, cache_dir: str = "data/landmarks"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def fetch_landmarks(
        self,
        region: str,
        landmark_types: List[str] = None,
        buffer_km: float = 10.0
    ) -> Dict[str, Optional[gpd.GeoDataFrame]]:
        """
        Fetch multiple landmark types for a region.

        Args:
            region: City/region name (e.g., "Tiruchirappalli")
            landmark_types: List of types — ["rivers", "roads", "railways", "water_bodies"]
            buffer_km: Search radius around city center

        Returns:
            Dict mapping type to GeoDataFrame (or None if fetch failed)
        """
        if landmark_types is None:
            landmark_types = ["rivers", "roads", "railways"]

        results = {}

        for ltype in landmark_types:
            cache_file = self.cache_dir / f"{region.lower().replace(' ', '_')}_{ltype}.geojson"

            # Check cache
            if cache_file.exists():
                print(f"[Landmarks] Loading {ltype} from cache")
                results[ltype] = gpd.read_file(cache_file)
                continue

            if not OSMNX_AVAILABLE:
                print(f"[Landmarks] OSMnx not available, skipping {ltype}")
                results[ltype] = None
                continue

            try:
                gdf = self._fetch_single_type(region, ltype, buffer_km)
                if gdf is not None and len(gdf) > 0:
                    gdf.to_file(cache_file, driver="GeoJSON")
                    results[ltype] = gdf
                else:
                    results[ltype] = None
            except Exception as e:
                print(f"[Landmarks] Failed to fetch {ltype}: {e}")
                results[ltype] = None

        return results

    def _fetch_single_type(
        self,
        region: str,
        ltype: str,
        buffer_km: float
    ) -> Optional[gpd.GeoDataFrame]:
        """Fetch a single landmark type from OSM."""

        # Get bounding box for region
        gdf_city = ox.geocode_to_gdf(region)
        if gdf_city.empty:
            return None

        bounds = gdf_city.total_bounds
        buffer_deg = buffer_km / 111.0

        # osmnx features_from_bbox expects (north, south, east, west)
        north = bounds[3] + buffer_deg
        south = bounds[1] - buffer_deg
        east  = bounds[2] + buffer_deg
        west  = bounds[0] - buffer_deg

        # Define OSM tags for each landmark type
        tag_map = {
            "rivers":       {"waterway": ["river", "canal"]},
            "roads":        {"highway": ["motorway", "trunk", "primary", "secondary"]},
            "railways":     {"railway": ["rail"]},
            "water_bodies": {"natural": "water"},
            "bridges":      {"man_made": "bridge"},
        }

        tags = tag_map.get(ltype)
        if not tags:
            return None

        gdf = ox.features_from_bbox(bbox=(north, south, east, west), tags=tags)

        if gdf.empty:
            return None

        # Keep only line and polygon geometries — drop points (junctions, stations etc.)
        valid_types = ["LineString", "MultiLineString", "Polygon", "MultiPolygon"]
        gdf = gdf[gdf.geometry.type.isin(valid_types)].copy()

        if gdf.empty:
            return None

        # Extract name if available
        if "name" in gdf.columns:
            gdf["name"] = gdf["name"].fillna("")
        else:
            gdf["name"] = ""

        # Add landmark type column
        gdf["landmark_type"] = ltype

        return gdf[["name", "geometry", "landmark_type"]].reset_index(drop=True)

    def get_known_rivers(self, region: str) -> List[str]:
        """Return known major rivers for a region (for labeling)."""
        river_db = {
            "trichy": ["Cauvery", "Kaveri", "Kollidam", "Noyyal"],
            "tiruchirappalli": ["Cauvery", "Kaveri", "Kollidam"],
            "chennai": ["Adyar", "Cooum", "Kosasthalaiyar"],
            "madurai": ["Vaigai"],
            "coimbatore": ["Noyyal", "Bhavani"],
            "salem": ["Cauvery", "Thirumanimutharu"],
            "thanjavur": ["Cauvery", "Kollidam"],
        }
        return river_db.get(region.lower(), [])

    def get_major_road_names(self, region: str) -> List[str]:
        """Return known major roads for a region."""
        road_db = {
            "trichy": ["NH 38", "NH 81", "NH 83", "Sethu Road"],
            "chennai": ["GST Road", "OMR", "ECR", "Anna Salai"],
            "madurai": ["NH 7", "NH 45B", "Alagar Kovil Road"],
        }
        return road_db.get(region.lower(), [])


def draw_landmarks_on_axes(
    ax,
    landmarks: Dict[str, Optional[gpd.GeoDataFrame]],
    crs,
    region: str = ""
):
    """
    Draw landmarks on a matplotlib axes.

    Args:
        ax: matplotlib Axes object
        landmarks: Dict from fetch_landmarks()
        crs: Target CRS (raster CRS)
        region: Region name for known feature labeling
    """
    fetcher = LandmarksFetcher()

    # ── RIVERS ──
    if landmarks.get("rivers") is not None:
        rivers = landmarks["rivers"].to_crs(crs)
        known_rivers = fetcher.get_known_rivers(region)

        for idx, row in rivers.iterrows():
            name = str(row.get("name", ""))
            is_major = any(kr.lower() in name.lower() for kr in known_rivers) or not name

            # Major rivers: thicker, labeled
            linewidth = 2.5 if is_major else 1.0
            alpha = 0.9 if is_major else 0.5

            rivers.iloc[[idx]].plot(
                ax=ax,
                color="#1E90FF",  # Dodger blue
                linewidth=linewidth,
                alpha=alpha,
                zorder=10
            )

            # Label major rivers
            if is_major and name:
                centroid = row.geometry.centroid
                ax.annotate(
                    name,
                    xy=(centroid.x, centroid.y),
                    fontsize=8,
                    fontweight="bold",
                    color="#0066CC",
                    ha="center",
                    path_effects=[
                        pe.withStroke(
                            linewidth=2, foreground="white", alpha=0.9
                        )
                    ],
                    zorder=11
                )

    # ── ROADS ──
    if landmarks.get("roads") is not None:
        roads = landmarks["roads"].to_crs(crs)

        roads.plot(
            ax=ax,
            color="#FF4500",  # Orange-red
            linewidth=1.0,
            alpha=0.6,
            zorder=9
        )

    # ── RAILWAYS ──
    if landmarks.get("railways") is not None:
        railways = landmarks["railways"].to_crs(crs)

        railways.plot(
            ax=ax,
            color="#8B4513",  # Saddle brown
            linewidth=1.5,
            linestyle="-.",
            alpha=0.7,
            zorder=9
        )

    # ── WATER BODIES ──
    if landmarks.get("water_bodies") is not None:
        water = landmarks["water_bodies"].to_crs(crs)

        water.plot(
            ax=ax,
            facecolor="#87CEEB",  # Sky blue
            edgecolor="#4682B4",  # Steel blue
            linewidth=0.5,
            alpha=0.4,
            zorder=8
        )


def add_landmark_legend(ax):
    """Add legend entries for landmarks."""
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D

    legend_elements = [
        Line2D([0], [0], color="#1E90FF", linewidth=2.5, label="Major River"),
        Line2D([0], [0], color="#1E90FF", linewidth=1.0, alpha=0.5, label="Minor River/Canal"),
        Line2D([0], [0], color="#FF4500", linewidth=1.0, label="Major Road"),
        Line2D([0], [0], color="#8B4513", linewidth=1.5, linestyle="-.", label="Railway"),
        Patch(facecolor="#87CEEB", edgecolor="#4682B4", alpha=0.4, label="Water Body"),
    ]

    ax.legend(
        handles=legend_elements,
        loc="upper right",
        fontsize=8,
        framealpha=0.9,
        title="Key Landmarks",
        title_fontsize=9
    )