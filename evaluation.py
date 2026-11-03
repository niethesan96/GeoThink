# evaluation.py
"""
Evaluation metrics for GeoThink pipeline.
Tracks technical performance, ground-truth IoU, and scientific benchmarks.
"""

import time
import numpy as np
import rasterio
from pathlib import Path
from typing import Dict, Optional


class PipelineEvaluator:
    """Tracks pipeline performance metrics across runs."""

    def __init__(self):
        self.metrics = {
            "total_queries": 0,
            "validation_passed_first_try": 0,
            "validation_required_repair": 0,
            "repair_successful": 0,
            "repair_failed": 0,
            "execution_success": 0,
            "execution_failed": 0,
            "avg_pipeline_time_ms": 0,
            "pipeline_times_ms": [],
        }

    def record_validation(
        self,
        passed_first_try: bool,
        repair_attempts: int,
        repair_success: bool,
    ):
        self.metrics["total_queries"] += 1
        if passed_first_try:
            self.metrics["validation_passed_first_try"] += 1
        else:
            self.metrics["validation_required_repair"] += 1
            if repair_success:
                self.metrics["repair_successful"] += 1
            else:
                self.metrics["repair_failed"] += 1

    def record_execution(self, success: bool, duration_ms: float):
        if success:
            self.metrics["execution_success"] += 1
        else:
            self.metrics["execution_failed"] += 1
        self.metrics["pipeline_times_ms"].append(duration_ms)
        self.metrics["avg_pipeline_time_ms"] = float(
            np.mean(self.metrics["pipeline_times_ms"])
        )

    def get_summary(self) -> Dict:
        total = self.metrics["total_queries"] or 1
        repair_total = self.metrics["validation_required_repair"]

        # Show "N/A (no repairs needed)" instead of misleading "0.0%"
        # when validation passed first-try every time.
        if repair_total == 0:
            healing_rate = "N/A (no repairs needed)"
        else:
            healing_rate = (
                f"{self.metrics['repair_successful'] / repair_total * 100:.1f}%"
            )

        return {
            "workflow_validation_rate": (
                f"{self.metrics['validation_passed_first_try'] / total * 100:.1f}%"
            ),
            "self_healing_success_rate": healing_rate,
            "execution_success_rate": (
                f"{self.metrics['execution_success'] / total * 100:.1f}%"
            ),
            "avg_pipeline_time_sec": (
                f"{self.metrics['avg_pipeline_time_ms'] / 1000:.1f}s"
            ),
            "total_queries_processed": self.metrics["total_queries"],
        }


# ─────────────────────────────────────────────────────────────
# GROUND TRUTH EVALUATION  (ISRO Bhuvan / any flood shapefile)
# ─────────────────────────────────────────────────────────────

