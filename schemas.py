# schemas.py
from pydantic import BaseModel, Field, model_validator, ConfigDict
import math
from typing import List, Dict, Any, Optional
from enum import Enum


class GISOperation(str, Enum):
    FETCH_DEM          = "fetch_dem"
    REPROJECT          = "reproject"
    CLIP_TO_BOUNDARY   = "clip_to_boundary"
    FILL_DEPRESSIONS   = "fill_depressions"
    FLOW_DIRECTION     = "flow_direction"
    FLOW_ACCUMULATION  = "flow_accumulation"
    EXTRACT_STREAMS    = "extract_streams"
    HAND_ANALYSIS      = "hand_analysis"
    THRESHOLD_CLASSIFY = "threshold_classify"
    VECTOR_OVERLAY     = "vector_overlay"
    EXPORT_RESULT      = "export_result"
    GENERATE_HILLSHADE = "generate_hillshade"
    # Hazard-specific operations
    FETCH_COASTLINE    = "fetch_coastline"
    DISTANCE_TO_COAST  = "distance_to_coast"
    COASTAL_CLASSIFY   = "coastal_classify"
    COMPOUND_CLASSIFY  = "compound_classify"


class WorkflowStep(BaseModel):
    model_config = ConfigDict(extra="forbid")
    step_id:     int = Field(ge=1)
    operation:   GISOperation
    description: str
    inputs:      Dict[str, Any] = Field(default_factory=dict)
    outputs:     Dict[str, str] = Field(default_factory=dict)
    depends_on:  List[int] = Field(default_factory=list)
    crs:         str = "EPSG:4326"

    @model_validator(mode="after")
    def check_crs(self):
        allowed = {"EPSG:4326", "EPSG:3857"} | {f"EPSG:{base + zone}" for base in (32600, 32700) for zone in range(1, 61)}
        if self.crs not in allowed:
            raise ValueError(f"Invalid CRS: {self.crs}")
        parameters = {
            GISOperation.FETCH_DEM: set(), GISOperation.REPROJECT: {"target_crs"},
            GISOperation.CLIP_TO_BOUNDARY: {"boundary_path"}, GISOperation.FILL_DEPRESSIONS: set(),
            GISOperation.FLOW_DIRECTION: set(), GISOperation.FLOW_ACCUMULATION: set(),
            GISOperation.EXTRACT_STREAMS: {"threshold"}, GISOperation.HAND_ANALYSIS: set(),
            GISOperation.THRESHOLD_CLASSIFY: {"low_hand", "high_hand"},
            GISOperation.VECTOR_OVERLAY: {"boundary_path", "place_name"},
            GISOperation.EXPORT_RESULT: set(), GISOperation.GENERATE_HILLSHADE: set(),
        }
        if self.operation in parameters:
            unknown = set(self.inputs) - parameters[self.operation]
            if unknown:
                raise ValueError(f"Unknown parameters for {self.operation.value}: {sorted(unknown)}")
        for name in ("low_hand", "high_hand", "threshold"):
            if name in self.inputs:
                value = self.inputs[name]
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                    raise ValueError(f"{name} must be a finite number")
                if value < 0 or name == "threshold" and value == 0:
                    raise ValueError(f"Invalid {name}: {value}")
        if {"low_hand", "high_hand"} <= self.inputs.keys() and self.inputs["low_hand"] >= self.inputs["high_hand"]:
            raise ValueError("low_hand must be smaller than high_hand")
        for name in ("target_crs", "boundary_path", "place_name"):
            if name in self.inputs and (not isinstance(self.inputs[name], str) or not self.inputs[name].strip()):
                raise ValueError(f"{name} must be a nonempty string")
        return self


