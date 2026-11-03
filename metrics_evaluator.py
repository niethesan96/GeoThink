"""
GeoThink — Internal Metrics Evaluator
Computes quality scores from pipeline outputs without external ground truth.
Run after pipeline execution to get a full report card.
"""

import numpy as np
import rasterio
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, field


@dataclass
class MetricsReport:
    """Complete evaluation report for a single pipeline run."""

    # ── Basic Coverage ──
    total_cells: int = 0
    valid_cells: int = 0
    nodata_cells: int = 0
    coverage_pct: float = 0.0

    # ── Risk Distribution ──
    high_risk_cells: int = 0
    medium_risk_cells: int = 0
    low_risk_cells: int = 0
    high_risk_pct: float = 0.0
    medium_risk_pct: float = 0.0
    low_risk_pct: float = 0.0

    # ── Hydrological Sanity ──
    stream_correlation_score: float = 0.0  # 0-100
    hand_stream_overlap_pct: float = 0.0
    offstream_high_risk_pct: float = 0.0
    hydrological_validity: str = "UNKNOWN"

    # ── HAND Quality ──
    hand_mean: float = 0.0
    hand_std: float = 0.0
    hand_min: float = 0.0
    hand_max: float = 0.0
    hand_range: float = 0.0
    hand_negative_pct: float = 0.0  # Should be ~0% (HAND can't be negative)

    # ── Terrain Consistency ──
    terrain_type: str = "unknown"
    threshold_low: float = 0.0
    threshold_high: float = 0.0
    threshold_appropriateness: str = "UNKNOWN"

    # ── DEM Quality ──
    dem_mean: float = 0.0
    dem_elevation_range: float = 0.0
    dem_roughness: float = 0.0

    # ── Stream Network Quality ──
    stream_cells: int = 0
    stream_density_pct: float = 0.0  # % of total area
    stream_threshold_used: int = 0

    # ── Classification Balance ──
    class_balance_score: float = 0.0  # 0-100 (penalizes extreme skew)
    dominant_class_pct: float = 0.0

    # ── Overall Scores ──
    overall_quality_score: float = 0.0  # 0-100 composite
    confidence_level: str = "LOW"
    warnings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


