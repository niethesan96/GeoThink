# multi_region.py
"""
Multi-Region Comparison for GeoThink
Enables side-by-side flood risk analysis of two different regions.
Useful for comparing urban vs rural, coastal vs inland, or pre/post development scenarios.
"""

import numpy as np
import rasterio
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import json


class MultiRegionComparator:
    """
    Compares flood risk analysis results between two regions.
    Generates side-by-side maps, comparative statistics, and ranked insights.
    """

    def __init__(self):
        self.results = {}  # region_name -> result_dict

    def add_result(self, region: str, result: Dict):
        """Store a completed pipeline result for comparison."""
        self.results[region] = result

    def compare_two_regions(self, region_a: str, region_b: str) -> Dict:
        """
        Compare two regions and generate comparative metrics.

        Returns dict with:
        - side_by_side_stats: table data
        - risk_difference: which region is riskier
        - key_insights: human-readable comparison points
        """
        if region_a not in self.results or region_b not in self.results:
            return {"error": "One or both regions not analyzed yet"}

        a = self.results[region_a]
        b = self.results[region_b]

        # Extract stats
        a_stats = a.get("outputs", {}).get("stats", {})
        b_stats = b.get("outputs", {}).get("stats", {})

        if isinstance(a_stats, str):
            try:
                import ast
                a_stats = ast.literal_eval(a_stats)
            except:
                a_stats = {}
        if isinstance(b_stats, str):
            try:
                import ast
                b_stats = ast.literal_eval(b_stats)
            except:
                b_stats = {}

        a_high = a_stats.get("high_risk_cells", 0)
        a_medium = a_stats.get("medium_risk_cells", 0)
        a_low = a_stats.get("low_risk_cells", 0)
        a_total = a_high + a_medium + a_low or 1

        b_high = b_stats.get("high_risk_cells", 0)
        b_medium = b_stats.get("medium_risk_cells", 0)
        b_low = b_stats.get("low_risk_cells", 0)
        b_total = b_high + b_medium + b_low or 1

        # Quality scores — computed after comparison dict is built below
        a_score = a.get("quality_score", 0)
        b_score = b.get("quality_score", 0)

        comparison = {
            "region_a": region_a,
            "region_b": region_b,
            "side_by_side": {
                region_a: {
                    "high_pct": round(100 * a_high / a_total, 1),
                    "medium_pct": round(100 * a_medium / a_total, 1),
                    "low_pct": round(100 * a_low / a_total, 1),
                    "total_cells": a_total,
                    "hazard_mode": a.get("hazard_mode", "unknown"),
                    "pipeline_time": a.get("pipeline_time_sec", 0),
                    "repairs": a.get("repair_attempts", 0) + a.get("runtime_repairs", 0),
                },
                region_b: {
                    "high_pct": round(100 * b_high / b_total, 1),
                    "medium_pct": round(100 * b_medium / b_total, 1),
                    "low_pct": round(100 * b_low / b_total, 1),
                    "total_cells": b_total,
                    "hazard_mode": b.get("hazard_mode", "unknown"),
                    "pipeline_time": b.get("pipeline_time_sec", 0),
                    "repairs": b.get("repair_attempts", 0) + b.get("runtime_repairs", 0),
                }
            },
            "risk_difference": {
                "high_risk_diff": round(100 * a_high / a_total - 100 * b_high / b_total, 1),
                "more_risky_region": region_a if (a_high / a_total) > (b_high / b_total) else region_b,
                "risk_ratio": round((a_high / a_total) / (b_high / b_total), 2) if b_high > 0 else None,
            },
            "key_insights": self._generate_insights(a, b, a_stats, b_stats, region_a, region_b)
        }

        # Attach quality scores now that the dict exists
        comparison["quality_comparison"] = {
            region_a: {"score": a_score, "confidence": a.get("confidence_level", "N/A")},
            region_b: {"score": b_score, "confidence": b.get("confidence_level", "N/A")},
        }

        return comparison

    def _generate_insights(self, a, b, a_stats, b_stats, region_a, region_b) -> List[str]:
        """Generate human-readable comparison insights."""
        insights = []

        a_high = a_stats.get("high_risk_cells", 0)
        a_total = a_high + a_stats.get("medium_risk_cells", 0) + a_stats.get("low_risk_cells", 0) or 1
        b_high = b_stats.get("high_risk_cells", 0)
        b_total = b_high + b_stats.get("medium_risk_cells", 0) + b_stats.get("low_risk_cells", 0) or 1

        a_high_pct = 100 * a_high / a_total
        b_high_pct = 100 * b_high / b_total

        # Risk comparison
        if a_high_pct > b_high_pct * 1.5:
            insights.append(f"**{region_a}** has significantly higher flood risk ({a_high_pct:.1f}% high risk vs {b_high_pct:.1f}% in {region_b})")
        elif b_high_pct > a_high_pct * 1.5:
            insights.append(f"**{region_b}** has significantly higher flood risk ({b_high_pct:.1f}% high risk vs {a_high_pct:.1f}% in {region_a})")
        else:
            insights.append(f"Both regions have similar high-risk proportions ({a_high_pct:.1f}% vs {b_high_pct:.1f}%)")

        # Hazard mode comparison
        a_mode = a.get("hazard_mode", "unknown")
        b_mode = b.get("hazard_mode", "unknown")
        if a_mode != b_mode:
            insights.append(f"Different flood mechanisms: **{region_a}** ({a_mode}) vs **{region_b}** ({b_mode})")

        # Pipeline complexity
        a_repairs = a.get("repair_attempts", 0) + a.get("runtime_repairs", 0)
        b_repairs = b.get("repair_attempts", 0) + b.get("runtime_repairs", 0)
        if a_repairs > b_repairs:
            insights.append(f"**{region_a}** required more AI self-healing ({a_repairs} repairs vs {b_repairs})")
        elif b_repairs > a_repairs:
            insights.append(f"**{region_b}** required more AI self-healing ({b_repairs} repairs vs {a_repairs})")

        # Terrain comparison
        a_terrain = a_stats.get("terrain_type", "plains")
        b_terrain = b_stats.get("terrain_type", "plains")
        if a_terrain != b_terrain:
            insights.append(f"Different terrain types: **{region_a}** ({a_terrain}) vs **{region_b}** ({b_terrain})")

        return insights

    def generate_side_by_side_map(
        self,
        region_a: str,
        region_b: str,
        output_path: str = "outputs/multi_region_comparison.png"
    ) -> str:
        """
        Generate a side-by-side comparison map image.

        Layout:
        [Region A Map] [Region B Map]
        [    Combined Stats Bar Chart    ]
        """
        # Use the artifacts returned by each run; never guess a shared filename.
        risk_a = Path(self.results[region_a]["outputs"]["final_output"])
        risk_b = Path(self.results[region_b]["outputs"]["final_output"])
        if output_path == "outputs/multi_region_comparison.png":
            output_path = str(risk_a.parent / "multi_region_comparison.png")

        if not risk_a.exists() or not risk_b.exists():
            print("[MultiRegion] Risk rasters not found for comparison")
            return None

        fig = plt.figure(figsize=(18, 10))
        gs = fig.add_gridspec(2, 2, height_ratios=[3, 1], hspace=0.3, wspace=0.2)

        # Map A
        ax_a = fig.add_subplot(gs[0, 0])
        self._render_region_map(ax_a, risk_a, region_a)

        # Map B
        ax_b = fig.add_subplot(gs[0, 1])
        self._render_region_map(ax_b, risk_b, region_b)

        # Comparison chart
        ax_chart = fig.add_subplot(gs[1, :])
        self._render_comparison_chart(ax_chart, region_a, region_b)

        plt.savefig(output_path, dpi=150, bbox_inches="tight")
        plt.close()

        print(f"[MultiRegion] Side-by-side map saved to {output_path}")
        return output_path

    def _render_region_map(self, ax, risk_path: Path, region_name: str):
        """Render a single region map on the given axes."""
        with rasterio.open(risk_path) as src:
            risk = src.read(1)
            bounds = src.bounds

        colors = ["white", "green", "yellow", "red"]
        from matplotlib.colors import ListedColormap
        cmap = ListedColormap(colors)

        ax.imshow(
            risk,
            cmap=cmap,
            vmin=0, vmax=3,
            extent=[bounds.left, bounds.right, bounds.bottom, bounds.top]
        )

        # Stats
        high = int((risk == 3).sum())
        medium = int((risk == 2).sum())
        low = int((risk == 1).sum())
        total = high + medium + low or 1

        ax.set_title(
            f"{region_name}\n"
            f"🔴 {100*high/total:.1f}% | 🟡 {100*medium/total:.1f}% | 🟢 {100*low/total:.1f}%",
            fontsize=11, fontweight="bold"
        )
        ax.set_xlabel("Easting (m)", fontsize=9)
        ax.set_ylabel("Northing (m)", fontsize=9)

    def _render_comparison_chart(self, ax, region_a: str, region_b: str):
        """Render a bar chart comparing risk percentages."""
        if region_a not in self.results or region_b not in self.results:
            ax.text(0.5, 0.5, "No data for comparison", ha="center", va="center")
            return

        a_data = self.results[region_a].get("outputs", {}).get("stats", {})
        b_data = self.results[region_b].get("outputs", {}).get("stats", {})

        if isinstance(a_data, str):
            try:
                import ast
                a_data = ast.literal_eval(a_data)
            except:
                a_data = {}
        if isinstance(b_data, str):
            try:
                import ast
                b_data = ast.literal_eval(b_data)
            except:
                b_data = {}

        a_high = a_data.get("high_risk_cells", 0)
        a_med = a_data.get("medium_risk_cells", 0)
        a_low = a_data.get("low_risk_cells", 0)
        a_total = a_high + a_med + a_low or 1

        b_high = b_data.get("high_risk_cells", 0)
        b_med = b_data.get("medium_risk_cells", 0)
        b_low = b_data.get("low_risk_cells", 0)
        b_total = b_high + b_med + b_low or 1

        categories = ["High Risk", "Medium Risk", "Low Risk"]
        a_values = [100*a_high/a_total, 100*a_med/a_total, 100*a_low/a_total]
        b_values = [100*b_high/b_total, 100*b_med/b_total, 100*b_low/b_total]

        x = np.arange(len(categories))
        width = 0.35

        bars_a = ax.bar(x - width/2, a_values, width, label=region_a, color="#e74c3c", alpha=0.8)
        bars_b = ax.bar(x + width/2, b_values, width, label=region_b, color="#3498db", alpha=0.8)

        ax.set_ylabel("Percentage (%)", fontsize=10)
        ax.set_title("Flood Risk Comparison", fontsize=12, fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels(categories)
        ax.legend()
        ax.set_ylim(0, 100)

        # Add value labels on bars
        for bars in [bars_a, bars_b]:
            for bar in bars:
                height = bar.get_height()
                ax.annotate(f"{height:.1f}%",
                            xy=(bar.get_x() + bar.get_width() / 2, height),
                            xytext=(0, 3),
                            textcoords="offset points",
                            ha="center", va="bottom", fontsize=9)

    def format_comparison_table(self, comparison: Dict) -> str:
        """Format comparison results as a markdown table."""
        if "error" in comparison:
            return f"**Error:** {comparison['error']}"

        a_name = comparison["region_a"]
        b_name = comparison["region_b"]
        a_data = comparison["side_by_side"][a_name]
        b_data = comparison["side_by_side"][b_name]

        lines = [
            f"## 📊 {a_name} vs {b_name} — Comparative Analysis",
            "",
            "| Metric | " + a_name + " | " + b_name + " | Difference |",
            "|--------|" + "-" * (len(a_name) + 2) + "|" + "-" * (len(b_name) + 2) + "|------------|",
            f"| **High Risk** | {a_data['high_pct']}% | {b_data['high_pct']}% | {a_data['high_pct'] - b_data['high_pct']:+.1f}% |",
            f"| **Medium Risk** | {a_data['medium_pct']}% | {b_data['medium_pct']}% | {a_data['medium_pct'] - b_data['medium_pct']:+.1f}% |",
            f"| **Low Risk** | {a_data['low_pct']}% | {b_data['low_pct']}% | {a_data['low_pct'] - b_data['low_pct']:+.1f}% |",
            f"| **Hazard Mode** | {a_data['hazard_mode']} | {b_data['hazard_mode']} | — |",
            f"| **Pipeline Time** | {a_data['pipeline_time']}s | {b_data['pipeline_time']}s | {a_data['pipeline_time'] - b_data['pipeline_time']:+.1f}s |",
            f"| **Quality Score** | {comparison.get('quality_comparison', {}).get(a_name, {}).get('score', 'N/A')} | {comparison.get('quality_comparison', {}).get(b_name, {}).get('score', 'N/A')} | — |",
            f"| **AI Repairs** | {a_data['repairs']} | {b_data['repairs']} | {a_data['repairs'] - b_data['repairs']:+d} |",
            "",
            "### 🔍 Key Insights",
            ""
        ]

        for insight in comparison["key_insights"]:
            lines.append(f"- {insight}")

        lines.extend([
            "",
            f"**Conclusion:** **{comparison['risk_difference']['more_risky_region']}** has higher overall flood risk "
            f"({abs(comparison['risk_difference']['high_risk_diff']):.1f}% difference in high-risk areas)."
        ])

        return "\n".join(lines)


def run_dual_region_analysis(
    query_a: str,
    region_a: str,
    query_b: str,
    region_b: str,
    orchestrator
) -> Tuple[Dict, Dict, Dict]:
    """
    Run two separate pipeline analyses and return combined comparison.

    Returns:
        (result_a, result_b, comparison_dict)
    """
    import asyncio

    comparator = MultiRegionComparator()

    # Run both analyses
    print(f"\n{'='*60}")
    print(f"🔄 DUAL REGION ANALYSIS: {region_a} vs {region_b}")
    print(f"{'='*60}\n")

    print(f"[1/2] Analyzing {region_a}...")
    result_a = asyncio.run(orchestrator.run(query=query_a, region=region_a))
    comparator.add_result(region_a, result_a)

    print(f"\n[2/2] Analyzing {region_b}...")
    result_b = asyncio.run(orchestrator.run(query=query_b, region=region_b))
    comparator.add_result(region_b, result_b)

    # Generate comparison
    comparison = comparator.compare_two_regions(region_a, region_b)

    # Generate side-by-side map
    map_path = comparator.generate_side_by_side_map(region_a, region_b)
    if map_path:
        comparison["comparison_map_path"] = map_path

    print(f"\n{'='*60}")
    print("✅ Dual analysis complete!")
    print(f"{'='*60}")

    return result_a, result_b, comparison