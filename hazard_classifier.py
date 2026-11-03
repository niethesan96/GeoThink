# hazard_classifier.py
"""
Hazard Mode Classification for GeoThink
Distinguishes coastal flooding (storm surge/tidal) vs fluvial flooding (river overflow)
and applies scientifically appropriate processing pipelines.
"""

import numpy as np
import rasterio
from pathlib import Path
from typing import Dict, Literal
from dataclasses import dataclass


@dataclass
class HazardProfile:
    """Classification result with recommended processing path."""
    mode: Literal["coastal", "fluvial", "compound"]
    confidence: float  # 0.0-1.0
    reasoning: str
    recommended_thresholds: Dict[str, float]
    required_steps: list
    dem_source_hint: str


class HazardClassifier:
    """
    Analyzes query + region to determine flood hazard mode.

    Coastal flooding: Driven by storm surge, tidal inundation, sea level rise.
        - Key factors: elevation above MSL, distance from coastline, coastal slope
        - HAND is less relevant; need bathymetry + tidal data
        - Tighter thresholds (0.5-1.5m)

    Fluvial flooding: Driven by river overflow, heavy rainfall runoff.
        - Key factors: HAND, stream network density, catchment area
        - Standard HAND methodology applies
        - Terrain-dependent thresholds (0.5-5.0m)

    Compound: Both coastal and fluvial factors present.
        - e.g., delta regions, estuaries
        - Need combined analysis
    """

    # Coastal keywords that trigger coastal mode
    COASTAL_KEYWORDS = {
        "coastal", "sea", "ocean", "beach", "shore", "tidal", "storm surge",
        "cyclone", "tsunami", "salinity", "estuary", "delta", "backwater",
        "mangrove", "lagoon", "bay", "gulf", "marina", "port", "harbor",
        "pondicherry", "chennai", "mumbai", "goa", "kerala", "kochi", "vizag",
        "puri", "kolkata", "sundarbans", "kutch", "gujarat coast"
    }

    # Fluvial keywords
    FLUVIAL_KEYWORDS = {
        "river", "stream", "floodplain", "watershed", "catchment", "basin",
        "monsoon", "rainfall", "runoff", "drainage", "tributary", "confluence",
        "dam", "reservoir", "overflow", "bank", "levee", "embankment",
        "cauvery", "kaveri", "godavari", "krishna", "yamuna", "ganga", "brahmaputra",
        "narmada", "tapti", "mahanadi", "pennar", "vaigai", "thamirabarani"
    }

    # Coastal regions in India (low-lying, near sea)
    COASTAL_REGIONS = {
        "chennai", "pondicherry", "puducherry", "cuddalore", "nagapattinam",
        "velankanni", "tuticorin", "thoothukudi", "kanyakumari", "kochi",
        "kozhikode", "kannur", "kasaragod", "mangalore", "udupi", "karwar",
        "goa", "mumbai", "thane", "vasai", "alibag", "ratnagiri", "ganpatipule",
        "porbandar", "dwarka", "bhavnagar", "surat", "bharuch", "kutch",
        "puri", "chandipur", "digha", "sundarbans", "haldia", "kolkata"
    }

    # Known riverine/cities far from coast
    FLUVIAL_REGIONS = {
        "trichy", "tiruchirappalli", "madurai", "salem", "erode", "coimbatore",
        "karur", "namakkal", "dindigul", "theni", "sivaganga", "ramanathapuram",
        "hyderabad", "bangalore", "bengaluru", "mysore", "hubli", "belgaum",
        "pune", "nashik", "nagpur", "indore", "bhopal", "jaipur", "delhi",
        "lucknow", "kanpur", "varanasi", "patna", "ranchi", "jamshedpur"
    }

    @classmethod
    def classify(cls, query: str, region: str, dem_path: str = None) -> HazardProfile:
        """
        Classify flood hazard mode from query text and region name.
        Optionally analyzes DEM if available.
        """
        query_lower = query.lower()
        region_lower = region.lower().strip()

        coastal_score = 0
        fluvial_score = 0
        reasons = []

        # 1. Keyword analysis
        for kw in cls.COASTAL_KEYWORDS:
            if kw in query_lower or kw in region_lower:
                coastal_score += 2
                reasons.append(f"Coastal keyword: '{kw}'")

        for kw in cls.FLUVIAL_KEYWORDS:
            if kw in query_lower or kw in region_lower:
                fluvial_score += 2
                reasons.append(f"Fluvial keyword: '{kw}'")

        # 2. Region database lookup
        if region_lower in cls.COASTAL_REGIONS:
            coastal_score += 3
            reasons.append(f"Known coastal region: {region}")

        if region_lower in cls.FLUVIAL_REGIONS:
            fluvial_score += 3
            reasons.append(f"Known inland/riverine region: {region}")

        # 3. DEM analysis (if available)
        dem_hint = ""
        if dem_path and Path(dem_path).exists():
            try:
                with rasterio.open(dem_path) as src:
                    dem = src.read(1)
                    nodata = src.nodata or -9999
                    valid = dem[dem != nodata]

                    if len(valid) > 0:
                        mean_elev = float(np.mean(valid))
                        min_elev = float(np.min(valid))

                        # Very low elevation strongly suggests coastal
                        if mean_elev < 10:
                            coastal_score += 4
                            reasons.append(f"Very low mean elevation ({mean_elev:.1f}m)")
                            dem_hint = "coastal_low"
                        elif mean_elev < 50:
                            coastal_score += 2
                            reasons.append(f"Low mean elevation ({mean_elev:.1f}m)")
                            dem_hint = "coastal"
                        elif mean_elev > 100:
                            fluvial_score += 1
                            reasons.append(f"Moderate elevation ({mean_elev:.1f}m)")
                            dem_hint = "inland"

                        # Flat terrain (low std) near sea level = coastal plain
                        std_elev = float(np.std(valid))
                        if std_elev < 5 and mean_elev < 20:
                            coastal_score += 2
                            reasons.append(f"Flat coastal plain (std={std_elev:.1f}m)")
            except Exception as e:
                reasons.append(f"DEM analysis skipped: {e}")

        # 4. Determine mode
        total_score = coastal_score + fluvial_score
        if total_score == 0:
            # Default: check if region is in coastal states
            coastal_states = ["tamil nadu", "kerala", "karnataka", "goa", 
                            "maharashtra", "gujarat", "west bengal", "odisha"]
            if any(state in region_lower for state in coastal_states):
                coastal_score += 1
                reasons.append("Region in coastal state")
            else:
                fluvial_score += 1
                reasons.append("Defaulting to fluvial (inland)")
            total_score = coastal_score + fluvial_score

        coastal_pct = coastal_score / total_score if total_score > 0 else 0
        fluvial_pct = fluvial_score / total_score if total_score > 0 else 0

        # Classification logic
        if coastal_pct > 0.6 and fluvial_pct > 0.3:
            mode = "compound"
            confidence = min(coastal_pct, fluvial_pct) * 1.5
            reasoning = f"Compound flooding likely. {len(reasons)} indicators: " + "; ".join(reasons[:3])
        elif coastal_pct > 0.6:
            mode = "coastal"
            confidence = coastal_pct
            reasoning = f"Coastal flooding dominant. {len(reasons)} indicators: " + "; ".join(reasons[:3])
        elif fluvial_pct > 0.6:
            mode = "fluvial"
            confidence = fluvial_pct
            reasoning = f"Fluvial flooding dominant. {len(reasons)} indicators: " + "; ".join(reasons[:3])
        else:
            mode = "compound"
            confidence = 0.5
            reasoning = f"Ambiguous signals. {len(reasons)} indicators: " + "; ".join(reasons[:3])

        # 5. Set thresholds and steps based on mode
        if mode == "coastal":
            thresholds = {
                "low_hand": 0.5,      # Very tight — coastal areas flood easily
                "high_hand": 1.5,
                "distance_to_coast_m": 5000,  # 5km inland buffer
                "elevation_threshold_m": 2.0,  # MSL + 2m
            }
            required_steps = [
                "fetch_dem", "reproject", "fetch_coastline", "distance_to_coast",
                "fill_depressions", "flow_direction", "flow_accumulation",
                "extract_streams", "hand_analysis", "coastal_classify", "export_result"
            ]
        elif mode == "fluvial":
            thresholds = {
                "low_hand": 2.0,
                "high_hand": 5.0,
                "flow_acc_threshold": 500,
            }
            required_steps = [
                "fetch_dem", "reproject", "fill_depressions", "flow_direction",
                "flow_accumulation", "extract_streams", "hand_analysis",
                "threshold_classify", "export_result"
            ]
        else:  # compound
            thresholds = {
                "low_hand": 1.0,
                "high_hand": 3.0,
                "distance_to_coast_m": 10000,
                "flow_acc_threshold": 300,
            }
            required_steps = [
                "fetch_dem", "reproject", "fetch_coastline", "distance_to_coast",
                "fill_depressions", "flow_direction", "flow_accumulation",
                "extract_streams", "hand_analysis", "compound_classify", "export_result"
            ]

        return HazardProfile(
            mode=mode,
            confidence=round(confidence, 2),
            reasoning=reasoning,
            recommended_thresholds=thresholds,
            required_steps=required_steps,
            dem_source_hint=dem_hint
        )

    @classmethod
    def get_workflow_prompt_addition(cls, profile: HazardProfile) -> str:
        """
        Generate text to inject into LLM system prompt based on hazard mode.
        """
        if profile.mode == "coastal":
            return f"""
HAZARD MODE: COASTAL FLOODING (confidence: {profile.confidence})
This region is classified as coastal. The workflow MUST:
1. Prioritize elevation above mean sea level over HAND
2. Consider storm surge and tidal inundation
3. Use tight thresholds: High risk < {profile.recommended_thresholds['low_hand']}m, Medium < {profile.recommended_thresholds['high_hand']}m
4. Include coastal proximity analysis if data available
"""
        elif profile.mode == "compound":
            return f"""
HAZARD MODE: COMPOUND FLOODING (confidence: {profile.confidence})
This region has both coastal and fluvial flood risk. The workflow MUST:
1. Include both HAND analysis and coastal proximity
2. Use moderate thresholds: High risk < {profile.recommended_thresholds['low_hand']}m, Medium < {profile.recommended_thresholds['high_hand']}m
3. Consider both river overflow and storm surge scenarios
"""
        else:
            return f"""
HAZARD MODE: FLUVIAL FLOODING (confidence: {profile.confidence})
Standard HAND methodology applies. Use thresholds: High risk < {profile.recommended_thresholds['low_hand']}m, Medium < {profile.recommended_thresholds['high_hand']}m
"""


def detect_terrain_and_hazard(query: str, region: str, dem_path: str = None) -> Dict:
    """
    Convenience function that combines terrain detection + hazard classification.
    Returns dict with both terrain_type and hazard_mode.
    """
    profile = HazardClassifier.classify(query, region, dem_path)

    return {
        "hazard_mode": profile.mode,
        "hazard_confidence": profile.confidence,
        "hazard_reasoning": profile.reasoning,
        "terrain_type": "plains",  # Could integrate with whitebox_engine terrain detection
        "recommended_thresholds": profile.recommended_thresholds,
        "required_steps": profile.required_steps,
        "llm_prompt_addition": HazardClassifier.get_workflow_prompt_addition(profile)
    }