class FloodRiskEvaluator:
    """
    Evaluates flood risk pipeline outputs for internal consistency
    and hydrological validity. No ground truth required.
    """

    def __init__(self, output_dir: str = "outputs"):
        self.output_dir = Path(output_dir)
        self.warnings: List[str] = []
        self.recommendations: List[str] = []

    def evaluate(self, region: str = "") -> MetricsReport:
        """Run full evaluation and return report."""
        self.warnings = []
        self.recommendations = []
        report = MetricsReport()

        # Load all rasters
        risk_path = self._find_raster("flood_risk")
        hand_path = self._find_raster("hand")
        dem_path = self._find_raster("dem_reprojected") or self._find_raster("dem")
        streams_path = self._find_raster("streams")
        flow_acc_path = self._find_raster("flow_accumulation")

        if not risk_path:
            raise FileNotFoundError("No flood risk raster found in outputs/")

        # ── 1. Basic Coverage Metrics ──
        self._compute_coverage(report, risk_path)

        # ── 2. Risk Distribution ──
        self._compute_risk_distribution(report, risk_path)

        # ── 3. HAND Quality ──
        if hand_path:
            self._compute_hand_quality(report, hand_path)

        # ── 4. DEM / Terrain Analysis ──
        if dem_path:
            self._compute_terrain_metrics(report, dem_path)

        # ── 5. Stream Network Quality ──
        if streams_path:
            self._compute_stream_metrics(report, streams_path, risk_path)

        # ── 6. Hydrological Correlation ──
        if streams_path and risk_path:
            self._compute_hydrological_correlation(report, streams_path, risk_path)

        # ── 7. Classification Balance ──
        self._compute_class_balance(report)

        manifest = self.output_dir / "results.json"
        if manifest.exists():
            import json
            data = json.loads(manifest.read_text(encoding="utf-8"))
            thresholds = data.get("stats", {}).get("hand_thresholds", {})
            report.threshold_low = thresholds.get("low_hand", report.threshold_low)
            report.threshold_high = thresholds.get("high_hand", report.threshold_high)
            report.stream_threshold_used = data.get("stream_threshold", 0)

        # ── 8. Threshold Appropriateness ──
        self._evaluate_thresholds(report)

        # ── 9. Composite Score ──
        self._compute_overall_score(report)

        report.warnings = self.warnings
        report.recommendations = self.recommendations

        return report

    def _find_raster(self, name: str) -> Optional[Path]:
        """Find raster with fallback patterns."""
        patterns = [
            self.output_dir / f"{name}.tif",
            self.output_dir / f"{name}_clipped.tif",
            self.output_dir / f"{name}_tmp.tif",
        ]
        for p in patterns:
            if p.exists():
                return p
        matches = sorted(self.output_dir.glob(f"{name}_*.tif"))
        return matches[0] if matches else None

    def _compute_coverage(self, report: MetricsReport, risk_path: Path):
        """Compute basic coverage statistics."""
        with rasterio.open(risk_path) as src:
            risk = src.read(1)
            nodata = src.nodata or 0

        total = risk.size
        valid = np.sum(risk != nodata)
        nodata_count = total - valid

        report.total_cells = int(total)
        report.valid_cells = int(valid)
        report.nodata_cells = int(nodata_count)
        report.coverage_pct = round(100 * valid / total, 2) if total > 0 else 0.0

        if report.coverage_pct < 50:
            self.warnings.append(f"Low coverage: only {report.coverage_pct}% valid cells")

    def _compute_risk_distribution(self, report: MetricsReport, risk_path: Path):
        """Compute risk class distribution."""
        with rasterio.open(risk_path) as src:
            risk = src.read(1)
            nodata = src.nodata or 0

        valid = risk[risk != nodata]
        total = len(valid) or 1

        report.high_risk_cells = int(np.sum(valid == 3))
        report.medium_risk_cells = int(np.sum(valid == 2))
        report.low_risk_cells = int(np.sum(valid == 1))

        report.high_risk_pct = round(100 * report.high_risk_cells / total, 2)
        report.medium_risk_pct = round(100 * report.medium_risk_cells / total, 2)
        report.low_risk_pct = round(100 * report.low_risk_cells / total, 2)

    def _compute_hand_quality(self, report: MetricsReport, hand_path: Path):
        """Evaluate HAND raster quality."""
        with rasterio.open(hand_path) as src:
            hand = src.read(1)
            nodata = src.nodata or -9999

        valid = hand[hand != nodata]
        if len(valid) == 0:
            self.warnings.append("HAND raster has no valid data")
            return

        report.hand_mean = round(float(np.mean(valid)), 2)
        report.hand_std = round(float(np.std(valid)), 2)
        report.hand_min = round(float(np.min(valid)), 2)
        report.hand_max = round(float(np.max(valid)), 2)
        report.hand_range = round(report.hand_max - report.hand_min, 2)

        # HAND should not be negative (elevation >= stream elevation)
        negative = np.sum(valid < 0)
        report.hand_negative_pct = round(100 * negative / len(valid), 2)

        if report.hand_negative_pct > 5:
            self.warnings.append(
                f"{report.hand_negative_pct}% of HAND values are negative "
                "(possible fill_depressions failure)"
            )

        if report.hand_range < 0.5:
            self.warnings.append("HAND range is extremely small (< 0.5m) — possible flat DEM")

    def _compute_terrain_metrics(self, report: MetricsReport, dem_path: Path):
        """Analyze DEM for terrain characteristics."""
        with rasterio.open(dem_path) as src:
            dem = src.read(1)
            nodata = src.nodata or -9999

        valid = dem[dem != nodata]
        if len(valid) == 0:
            return

        report.dem_mean = round(float(np.mean(valid)), 2)
        dem_min = float(np.min(valid))
        dem_max = float(np.max(valid))
        report.dem_elevation_range = round(dem_max - dem_min, 2)

        # Roughness = std / range
        std = float(np.std(valid))
        report.dem_roughness = round(std / (report.dem_elevation_range + 1), 3)

        # Auto-detect terrain type
        if report.dem_mean < 50 and report.dem_roughness < 0.05:
            report.terrain_type = "coastal"
        elif report.dem_roughness > 0.15 or report.dem_mean > 500:
            report.terrain_type = "mountainous"
        else:
            report.terrain_type = "plains"

    def _compute_stream_metrics(self, report: MetricsReport, streams_path: Path, risk_path: Path):
        """Evaluate stream network quality."""
        with rasterio.open(streams_path) as src:
            streams = src.read(1)

        with rasterio.open(risk_path) as src:
            risk = src.read(1)
            nodata = src.nodata or 0

        valid_mask = risk != nodata
        total_valid = np.sum(valid_mask)

        report.stream_cells = int(np.sum(streams > 0))
        report.stream_density_pct = round(100 * report.stream_cells / total_valid, 3) if total_valid > 0 else 0.0

        # Typical stream density: 0.5% - 5% for most watersheds
        if report.stream_density_pct > 10:
            self.warnings.append(
                f"Stream density very high ({report.stream_density_pct}%) — "
                "threshold may be too low"
            )
        elif report.stream_density_pct < 0.1:
            self.warnings.append(
                f"Stream density very low ({report.stream_density_pct}%) — "
                "threshold may be too high or DEM has issues"
            )

    def _compute_hydrological_correlation(self, report: MetricsReport, streams_path: Path, risk_path: Path):
        """Check if high-risk areas correlate with streams (they should)."""
        with rasterio.open(streams_path) as src:
            streams = src.read(1)

        with rasterio.open(risk_path) as src:
            risk = src.read(1)
            nodata = src.nodata or 0

        stream_mask = streams > 0
        valid_mask = risk != nodata

        # On-stream risk
        stream_high = int(np.sum((risk == 3) & stream_mask & valid_mask))
        stream_medium = int(np.sum((risk == 2) & stream_mask & valid_mask))
        stream_low = int(np.sum((risk == 1) & stream_mask & valid_mask))
        total_stream = int(np.sum(stream_mask & valid_mask))

        # Off-stream risk
        offstream_high = int(np.sum((risk == 3) & ~stream_mask & valid_mask))
        total_offstream = int(np.sum(~stream_mask & valid_mask))

        if total_stream > 0:
            report.hand_stream_overlap_pct = round(100 * stream_high / total_stream, 2)

        if total_offstream > 0:
            report.offstream_high_risk_pct = round(100 * offstream_high / total_offstream, 2)

        # Score: high-risk should be MORE concentrated on streams than off-stream
        if report.hand_stream_overlap_pct > report.offstream_high_risk_pct:
            ratio = report.hand_stream_overlap_pct / max(report.offstream_high_risk_pct, 0.1)
            report.stream_correlation_score = min(100, round(50 + 50 * np.log10(ratio), 2))
            report.hydrological_validity = "PASS"
        else:
            report.stream_correlation_score = round(
                50 * report.hand_stream_overlap_pct / max(report.offstream_high_risk_pct, 1), 2
            )
            report.hydrological_validity = "REVIEW"
            self.warnings.append(
                "High-risk areas are NOT concentrated on streams — "
                "possible threshold or HAND calculation issue"
            )

    def _compute_class_balance(self, report: MetricsReport):
        """Evaluate if risk classes are reasonably balanced."""
        total = report.high_risk_cells + report.medium_risk_cells + report.low_risk_cells
        if total == 0:
            return

        # Entropy-based balance score
        proportions = [
            report.high_risk_cells / total,
            report.medium_risk_cells / total,
            report.low_risk_cells / total
        ]

        # Penalize if one class dominates (>80%)
        max_prop = max(proportions)
        report.dominant_class_pct = round(100 * max_prop, 2)

        if max_prop > 0.9:
            report.class_balance_score = round(100 * (1 - max_prop) / 0.1, 2)
            self.warnings.append(
                f"Extreme class imbalance: {report.dominant_class_pct}% in one class"
            )
        elif max_prop > 0.7:
            report.class_balance_score = round(50 + 50 * (0.9 - max_prop) / 0.2, 2)
        else:
            report.class_balance_score = 100.0

        if report.high_risk_pct > 80:
            self.recommendations.append(
                "High-risk percentage is very high — consider raising thresholds"
            )
        elif report.high_risk_pct < 5:
            self.recommendations.append(
                "High-risk percentage is very low — consider lowering thresholds"
            )

    def _evaluate_thresholds(self, report: MetricsReport):
        """Check if thresholds match terrain type."""
        # Extract thresholds from stats if available
        # Default values based on terrain
        if report.terrain_type == "coastal":
            expected_low, expected_high = 0.5, 1.5
        elif report.terrain_type == "mountainous":
            expected_low, expected_high = 2.0, 5.0
        else:  # plains
            expected_low, expected_high = 0.5, 2.0

        expected_low = report.threshold_low
        expected_high = report.threshold_high

        # Check if HAND range is compatible with thresholds
        if report.hand_max < expected_low:
            report.threshold_appropriateness = "MISMATCH"
            self.warnings.append(
                f"HAND max ({report.hand_max}m) is below threshold ({expected_low}m) — "
                "all cells will be high risk"
            )
        elif report.hand_min > expected_high:
            report.threshold_appropriateness = "MISMATCH"
            self.warnings.append(
                f"HAND min ({report.hand_min}m) is above threshold ({expected_high}m) — "
                "all cells will be low risk"
            )
        else:
            report.threshold_appropriateness = "OK"

    def _compute_overall_score(self, report: MetricsReport):
        """Compute composite quality score (0-100)."""
        scores = []
        weights = []

        # Coverage (weight: 15%)
        if report.coverage_pct > 0:
            coverage_score = min(100, report.coverage_pct)
            scores.append(coverage_score)
            weights.append(0.15)

        # Hydrological validity (weight: 30%)
        if report.stream_correlation_score > 0:
            scores.append(report.stream_correlation_score)
            weights.append(0.30)

        # Class balance (weight: 20%)
        scores.append(report.class_balance_score)
        weights.append(0.20)

        # HAND quality (weight: 20%)
        hand_score = 100.0
        if report.hand_negative_pct > 5:
            hand_score -= min(50, report.hand_negative_pct * 2)
        if report.hand_range < 0.5:
            hand_score -= 30
        scores.append(max(0, hand_score))
        weights.append(0.20)

        # Threshold fit (weight: 15%)
        if report.threshold_appropriateness == "OK":
            scores.append(100.0)
        elif report.threshold_appropriateness == "MISMATCH":
            scores.append(0.0)
        else:
            scores.append(50.0)
        weights.append(0.15)

        # Weighted average
        if sum(weights) > 0:
            report.overall_quality_score = round(
                sum(s * w for s, w in zip(scores, weights)) / sum(weights), 2
            )

        # Confidence level
        if report.overall_quality_score >= 85:
            report.confidence_level = "HIGH"
        elif report.overall_quality_score >= 60:
            report.confidence_level = "MEDIUM"
        else:
            report.confidence_level = "LOW"

    def print_report(self, report: MetricsReport, region: str = ""):
        """Print formatted report to console."""
        header = f"╔{'═'*58}╗"
        footer = f"╚{'═'*58}╝"

        print(f"{header}")
        print(f"║{'GEOTHINK FLOOD RISK EVALUATION REPORT':^58}║")
        if region:
            print(f"║{f'Region: {region}':^58}║")
        print(f"╠{'═'*58}╣")

        # Overall Score
        score_bar = self._make_bar(report.overall_quality_score)
        print(f"║  OVERALL QUALITY SCORE: {report.overall_quality_score:>6.1f}/100  {score_bar}  ║")
        print(f"║  Confidence Level: {report.confidence_level:<42}║")
        print(f"╠{'═'*58}╣")

        # Coverage
        print(f"║  📊 COVERAGE                                              ║")
        print(f"║     Valid cells:     {report.valid_cells:>12,} / {report.total_cells:<12,} ║")
        print(f"║     Coverage:        {report.coverage_pct:>12.1f}%                          ║")

        # Risk Distribution
        print(f"╠{'═'*58}╣")
        print(f"║  🌊 RISK DISTRIBUTION                                     ║")
        print(f"║     🔴 High:    {report.high_risk_cells:>10,} cells ({report.high_risk_pct:>6.2f}%)              ║")
        print(f"║     🟡 Medium:  {report.medium_risk_cells:>10,} cells ({report.medium_risk_pct:>6.2f}%)              ║")
        print(f"║     🟢 Low:     {report.low_risk_cells:>10,} cells ({report.low_risk_pct:>6.2f}%)              ║")

        # Hydrological
        print(f"╠{'═'*58}╣")
        print(f"║  🏞️  HYDROLOGICAL VALIDITY                                ║")
        print(f"║     Stream correlation:  {report.stream_correlation_score:>6.1f}/100                      ║")
        print(f"║     Stream overlap:      {report.hand_stream_overlap_pct:>6.2f}% high-risk on streams      ║")
        print(f"║     Off-stream high:     {report.offstream_high_risk_pct:>6.2f}%                       ║")
        print(f"║     Status: {report.hydrological_validity:<48}║")

        # HAND Quality
        print(f"╠{'═'*58}╣")
        print(f"║  📐 HAND QUALITY                                          ║")
        print(f"║     Range:     {report.hand_min:>6.2f}m → {report.hand_max:>6.2f}m (span: {report.hand_range:.2f}m)      ║")
        print(f"║     Mean ± SD: {report.hand_mean:>6.2f} ± {report.hand_std:<6.2f}m                          ║")
        print(f"║     Negative:  {report.hand_negative_pct:>6.2f}% (should be ~0%)                     ║")

        # Terrain
        print(f"╠{'═'*58}╣")
        print(f"║  🏔️  TERRAIN ANALYSIS                                     ║")
        print(f"║     Type: {report.terrain_type:<50}║")
        print(f"║     DEM mean:  {report.dem_mean:>6.2f}m  Range: {report.dem_elevation_range:>6.2f}m              ║")
        print(f"║     Roughness: {report.dem_roughness:>6.3f}                                  ║")

        # Thresholds
        print(f"╠{'═'*58}╣")
        print(f"║  ⚙️  THRESHOLDS                                           ║")
        print(f"║     Low:  {report.threshold_low}m  |  High: {report.threshold_high}m                       ║")
        print(f"║     Fit:  {report.threshold_appropriateness:<48}║")

        # Warnings
        if report.warnings:
            print(f"╠{'═'*58}╣")
            print(f"║  ⚠️  WARNINGS ({len(report.warnings)})                                          ║")
            for w in report.warnings[:5]:
                # Truncate to fit
                msg = w[:52] + "..." if len(w) > 55 else w
                print(f"║     • {msg:<54}║")

        # Recommendations
        if report.recommendations:
            print(f"╠{'═'*58}╣")
            print(f"║  💡 RECOMMENDATIONS ({len(report.recommendations)})                                  ║")
            for r in report.recommendations[:3]:
                msg = r[:52] + "..." if len(r) > 55 else r
                print(f"║     → {msg:<54}║")

        print(f"{footer}")

    def _make_bar(self, value: float, width: int = 20) -> str:
        """Create ASCII progress bar."""
        filled = int(width * value / 100)
        empty = width - filled
        return "█" * filled + "░" * empty

    def to_dict(self, report: MetricsReport) -> dict:
        """Convert report to dictionary for JSON export."""
        return {
            "overall_score": report.overall_quality_score,
            "confidence": report.confidence_level,
            "coverage": {
                "total_cells": report.total_cells,
                "valid_cells": report.valid_cells,
                "coverage_pct": report.coverage_pct,
            },
            "risk_distribution": {
                "high": {"cells": report.high_risk_cells, "pct": report.high_risk_pct},
                "medium": {"cells": report.medium_risk_cells, "pct": report.medium_risk_pct},
                "low": {"cells": report.low_risk_cells, "pct": report.low_risk_pct},
            },
            "hydrological": {
                "stream_correlation_score": report.stream_correlation_score,
                "stream_overlap_pct": report.hand_stream_overlap_pct,
                "offstream_high_risk_pct": report.offstream_high_risk_pct,
                "validity": report.hydrological_validity,
            },
            "hand_quality": {
                "min": report.hand_min,
                "max": report.hand_max,
                "mean": report.hand_mean,
                "std": report.hand_std,
                "negative_pct": report.hand_negative_pct,
            },
            "terrain": {
                "type": report.terrain_type,
                "dem_mean": report.dem_mean,
                "elevation_range": report.dem_elevation_range,
                "roughness": report.dem_roughness,
            },
            "thresholds": {
                "low": report.threshold_low,
                "high": report.threshold_high,
                "appropriateness": report.threshold_appropriateness,
            },
            "warnings": report.warnings,
            "recommendations": report.recommendations,
        }


def main():
    """CLI entry point."""
    import sys
    import json

    region = sys.argv[1] if len(sys.argv) > 1 else ""
    output_json = "--json" in sys.argv

    evaluator = FloodRiskEvaluator()

    try:
        report = evaluator.evaluate(region=region)

        if output_json:
            result = evaluator.to_dict(report)
            print(json.dumps(result, indent=2))
        else:
            evaluator.print_report(report, region=region)

    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        print("   Run the pipeline first to generate output rasters.")
        sys.exit(1)


if __name__ == "__main__":
    main()