def evaluate_against_ground_truth(
    risk_path: str,
    gt_shapefile: str,
    output_dir: str = "outputs",
    high_risk_value: int = 3,
) -> Dict:
    """
    Compare predicted flood risk against a real flood shapefile.

    Rasterises the ground-truth shapefile to match the prediction grid,
    then computes IoU, Accuracy, Precision, Recall and F1 for the
    high-risk class.  Also saves a colour-coded TP/TN/FP/FN difference
    map as a GeoTIFF.

    Parameters
    ----------
    risk_path       : path to the predicted flood risk raster (uint8, 1-3)
    gt_shapefile    : path to a polygon shapefile marking flooded areas
    output_dir      : directory to write the difference map
    high_risk_value : value in risk_path that means "flood" (default 3)

    Returns
    -------
    dict with IoU, accuracy, precision, recall, F1, pixel counts, and
    the path to the difference-map GeoTIFF.
    """
    import geopandas as gpd
    from rasterio.features import rasterize
    from shapely.geometry import mapping

    if not Path(risk_path).exists():
        return {"error": f"Prediction raster not found: {risk_path}"}
    if not Path(gt_shapefile).exists():
        return {"error": f"Ground-truth shapefile not found: {gt_shapefile}"}

    # ── 1. Load prediction ──────────────────────────────────
    with rasterio.open(risk_path) as src:
        pred = src.read(1)
        profile = src.profile.copy()
        transform = src.transform
        crs = src.crs
        height, width = pred.shape

    pred_binary = (pred == high_risk_value).astype(np.uint8)

    # ── 2. Rasterise ground truth ───────────────────────────
    gdf = gpd.read_file(gt_shapefile)
    gdf = gdf.to_crs(crs)

    shapes = [(mapping(geom), 1) for geom in gdf.geometry if geom is not None]

    if shapes:
        gt_binary = rasterize(
            shapes=shapes,
            out_shape=(height, width),
            transform=transform,
            fill=0,
            dtype=np.uint8,
        )
    else:
        gt_binary = np.zeros((height, width), dtype=np.uint8)

    # ── 3. Confusion matrix ─────────────────────────────────
    valid = pred != 0  # exclude nodata
    TP = int(np.sum((pred_binary == 1) & (gt_binary == 1) & valid))
    TN = int(np.sum((pred_binary == 0) & (gt_binary == 0) & valid))
    FP = int(np.sum((pred_binary == 1) & (gt_binary == 0) & valid))
    FN = int(np.sum((pred_binary == 0) & (gt_binary == 1) & valid))

    total = TP + TN + FP + FN or 1
    precision = TP / (TP + FP) if (TP + FP) > 0 else 0.0
    recall    = TP / (TP + FN) if (TP + FN) > 0 else 0.0
    f1        = (
        2 * precision * recall / (precision + recall)
        if (precision + recall) > 0
        else 0.0
    )
    iou       = TP / (TP + FP + FN) if (TP + FP + FN) > 0 else 0.0
    accuracy  = (TP + TN) / total

    # ── 4. Difference map (TP=1, TN=2, FP=3, FN=4) ─────────
    diff = np.zeros((height, width), dtype=np.uint8)
    diff[(pred_binary == 1) & (gt_binary == 1) & valid] = 1  # TP – green
    diff[(pred_binary == 0) & (gt_binary == 0) & valid] = 2  # TN – blue
    diff[(pred_binary == 1) & (gt_binary == 0) & valid] = 3  # FP – orange
    diff[(pred_binary == 0) & (gt_binary == 1) & valid] = 4  # FN – red

    diff_path = Path(output_dir) / "ground_truth_diff.tif"
    diff_profile = profile.copy()
    diff_profile.update(dtype=rasterio.uint8, nodata=0)
    with rasterio.open(diff_path, "w", **diff_profile) as dst:
        dst.write(diff, 1)

    # ── 5. PNG visual ───────────────────────────────────────
    png_path = _render_diff_map(diff, str(diff_path), output_dir)

    return {
        "iou":            round(iou, 4),
        "accuracy":       round(accuracy, 4),
        "precision":      round(precision, 4),
        "recall":         round(recall, 4),
        "f1_score":       round(f1, 4),
        "TP":             TP,
        "TN":             TN,
        "FP":             FP,
        "FN":             FN,
        "total_valid_px": total,
        "diff_tif_path":  str(diff_path),
        "diff_png_path":  png_path or "",
    }


def _render_diff_map(
    diff: np.ndarray,
    tif_path: str,
    output_dir: str,
) -> Optional[str]:
    """
    Render the TP/TN/FP/FN difference array as a colour PNG.

    Colours
    -------
    1 = TP  →  green   (#2ecc71)
    2 = TN  →  light-grey
    3 = FP  →  orange  (#e67e22)
    4 = FN  →  red     (#e74c3c)
    """
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import matplotlib.patches as mpatches
        from matplotlib.colors import ListedColormap

        cmap = ListedColormap(
            ["#f0f0f0", "#2ecc71", "#bdc3c7", "#e67e22", "#e74c3c"]
        )

        fig, ax = plt.subplots(figsize=(12, 9))
        ax.imshow(diff, cmap=cmap, vmin=0, vmax=4, interpolation="nearest")

        patches = [
            mpatches.Patch(color="#2ecc71", label="True Positive (correctly flooded)"),
            mpatches.Patch(color="#bdc3c7", label="True Negative (correctly dry)"),
            mpatches.Patch(color="#e67e22", label="False Positive (over-predicted)"),
            mpatches.Patch(color="#e74c3c", label="False Negative (missed flood)"),
        ]
        ax.legend(handles=patches, loc="lower left", fontsize=10, framealpha=0.9)
        ax.set_title(
            "GeoThink — Ground Truth Comparison (HAND Flood Prediction)",
            fontsize=13, fontweight="bold",
        )
        ax.axis("off")

        plt.tight_layout()
        png_path = str(Path(output_dir) / "ground_truth_diff.png")
        plt.savefig(png_path, dpi=150, bbox_inches="tight")
        plt.close()
        return png_path

    except Exception as e:
        print(f"[Evaluation] Diff map render failed: {e}")
        return None


