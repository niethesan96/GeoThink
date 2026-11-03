# visualize.py
# Run this after executing a workflow to generate a PNG map
# Usage: python visualize.py

import numpy as np
import rasterio
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Patch
from pathlib import Path

# Optional neighborhood overlay
try:
    from osmnx_fetcher import NeighborhoodFetcher, format_neighborhood_table
    NEIGHBORHOOD_AVAILABLE = True
except ImportError:
    NEIGHBORHOOD_AVAILABLE = False

try:
    from landmarks_fetcher import LandmarksFetcher, draw_landmarks_on_axes, add_landmark_legend
    LANDMARKS_AVAILABLE = True
except ImportError:
    LANDMARKS_AVAILABLE = False


def visualize_flood_risk(region: str = "Tiruchirappalli", show_neighborhoods: bool = True, show_landmarks: bool = True):
    # Try clipped first, fall back to full
    risk_path = Path("outputs/flood_risk_clipped.tif")
    if not risk_path.exists():
        risk_path = Path("outputs/flood_risk.tif")
    if not risk_path.exists():
        risk_path = Path("outputs/flood_risk_tmp.tif")  # ← Windows lock fallback

    if not risk_path.exists():
        print("No flood risk file found. Run the pipeline first.")
        return

    print(f"Loading: {risk_path}")

    with rasterio.open(risk_path) as src:
        risk = src.read(1)
        bounds = src.bounds
        crs = src.crs

    # Create the plot
    fig, ax = plt.subplots(1, 1, figsize=(14, 12))

    # Color map: 0=nodata(white), 1=low(green), 2=medium(yellow), 3=high(red)
    colors = ["white", "green", "yellow", "red"]
    from matplotlib.colors import ListedColormap
    cmap = ListedColormap(colors)

    img = ax.imshow(
        risk,
        cmap=cmap,
        vmin=0,
        vmax=3,
        extent=[bounds.left, bounds.right, bounds.bottom, bounds.top]
    )

    # ── NEIGHBORHOOD OVERLAY ──
    neighborhood_stats = []
    if show_neighborhoods and NEIGHBORHOOD_AVAILABLE:
        try:
            fetcher = NeighborhoodFetcher()
            neighborhoods = fetcher.fetch_neighborhoods(region)

            if neighborhoods is not None and len(neighborhoods) > 0:
                # Reproject to raster CRS
                neighborhoods = neighborhoods.to_crs(crs)

                # Draw boundaries with white dashed lines
                neighborhoods.boundary.plot(
                    ax=ax,
                    color="white",
                    linewidth=1.5,
                    linestyle="--",
                    alpha=0.8,
                    label="Neighborhood boundaries"
                )

                # Add labels at centroids
                for idx, row in neighborhoods.iterrows():
                    centroid = row.geometry.centroid
                    name = str(row["name"])[:15]  # Truncate long names

                    # White text with black outline for readability
                    ax.annotate(
                        name,
                        xy=(centroid.x, centroid.y),
                        fontsize=7,
                        fontweight="bold",
                        color="white",
                        ha="center",
                        va="center",
                        path_effects=[
                            plt.matplotlib.patheffects.withStroke(
                                linewidth=2, foreground="black"
                            )
                        ]
                    )

                # Compute stats
                neighborhood_stats = fetcher.compute_neighborhood_stats(
                    neighborhoods, str(risk_path)
                )

                print(f"[Visualize] Drew {len(neighborhoods)} neighborhood boundaries")
        except Exception as e:
            print(f"[Visualize] Neighborhood overlay failed: {e}")

    # ── LANDMARKS OVERLAY ──
    landmarks_data = {}
    if show_landmarks and LANDMARKS_AVAILABLE:
        try:
            fetcher = LandmarksFetcher()
            landmarks_data = fetcher.fetch_landmarks(region)

            if any(v is not None for v in landmarks_data.values()):
                draw_landmarks_on_axes(ax, landmarks_data, crs, region)
                print(f"[Visualize] Drew landmarks: {', '.join(k for k,v in landmarks_data.items() if v is not None)}")
        except Exception as e:
            print(f"[Visualize] Landmarks overlay failed: {e}")

    # Legend
    patches = [
        mpatches.Patch(color="red",    label="High risk   (HAND < 2m)"),
        mpatches.Patch(color="yellow", label="Medium risk (HAND 2–5m)"),
        mpatches.Patch(color="green",  label="Low risk    (HAND > 5m)"),
    ]

    if show_neighborhoods and neighborhood_stats:
        patches.append(
            Patch(edgecolor="white", facecolor="none", linestyle="--", 
                  linewidth=1.5, label="Neighborhood boundaries")
        )

    ax.legend(handles=patches, loc="lower left", fontsize=11, framealpha=0.9)

    # Add landmark legend separately (upper right)
    if show_landmarks and landmarks_data and LANDMARKS_AVAILABLE:
        try:
            add_landmark_legend(ax)
        except Exception:
            pass

    # Labels
    ax.set_title(
        f"GeoThink — Flood Risk Map: {region}, Tamil Nadu",
        fontsize=14, fontweight="bold", pad=15
    )
    ax.set_xlabel("Easting (UTM Zone 44N, meters)", fontsize=10)
    ax.set_ylabel("Northing (UTM Zone 44N, meters)",  fontsize=10)

    # Stats box
    high   = int((risk == 3).sum())
    medium = int((risk == 2).sum())
    low    = int((risk == 1).sum())
    total  = high + medium + low

    stats_text = (
        f"High risk:   {high:>10,} cells ({100*high/total:.1f}%)\n"
        f"Medium risk: {medium:>10,} cells ({100*medium/total:.1f}%)\n"
        f"Low risk:    {low:>10,} cells ({100*low/total:.1f}%)"
    )
    ax.text(
        0.02, 0.97, stats_text,
        transform=ax.transAxes,
        fontsize=9,
        verticalalignment="top",
        fontfamily="monospace",
        bbox=dict(boxstyle="round", facecolor="white", alpha=0.8)
    )

    plt.tight_layout()
    out_path = Path("outputs/flood_risk_map.png")
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    print(f"Map saved to: {out_path}")
    plt.show()

    # Print neighborhood table to console
    if neighborhood_stats:
        print("\n" + format_neighborhood_table(neighborhood_stats))

    return neighborhood_stats


if __name__ == "__main__":
    visualize_flood_risk()