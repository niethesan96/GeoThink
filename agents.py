from pathlib import Path
# agents.py
from console_logging import configure_console_logging

configure_console_logging()

import json
import httpx
import os
import time
from dotenv import load_dotenv
from dataclasses import dataclass, field
from typing import Optional, Callable
from rag import enrich_with_docs, retrieve_with_sources
from doc_index import format_context
from evaluation import PipelineEvaluator
from hazard_classifier import HazardClassifier, detect_terrain_and_hazard
from runtime_repair import execute_with_recovery

load_dotenv(Path(__file__).with_name(".env"))

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_URL     = "https://api.groq.com/openai/v1/chat/completions"


@dataclass
class PipelineState:
    query:            str = ""
    region:           str = ""
    doc_context:      str = ""
    relevant_tools:   list = field(default_factory=list)
    raw_workflow:     Optional[dict] = None
    reasoning:        str = ""
    validated:        bool = False
    validation_error: Optional[str] = None
    execution_result: Optional[dict] = None
    cot_log:          list = field(default_factory=list)
    repair_attempts:  int = 0
    repair_history:   list = field(default_factory=list)
    planner_mode:     str = "llm"
    warnings:         list = field(default_factory=list)
    retrieval_sources: list = field(default_factory=list)
    hazard_mode:      str = ""
    hazard_confidence: float = 0.0


class BaseAgent:
    def __init__(self, name: str, system_prompt: str):
        self.name          = name
        self.system_prompt = system_prompt

    async def call_llm(self, user_message: str, system_prompt=None) -> str:
        if not GROQ_API_KEY:
            raise RuntimeError("GROQ_API_KEY is not configured")
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                GROQ_URL,
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type":  "application/json",
                },
                json={
                    "model": "llama-3.3-70b-versatile",
                    "messages": [
                        {"role": "system", "content": system_prompt or self.system_prompt},
                        {"role": "user",   "content": user_message},
                    ],
                    "temperature": 0.1,
                }
            )
            response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]

    async def run(self, state: PipelineState) -> PipelineState:
        raise NotImplementedError


class LibrarianAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Librarian",
            system_prompt="""
You are a GIS documentation specialist.
Given a flood risk query, identify which tools are needed.
CRITICAL: For flood risk analysis, the Height Above Nearest Drainage (HAND)
methodology is REQUIRED. The workflow must include:
- fill_depressions (breach sinks)
- flow_direction (D8 pointer)
- flow_accumulation (D8 accumulation)
- extract_streams (stream network)
- hand_analysis (elevation_above_stream — the core HAND calculation)

Return ONLY this JSON:
{
  "relevant_tools": ["whitebox", "rasterio", "geopandas"],
  "key_parameters": {
    "flow_accumulation_threshold": 500,
    "hand_low_risk_m": 5.0,
    "hand_medium_risk_m": 2.0,
    "target_crs": "EPSG:32644"
  },
  "reasoning": "one sentence"
}
Raw JSON only, no markdown.
"""
        )

    async def run(self, state: PipelineState) -> PipelineState:
        print("\n[Librarian] Analyzing query...")

        response = await self.call_llm(
            f"Query: {state.query}\nRegion: {state.region}\n"
            f"Which GIS tools are needed?"
        )

        try:
            cleaned  = response.strip().strip("```json").strip("```").strip()
            tool_info = json.loads(cleaned)
            state.relevant_tools = tool_info.get("relevant_tools", ["whitebox"])
            key_params           = tool_info.get("key_parameters", {})
            print(f"[Librarian] Tools: {state.relevant_tools}")
        except Exception:
            state.relevant_tools = ["whitebox"]
            key_params           = {}
            print(f"[Librarian] Using default tools")

        from regions import target_crs_for_region
        key_params["target_crs"] = target_crs_for_region(state.region)
        # Fetch indexed documentation.
        state.retrieval_sources = await retrieve_with_sources(state.query)
        state.doc_context = format_context(state.retrieval_sources)

        if key_params:
            state.doc_context += (
                f"\n\n## Recommended parameters\n"
                f"{json.dumps(key_params, indent=2)}"
            )

        print(f"[Librarian] Documentation ready ({len(state.doc_context)} chars)")
        return state