# ─────────────────────────────────────────────────────────────
# SCIENTIFIC COMPARISON  (HAND vs raw elevation)
# ─────────────────────────────────────────────────────────────

def compare_hand_vs_elevation(
    hand_path: str,
    dem_path: str,
    risk_path: str,
) -> Dict:
    """
    Compare HAND-based classification vs. what elevation-based would produce.
    Demonstrates why HAND is the scientifically superior approach.
    """
    with rasterio.open(hand_path) as src:
        hand = src.read(1)
        hand_nodata = src.nodata or -9999

    with rasterio.open(dem_path) as src:
        dem = src.read(1)
        dem_nodata = src.nodata or -9999

    with rasterio.open(risk_path) as src:
        risk = src.read(1)

    valid = (hand != hand_nodata) & (dem != dem_nodata) & (risk > 0)

    hand_v = hand[valid]
    dem_v  = dem[valid]
    risk_v = risk[valid]

    high_m   = risk_v == 3
    medium_m = risk_v == 2
    low_m    = risk_v == 1

    def safe_mean(arr, mask):
        return float(np.mean(arr[mask])) if np.any(mask) else 0.0

    def safe_range(arr, mask):
        if not np.any(mask):
            return "N/A"
        return f"{float(np.min(arr[mask])):.1f} – {float(np.max(arr[mask])):.1f}m"

    return {
        "hand_high_risk_mean":   safe_mean(hand_v, high_m),
        "hand_medium_risk_mean": safe_mean(hand_v, medium_m),
        "hand_low_risk_mean":    safe_mean(hand_v, low_m),
        "dem_high_risk_mean":    safe_mean(dem_v,  high_m),
        "dem_medium_risk_mean":  safe_mean(dem_v,  medium_m),
        "dem_low_risk_mean":     safe_mean(dem_v,  low_m),
        "high_risk_hand_range":  safe_range(hand_v, high_m),
        "total_cells_analyzed":  int(np.sum(valid)),
    }


# ─────────────────────────────────────────────────────────────
# STREAM CORRELATION  (hydrological sanity check)
# ─────────────────────────────────────────────────────────────

def evaluate_stream_correlation(streams_path: str, risk_path: str) -> Dict:
    """
    Check if high-risk areas actually overlap with stream networks.
    Validates that HAND output makes hydrological sense.
    """
    with rasterio.open(streams_path) as src:
        streams = src.read(1)

    with rasterio.open(risk_path) as src:
        risk = src.read(1)

    stream_cells = streams > 0

    stream_high   = int(np.sum((risk == 3) &  stream_cells))
    stream_medium = int(np.sum((risk == 2) &  stream_cells))
    stream_low    = int(np.sum((risk == 1) &  stream_cells))
    total_stream  = int(np.sum(stream_cells))

    off_high   = int(np.sum((risk == 3) & ~stream_cells))
    off_medium = int(np.sum((risk == 2) & ~stream_cells))
    off_low    = int(np.sum((risk == 1) & ~stream_cells))
    total_off  = int(np.sum(~stream_cells & (risk > 0)))

    s_high_pct   = stream_high   / max(total_stream, 1) * 100
    off_high_pct = off_high      / max(total_off,    1) * 100

    return {
        "stream_cells_total":      total_stream,
        "stream_high_risk_pct":    f"{s_high_pct:.1f}%",
        "stream_medium_risk_pct":  f"{stream_medium / max(total_stream, 1) * 100:.1f}%",
        "stream_low_risk_pct":     f"{stream_low    / max(total_stream, 1) * 100:.1f}%",
        "offstream_high_risk_pct": f"{off_high_pct:.1f}%",
        "hydrological_validity":   "PASS" if s_high_pct > off_high_pct else "REVIEW",
    }

# ─────────────────────────────────────────────────────────────
# NEW: INTERNAL METRICS EVALUATION (no ground truth needed)
# ─────────────────────────────────────────────────────────────