class GISWorkflow(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query:           str
    region:          str
    reasoning_summary: str = ""
    expected_output: str = "flood_risk_map"
    steps:           List[WorkflowStep]

    @model_validator(mode="after")
    def check_steps(self):
        if not self.steps:
            raise ValueError("Workflow must have at least one step")
        
        # Check sequential step IDs
        ids = [s.step_id for s in self.steps]
        if ids != list(range(1, len(ids) + 1)):
            raise ValueError("step_id must be sequential starting from 1")
        
        # Check valid depends_on
        for step in self.steps:
            for dep in step.depends_on:
                if dep < 1 or dep >= step.step_id:
                    raise ValueError(f"Invalid depends_on: {dep} for step {step.step_id}")
        
        # ── NEW: Enforce HAND analysis in flood workflows ──
        ops = [s.operation for s in self.steps]

        unsupported = {GISOperation.FETCH_COASTLINE, GISOperation.DISTANCE_TO_COAST,
                       GISOperation.COASTAL_CLASSIFY, GISOperation.COMPOUND_CLASSIFY}
        if any(op in unsupported for op in ops):
            raise ValueError("The local engine supports HAND screening, not coastal inundation operations")

        prerequisites = {
            GISOperation.REPROJECT: {GISOperation.FETCH_DEM},
            GISOperation.FILL_DEPRESSIONS: {GISOperation.REPROJECT},
            GISOperation.FLOW_DIRECTION: {GISOperation.FILL_DEPRESSIONS},
            GISOperation.FLOW_ACCUMULATION: {GISOperation.FLOW_DIRECTION},
            GISOperation.EXTRACT_STREAMS: {GISOperation.FLOW_ACCUMULATION},
            GISOperation.HAND_ANALYSIS: {GISOperation.FILL_DEPRESSIONS, GISOperation.FLOW_DIRECTION,
                                        GISOperation.EXTRACT_STREAMS},
            GISOperation.THRESHOLD_CLASSIFY: {GISOperation.HAND_ANALYSIS},
        }
        seen = set()
        ancestors = {}
        for step in self.steps:
            if step.operation in seen:
                raise ValueError(f"Duplicate operation: {step.operation.value}")
            reachable = set(step.depends_on)
            for dep in step.depends_on:
                reachable.update(ancestors[dep])
            ancestors[step.step_id] = reachable
            dependency_ops = {self.steps[i - 1].operation for i in reachable}
            missing = prerequisites.get(step.operation, set()) - dependency_ops
            if missing:
                raise ValueError(f"{step.operation.value} needs prior dependencies: {sorted(op.value for op in missing)}")
            if step.operation == GISOperation.EXPORT_RESULT and not (
                {GISOperation.THRESHOLD_CLASSIFY, GISOperation.VECTOR_OVERLAY} & dependency_ops
            ):
                raise ValueError("export_result must depend on a classification result")
            if step.operation == GISOperation.REPROJECT:
                target = step.inputs.get("target_crs", step.crs)
                if target not in {f"EPSG:{base + zone}" for base in (32600, 32700) for zone in range(1, 61)}:
                    raise ValueError("Terrain processing requires a metric UTM CRS")
            seen.add(step.operation)

        # Hazard-specific validation
        hazard_ops = {GISOperation.FETCH_COASTLINE, GISOperation.DISTANCE_TO_COAST,
                     GISOperation.COASTAL_CLASSIFY, GISOperation.COMPOUND_CLASSIFY}
        has_hazard_ops = any(op in hazard_ops for op in ops)

        if has_hazard_ops:
            # Coastal workflows need distance_to_coast before classify
            if GISOperation.DISTANCE_TO_COAST in ops and GISOperation.COASTAL_CLASSIFY in ops:
                coast_idx = ops.index(GISOperation.DISTANCE_TO_COAST)
                classify_idx = ops.index(GISOperation.COASTAL_CLASSIFY)
                if coast_idx > classify_idx:
                    raise ValueError("'distance_to_coast' must come BEFORE 'coastal_classify'")
        
        # If workflow contains flood-related steps, it MUST have hand_analysis
        flood_steps = {GISOperation.FLOW_DIRECTION, GISOperation.FLOW_ACCUMULATION, 
                      GISOperation.EXTRACT_STREAMS}
        has_flood_steps = any(op in flood_steps for op in ops)
        has_hand = GISOperation.HAND_ANALYSIS in ops
        
        if has_flood_steps and not has_hand:
            raise ValueError(
                "Flood risk workflows MUST include 'hand_analysis' step. "
                "Add it after 'extract_streams' and before 'threshold_classify'."
            )
        
        # hand_analysis must come before threshold_classify
        if has_hand and GISOperation.THRESHOLD_CLASSIFY in ops:
            hand_idx = ops.index(GISOperation.HAND_ANALYSIS)
            classify_idx = ops.index(GISOperation.THRESHOLD_CLASSIFY)
            if hand_idx > classify_idx:
                raise ValueError("'hand_analysis' must come BEFORE 'threshold_classify'")
        
        # threshold_classify must depend on hand_analysis
        if has_hand and GISOperation.THRESHOLD_CLASSIFY in ops:
            hand_step = self.steps[hand_idx]
            classify_step = self.steps[classify_idx]
            if hand_step.step_id not in classify_step.depends_on:
                raise ValueError("'threshold_classify' must depend_on 'hand_analysis' step")
        
        return self