class DirectorAgent(BaseAgent):
    def __init__(self, hazard_profile=None):
        # Build system prompt with hazard info if available
        hazard_section = ""
        if hazard_profile:
            hazard_section = f"Use HAND thresholds {hazard_profile.recommended_thresholds}. Only terrain-based HAND screening is supported; do not add coastal operations."

        prompt_text = """
You are a GIS workflow director for flood risk modeling in India.
""" + hazard_section + """
Convert natural language queries into structured JSON workflows.

JSON structure:
{
  "query": "<original query>",
  "region": "<region>",
  "reasoning_summary": "<1-2 sentence plan>",
  "expected_output": "flood_risk_map",
  "steps": [
    {
      "step_id": 1,
      "operation": "<operation>",
      "description": "<what this step does>",
      "inputs": {},
      "outputs": {},
      "depends_on": [],
      "crs": "EPSG:4326"
    }
  ]
}

ALLOWED OPERATIONS ONLY:
fetch_dem, reproject, clip_to_boundary, fill_depressions,
flow_direction, flow_accumulation, extract_streams,
hand_analysis, threshold_classify, vector_overlay, export_result,
generate_hillshade

ALLOWED CRS: EPSG:4326, EPSG:32644, EPSG:32643, EPSG:3857

MANDATORY WORKFLOW SEQUENCE — You MUST include ALL these steps:
1. fetch_dem
2. reproject (to EPSG:32644)
3. fill_depressions
4. flow_direction
5. flow_accumulation
6. extract_streams
7. hand_analysis — CRITICAL: Calculates Height Above Nearest Drainage
8. threshold_classify — MUST use hand_path from step 7, NOT dem elevation
9. export_result

RULES:
1. Always start with fetch_dem as step 1
2. Always reproject to EPSG:32644 as step 2
3. step_id must be sequential starting from 1
4. depends_on must reference valid prior step_ids
5. hand_analysis MUST come after fill_depressions and extract_streams
6. threshold_classify MUST depend on hand_analysis (use hand_path as input)
7. Raw JSON only
"""
        super().__init__(name="Director", system_prompt=prompt_text)

    async def run(self, state: PipelineState, hazard_profile=None) -> PipelineState:
        print("\n[Director] Planning workflow...")
        if hazard_profile:
            print(f"[Director] Hazard mode: {hazard_profile.mode} (confidence: {hazard_profile.confidence})")

        prompt = f"""
Documentation and parameters:
{state.doc_context}

---
Query: {state.query}
Region: {state.region}

Generate workflow JSON now.
"""
        if hazard_profile:
            prompt += f"\nUse low_hand={hazard_profile.recommended_thresholds['low_hand']} and high_hand={hazard_profile.recommended_thresholds['high_hand']}. Do not add coastline operations.\n"
        from regions import target_crs_for_region
        target_crs = target_crs_for_region(state.region)
        prompt += f"\nThe DEM location requires {target_crs}. Reproject to this CRS and use it for processing.\n"
        response = await self.call_llm(prompt, system_prompt=self.system_prompt.replace("EPSG:32644", target_crs))

        cleaned = response.strip()
        for fence in ["```json", "```"]:
            if cleaned.startswith(fence):
                cleaned = cleaned[len(fence):]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()

        try:
            state.raw_workflow = json.loads(cleaned)
            if not isinstance(state.raw_workflow, dict):
                raise RuntimeError("Director response must be a JSON object")
            for step in state.raw_workflow.get("steps", []):
                if step.get("operation") == "reproject" and step.get("inputs", {}).get("target_crs", step.get("crs")) != target_crs:
                    raise RuntimeError(f"Director selected the wrong UTM zone; expected {target_crs}")
            steps              = len(state.raw_workflow.get("steps", []))
            state.reasoning    = state.raw_workflow.get("reasoning_summary", "")
            print(f"[Director] Planned {steps} steps")
            print(f"[Director] Reasoning: {state.reasoning}")
        except json.JSONDecodeError as e:
            raise RuntimeError(f"Director produced invalid JSON: {e}")

        return state


class ValidatorAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Validator",
            system_prompt="""
You are a GIS workflow repair specialist.
Fix broken workflow JSON based on the error message.
Return corrected raw JSON only.
"""
        )

    async def run(self, state: PipelineState) -> PipelineState:
        from schemas import GISWorkflow
        from pydantic import ValidationError

        print("\n[Validator] Validating workflow...")

        MAX_RETRIES = 3

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                GISWorkflow.model_validate(state.raw_workflow)
                state.validated = True
                print(f"[Validator] Passed on attempt {attempt}")
                return state

            except ValidationError as e:
                error_msg = str(e)
                print(f"[Validator] Attempt {attempt} failed: {error_msg[:100]}")

                if attempt == MAX_RETRIES:
                    raise RuntimeError(
                        f"Validation failed after {MAX_RETRIES} attempts: {error_msg}"
                    )

                # ReAct repair
                state.repair_attempts += 1
                repair_prompt = f"""
Fix this workflow JSON:
ERROR: {error_msg}
BROKEN JSON:
{json.dumps(state.raw_workflow, indent=2)}
Return corrected JSON only.
"""
                response = await self.call_llm(repair_prompt)
                cleaned  = response.strip().strip("```json").strip("```").strip()

                try:
                    state.raw_workflow = json.loads(cleaned)
                    state.repair_history.append(f"Attempt {attempt}: {error_msg[:80]}")
                    print(f"[Validator] Repair applied, retrying...")
                except json.JSONDecodeError:
                    print(f"[Validator] Repair was not valid JSON, retrying...")

        return state