def evaluate_internal_metrics(
    risk_path: str,
    hand_path: str = None,
    dem_path: str = None,
    streams_path: str = None,
    region: str = ""
) -> Dict:
    """
    Compute internal quality metrics without ground truth.

    Returns dict with scores for:
    - Coverage quality
    - Risk distribution balance
    - Hydrological validity (stream correlation)
    - HAND raster quality
    - Threshold appropriateness
    - Overall composite score (0-100)
    """
    metrics = {
        "region": region,
        "overall_score": 0.0,
        "confidence": "LOW",
        "coverage": {},
        "risk_distribution": {},
        "hydrological": {},
        "hand_quality": {},
        "warnings": [],
        "recommendations": []
    }

    warnings = []
    recommendations = []

    # Load risk raster
    with rasterio.open(risk_path) as src:
        risk = src.read(1)
        nodata = src.nodata or 0

    total = risk.size
    valid = risk[risk != nodata]
    valid_count = len(valid)

    # Coverage
    metrics["coverage"] = {
        "total_cells": int(total),
        "valid_cells": int(valid_count),
        "coverage_pct": round(100 * valid_count / total, 2)
    }

    # Risk distribution
    high = int(np.sum(valid == 3))
    medium = int(np.sum(valid == 2))
    low = int(np.sum(valid == 1))
    total_risk = high + medium + low or 1

    metrics["risk_distribution"] = {
        "high": {"cells": high, "pct": round(100*high/total_risk, 2)},
        "medium": {"cells": medium, "pct": round(100*medium/total_risk, 2)},
        "low": {"cells": low, "pct": round(100*low/total_risk, 2)},
    }

    # Class balance check
    proportions = [high/total_risk, medium/total_risk, low/total_risk]
    max_prop = max(proportions)
    if max_prop > 0.9:
        warnings.append(f"Extreme imbalance: {max_prop*100:.1f}% in one class")

    # Hydrological correlation
    if streams_path and Path(streams_path).exists():
        with rasterio.open(streams_path) as src:
            streams = src.read(1)

        stream_mask = streams > 0
        stream_high = int(np.sum((risk == 3) & stream_mask & (risk != nodata)))
        total_stream = int(np.sum(stream_mask & (risk != nodata)))
        offstream_high = int(np.sum((risk == 3) & ~stream_mask & (risk != nodata)))
        total_offstream = int(np.sum(~stream_mask & (risk != nodata)))

        s_high_pct = 100 * stream_high / max(total_stream, 1)
        off_high_pct = 100 * offstream_high / max(total_offstream, 1)

        metrics["hydrological"] = {
            "stream_overlap_pct": round(s_high_pct, 2),
            "offstream_high_risk_pct": round(off_high_pct, 2),
            "validity": "PASS" if s_high_pct > off_high_pct else "REVIEW"
        }

        if s_high_pct <= off_high_pct:
            warnings.append("High-risk areas not concentrated on streams")

    # HAND quality
    if hand_path and Path(hand_path).exists():
        with rasterio.open(hand_path) as src:
            hand = src.read(1)
            h_nodata = src.nodata or -9999

        h_valid = hand[hand != h_nodata]
        if len(h_valid) > 0:
            metrics["hand_quality"] = {
                "min": round(float(np.min(h_valid)), 2),
                "max": round(float(np.max(h_valid)), 2),
                "mean": round(float(np.mean(h_valid)), 2),
                "std": round(float(np.std(h_valid)), 2),
                "negative_pct": round(100 * np.sum(h_valid < 0) / len(h_valid), 2)
            }

            if metrics["hand_quality"]["negative_pct"] > 5:
                warnings.append("High negative HAND values — possible depression fill failure")

    # Overall score (simplified)
    scores = []
    weights = []

    # Coverage
    scores.append(min(100, metrics["coverage"]["coverage_pct"]))
    weights.append(0.2)

    # Hydrological
    if "validity" in metrics.get("hydrological", {}):
        hyd_score = 100 if metrics["hydrological"]["validity"] == "PASS" else 40
        scores.append(hyd_score)
        weights.append(0.4)

    # Balance
    balance_score = 100 if max_prop < 0.7 else (50 if max_prop < 0.9 else 10)
    scores.append(balance_score)
    weights.append(0.2)

    # HAND
    hand_score = 100
    if metrics.get("hand_quality", {}).get("negative_pct", 0) > 5:
        hand_score -= 30
    scores.append(hand_score)
    weights.append(0.2)

    overall = sum(s * w for s, w in zip(scores, weights)) / sum(weights)
    metrics["overall_score"] = round(overall, 2)
    metrics["confidence"] = "HIGH" if overall >= 80 else "MEDIUM" if overall >= 60 else "LOW"
    metrics["warnings"] = warnings
    metrics["recommendations"] = recommendations

    return metrics