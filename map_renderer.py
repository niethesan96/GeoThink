"""Static maps rendered from explicit per-run artifacts."""
from pathlib import Path
LANDMARKS_AVAILABLE = False
from threading import RLock
from functools import wraps

PLOT_LOCK = RLock()

def serialized_plot(function):
    @wraps(function)
    def render(*args, **kwargs):
        with PLOT_LOCK:
            return function(*args, **kwargs)
    return render

@serialized_plot
def _generate_map(region: str, terrain_type: str = "plains", thresholds: dict = None, show_neighborhoods: bool = False, show_landmarks: bool = False, output_dir=None, risk_raster=None) -> str:
    import numpy as np
    import rasterio
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from matplotlib.colors import ListedColormap

    from project_paths import region_slug as slugify, OUTPUT_DIR
    region_slug = slugify(region)
    out_dir = Path(output_dir) if output_dir else OUTPUT_DIR

    # Priority: region-stamped outputs first to prevent stale cross-region data.
    risk_path = Path(risk_raster) if risk_raster else None
    for candidate in ([] if risk_path else [
        out_dir / f"flood_risk_{region_slug}_clipped.tif",
        out_dir / f"flood_risk_{region_slug}.tif",
        out_dir / "flood_risk_clipped.tif",
        out_dir / "flood_risk.tif",
        out_dir / "flood_risk_tmp.tif",
    ]):
        if candidate.exists():
            risk_path = candidate
            break

    if risk_path is None:
        print(f"[Map] No flood risk raster found for region '{region}'")
        return None

    print(f"[Map] Using risk raster: {risk_path}")

    with rasterio.open(risk_path) as _chk:
        if _chk.read(1).max() == 0:
            print("[Map] WARNING: risk raster is all-zero — may be stale data")

    fig, ax = plt.subplots(figsize=(14, 10))

    # Layer 1: Hillshade if available
    hillshade_path = out_dir / "hillshade.tif"
    if hillshade_path.exists():
        with rasterio.open(hillshade_path) as src:
            hillshade = src.read(1)
            bounds = src.bounds
        ax.imshow(
            hillshade,
            cmap='gray',
            extent=[bounds.left, bounds.right, bounds.bottom, bounds.top],
            alpha=0.5,
            zorder=1
        )

    # Layer 2: DEM terrain background — rendered only if extents match risk raster
    dem_path = out_dir / f"dem_reprojected_{region_slug}.tif"
    if not dem_path.exists():
        dem_path = out_dir / "dem_reprojected.tif"
    if dem_path.exists():
        try:
            with rasterio.open(dem_path) as src:
                dem = src.read(1).astype(np.float32)
                dem_bounds = src.bounds
                nodata = src.nodata if src.nodata is not None else -9999

            # Only render DEM if it spatially overlaps the risk raster
            # (prevents teal blocks from a mismatched prior-run DEM)
            with rasterio.open(risk_path) as rsrc:
                risk_bounds = rsrc.bounds

            bounds_match = (
                abs(dem_bounds.left   - risk_bounds.left)   < 5000 and
                abs(dem_bounds.right  - risk_bounds.right)  < 5000 and
                abs(dem_bounds.bottom - risk_bounds.bottom) < 5000 and
                abs(dem_bounds.top    - risk_bounds.top)    < 5000
            )

            if bounds_match:
                dem_masked = np.where((dem == nodata) | (dem < -1000), np.nan, dem)
                valid_min, valid_max = np.nanmin(dem_masked), np.nanmax(dem_masked)
                if valid_max > valid_min:
                    dem_norm = (dem_masked - valid_min) / (valid_max - valid_min)
                    dem_rgba = plt.cm.terrain(dem_norm)
                    dem_rgba[np.isnan(dem_masked)] = [0, 0, 0, 0]
                    ax.imshow(
                        dem_rgba,
                        extent=[dem_bounds.left, dem_bounds.right, dem_bounds.bottom, dem_bounds.top],
                        alpha=0.25,
                        zorder=2
                    )
            else:
                print(f"[Map] DEM bounds mismatch — skipping terrain background")
        except Exception as e:
            print(f"[Map] DEM layer skipped: {e}")

    # Layer 3: Flood risk overlay
    with rasterio.open(risk_path) as src:
        risk = src.read(1)
        bounds = src.bounds
        crs = src.crs

    risk_rgba = np.zeros((*risk.shape, 4), dtype=np.float32)
    risk_rgba[risk == 3] = [0.9, 0.2, 0.2, 0.7]
    risk_rgba[risk == 2] = [0.95, 0.6, 0.1, 0.5]
    risk_rgba[risk == 1] = [0.2, 0.8, 0.4, 0.2]

    ax.imshow(
        risk_rgba,
        extent=[bounds.left, bounds.right, bounds.bottom, bounds.top],
        zorder=3
    )

    # Layer 4: Neighborhood boundaries — DISABLED to prevent OSM timeouts
    # if show_neighborhoods and NEIGHBORHOOD_AVAILABLE:
    #     try:
    #         from synthetic_neighborhoods import load_or_generate_neighborhoods
    #         ...
    #     except Exception as e:
    #         print(f"[Map] Neighborhood overlay skipped: {e}")

    # ── LANDMARKS OVERLAY ── DISABLED to prevent OSM timeouts
    landmarks_data = {}
    # if show_landmarks and LANDMARKS_AVAILABLE:
    #     try:
    #         fetcher = LandmarksFetcher()
    #         landmarks_data = fetcher.fetch_landmarks(region)
    #         ...
    #     except Exception as e:
    #         print(f"[Map] Landmarks overlay skipped: {e}")

    # Legend with contextual thresholds
    low_m = thresholds.get("low_hand", 2.0) if thresholds else 2.0
    high_m = thresholds.get("high_hand", 5.0) if thresholds else 5.0
    
    patches = [
        mpatches.Patch(color="#e74c3c", label=f"High susceptibility (HAND <= {low_m}m)"),
        mpatches.Patch(color="#f39c12", label=f"Medium risk (HAND {low_m}–{high_m}m)"),
        mpatches.Patch(color="#2ecc71", label=f"Low risk    (HAND > {high_m}m)"),
    ]

    if show_neighborhoods:
        patches.append(
            mpatches.Patch(edgecolor="white", facecolor="none", linestyle="--",
                          linewidth=1.2, label="Neighborhoods")
        )

    if show_landmarks and landmarks_data and LANDMARKS_AVAILABLE:
        try:
            add_landmark_legend(ax)
        except Exception:
            pass
    ax.legend(handles=patches, loc="lower left", fontsize=11, framealpha=0.9)

    # Title with terrain type
    ax.set_title(
        f"GeoThink — {terrain_type.capitalize()} Terrain: HAND Flood Susceptibility: {region}",
        fontsize=14, fontweight="bold", pad=15
    )
    ax.set_xlabel(f"Easting ({crs}, meters)", fontsize=10)
    ax.set_ylabel(f"Northing ({crs}, meters)", fontsize=10)

    # Stats box
    high = int((risk == 3).sum())
    medium = int((risk == 2).sum())
    low = int((risk == 1).sum())
    total = high + medium + low or 1

    stats_text = (
        f"High risk:   {high:>10,} cells ({100*high/total:.1f}%)\n"
        f"Medium risk: {medium:>10,} cells ({100*medium/total:.1f}%)\n"
        f"Low risk:    {low:>10,} cells ({100*low/total:.1f}%)"
    )
    ax.text(
        0.02, 0.98, stats_text,
        transform=ax.transAxes,
        fontsize=9,
        verticalalignment="top",
        fontfamily="monospace",
        bbox=dict(boxstyle="round", facecolor="white", alpha=0.9, edgecolor="gray")
    )

    # Terrain description
    if thresholds:
        desc = thresholds.get("description", "")
        ax.text(
            0.98, 0.02, desc,
            transform=ax.transAxes,
            fontsize=8,
            horizontalalignment="right",
            verticalalignment="bottom",
            bbox=dict(boxstyle="round", facecolor="lightyellow", alpha=0.8, edgecolor="orange")
        )

    fig.text(0.5, 0.005, "Terrain-based screening | thresholds are heuristic | unclassified cells are transparent", ha="center", fontsize=8)
    plt.tight_layout()
    out = str(out_dir / "flood_risk_map.png")
    plt.savefig(out, dpi=150, bbox_inches="tight")
    plt.close()
    return out