class GeoThinkOrchestrator:
    """
    Runs the full Director-Librarian-Validator-Executor pipeline.
    Thread-safe: uses dependency injection instead of monkey-patching.
    """
    def __init__(self):
        self.librarian = LibrarianAgent()
        self.director  = DirectorAgent()
        self.validator = ValidatorAgent()
        self.evaluator = PipelineEvaluator()

    async def run(
        self,
        query:        str,
        region:       str,
        log_callback  = None,
        enable_runtime_repair: bool = True,
        max_runtime_repairs: int = 2
    ) -> dict:

        def log(msg: str):
            print(msg)
            if log_callback:
                log_callback(msg)

        # Start timing
        start_time = time.time()

        log(f"[Orchestrator] Query:  '{query}'")
        log(f"[Orchestrator] Region: '{region}'")
        log(f"[Orchestrator] Starting multi-agent pipeline...")

        # Hazard Classification
        log("\n[HazardClassifier] Analyzing flood hazard mode...")
        hazard_profile = HazardClassifier.classify(query, region)

        log(f"[HazardClassifier] Mode: {hazard_profile.mode.upper()}")
        log(f"[HazardClassifier] Confidence: {hazard_profile.confidence:.0%}")
        log(f"[HazardClassifier] Reasoning: {hazard_profile.reasoning[:100]}...")
        log(f"[HazardClassifier] Thresholds: {hazard_profile.recommended_thresholds}")

        state = PipelineState(query=query, region=region)
        state.hazard_mode = hazard_profile.mode
        state.hazard_confidence = hazard_profile.confidence

        # Both providers produce the same validated, executable plan contract.
        from planner import local_workflow
        local_mode = os.getenv("GEOTHINK_PLANNER", "auto").lower() == "local" or not GROQ_API_KEY
        if not local_mode:
            try:
                log("\n[Librarian] Retrieving GIS documentation...")
                state = await self.librarian.run(state)
                log("\n[Director] Planning GIS workflow with the LLM...")
                state = await self.director.run(state, hazard_profile=hazard_profile)
            except (httpx.HTTPError, RuntimeError, ValueError, KeyError) as exc:
                local_mode = True
                state.warnings.append(f"LLM planning unavailable ({type(exc).__name__}); used the local flood-screening template.")
        if local_mode:
            state.planner_mode = "local"
            state.relevant_tools = ["rasterio", "numpy", "scipy"]
            state.retrieval_sources = await retrieve_with_sources(query)
            state.doc_context = format_context(state.retrieval_sources)
            state.raw_workflow = local_workflow(query, region, hazard_profile.recommended_thresholds)
            state.reasoning = state.raw_workflow["reasoning_summary"]
            log("[Director] Using the reproducible local flood-screening template")
        steps = len(state.raw_workflow["steps"])
        log(f"[Director] Planned {steps} steps ({state.planner_mode})")
        state.warnings.append("Terrain-based susceptibility only: HAND thresholds are heuristic; no rainfall, discharge, tides or observed flood extents are modeled. Internal quality scores are not predictive accuracy.")
        if hazard_profile.mode != "fluvial":
            state.warnings.append("Coastal indicators were detected. This run uses HAND screening and does not simulate storm surge or coastal inundation.")
            state.warnings.append("No land/water mask is supplied. Sea-level open-water pixels in the DEM can appear highly susceptible; percentages describe classified raster cells, not land area.")

        # Agent 3: Validator
        log("\n[Validator] Checking workflow schema...")

        repair_attempts_before = state.repair_attempts
        try:
            state = await self.validator.run(state)
            validation_passed_first = (state.repair_attempts == repair_attempts_before)
            repair_success = True
            log(f"[Validator] ✓ Workflow validated successfully")
        except (RuntimeError, httpx.HTTPError) as exc:
            validation_passed_first = False
            if state.planner_mode != "llm":
                self.evaluator.record_validation(False, state.repair_attempts, False)
                raise
            state.planner_mode = "local"
            state.warnings.append("LLM workflow could not be validated or repaired; used the validated local template.")
            state.raw_workflow = local_workflow(query, region, hazard_profile.recommended_thresholds)
            from schemas import GISWorkflow
            GISWorkflow.model_validate(state.raw_workflow)
            state.reasoning = state.raw_workflow["reasoning_summary"]
            state.validated = True
            state.relevant_tools = ["rasterio", "numpy", "scipy"]
            steps = len(state.raw_workflow["steps"])
            repair_success = True
            log("[Validator] Using a validated local plan after LLM validation failed")

        if state.repair_attempts > 0:
            log(f"[Validator] Self-healed {state.repair_attempts} time(s)")

        self.evaluator.record_validation(
            passed_first_try=validation_passed_first,
            repair_attempts=state.repair_attempts,
            repair_success=repair_success
        )

        # Agent 4: Executor — with runtime repair and dependency injection
        log("\n[Executor] Starting GIS pipeline...")

        from schemas import GISWorkflow
        from executor import execute_workflow, _dispatch as original_dispatch

        workflow = GISWorkflow.model_validate(state.raw_workflow)

        # Inject hazard thresholds into the shared context so that
        # executor._threshold_classify can pick them up automatically.
        # This bridges the HazardClassifier → Executor gap that was
        # causing plain thresholds (low=2m, high=5m) to be used even
        # for coastal regions that need tighter values (0.5–1.5m).
        _hazard_context_injection = {
            "hazard_thresholds": hazard_profile.recommended_thresholds,
            "hazard_mode": hazard_profile.mode,
            "region": region,
        }

        # Create a logging wrapper using dependency injection
        def make_logging_dispatch(base_dispatch: Callable) -> Callable:
            def logging_dispatch(step, context):
                # Seed context with hazard thresholds on first step
                # so downstream steps (threshold_classify) can read them.
                if "hazard_thresholds" not in context:
                    context.update(_hazard_context_injection)
                log(f"[Executor] → Step {step.step_id}: {step.operation.value}")
                result = base_dispatch(step, context)
                log(f"[Executor] ✓ Step {step.step_id} complete")
                return result
            return logging_dispatch

        # Execute with runtime repair capability
        try:
            if enable_runtime_repair:
                log(f"[Executor] Runtime repair enabled (max {max_runtime_repairs} repairs)")
                result = await execute_with_recovery(
                    workflow,
                    execute_fn=execute_workflow,
                    dispatch_fn=make_logging_dispatch(original_dispatch),
                    doc_context=state.doc_context,
                    max_runtime_repairs=max_runtime_repairs,
                    log_callback=log
                )
                # Success already logged inside execute_with_recovery
            else:
                result = await execute_workflow(
                    workflow, 
                    dispatch_override=make_logging_dispatch(original_dispatch)
                )
            execution_success = True
        except Exception as e:
            execution_success = False
            self.evaluator.record_execution(False, (time.time() - start_time) * 1000)
            log(f"[Executor] ✗ Execution failed: {e}")
            raise

        # Record execution time and success
        duration_ms = (time.time() - start_time) * 1000
        self.evaluator.record_execution(
            success=execution_success,
            duration_ms=duration_ms
        )

        log(f"\n[Executor] ✓ All {steps} steps complete")
        log(f"[Orchestrator] ✓ Pipeline finished successfully")

        # ── INTERNAL METRICS ──
        try:
            from metrics_evaluator import FloodRiskEvaluator
            evaluator = FloodRiskEvaluator(output_dir=result["outputs"]["output_dir"])
            metrics_report = evaluator.evaluate(region=region)
            result["quality_score"] = metrics_report.overall_quality_score
            result["confidence_level"] = metrics_report.confidence_level
            result["hydrological_validity"] = metrics_report.hydrological_validity
            result["metrics_summary"] = evaluator.to_dict(metrics_report)
            result["outputs"]["stats"]["terrain_type"] = metrics_report.terrain_type
            log(f"[Metrics] Quality Score: {metrics_report.overall_quality_score}/100 ({metrics_report.confidence_level})")
        except Exception as e:
            log(f"[Metrics] Evaluation skipped: {e}")

        from map_renderer import _generate_map
        from interactive_map import create_interactive_map
        stats = result["outputs"].get("stats", {})
        thresholds = stats.get("hand_thresholds", {})
        result["outputs"]["map_image"] = _generate_map(
            region, terrain_type=stats.get("terrain_type", "plains"), thresholds=thresholds, output_dir=result["outputs"]["output_dir"],
            risk_raster=result["outputs"]["final_output"])
        result["outputs"]["interactive_map"] = create_interactive_map(
            region, risk_path=result["outputs"]["final_output"], thresholds=thresholds)
        result["planner_mode"] = state.planner_mode
        result["retrieval_sources"] = [{k: v for k, v in doc.items() if k != "text"} | {"excerpt": doc["text"][:500]} for doc in state.retrieval_sources]
        result["warnings"] = state.warnings
        result["workflow"] = workflow.model_dump(mode="json")
        result["agents_used"]     = ["Librarian", "Director", "Validator", "Executor", "HazardClassifier"]
        result["repair_attempts"] = state.repair_attempts
        result["runtime_repairs"] = result.get("runtime_repairs", 0)
        result["reasoning"]       = state.reasoning
        result["planned_tools"] = state.relevant_tools
        actual_tools = {"faiss", "rasterio", "numpy"}
        actual_tools.update({"whitebox"} if result["outputs"].get("engine") == "whitebox" else {"scipy"})
        if any(step.operation.value in {"vector_overlay", "clip_to_boundary"} for step in workflow.steps):
            actual_tools.update({"geopandas", "shapely"})
        result["tools_used"] = sorted(actual_tools)
        result["pipeline_time_sec"] = round(time.time() - start_time, 1)
        result["hazard_mode"]     = state.hazard_mode
        result["hazard_confidence"] = state.hazard_confidence
        result["hazard_thresholds"] = hazard_profile.recommended_thresholds

        metrics = self.evaluator.get_summary()
        result["evaluation_metrics"] = metrics

        log(f"\n[Metrics] Pipeline Performance:")
        for k, v in metrics.items():
            log(f"  {k}: {v}")

        from provenance import export_provenance
        result["outputs"].update(export_provenance(result))
        from storage import get_repository
        try:
            repository = get_repository()
            result["persistence"] = "postgis" if repository.postgres else "sqlite"
            repository.save_analysis(result)
        except Exception as exc:
            result["warnings"].append(f"Analysis files saved, but database persistence failed: {type(exc).__name__}: {exc}")

        from pathlib import Path
        Path(result["outputs"]["output_dir"], "analysis.json").write_text(
            json.dumps(result, indent=2), encoding="utf-8")
        return result
