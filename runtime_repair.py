from pathlib import Path
# runtime_repair.py
"""
Runtime Repair System for GeoThink
Catches actual GIS execution failures (not just schema errors),
feeds tracebacks back to LLM for repair, and re-executes from failed step.
"""

import json
import httpx
import os
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


@dataclass
class ExecutionSnapshot:
    """Captures state at point of failure for resumption."""
    failed_step_id: int
    failed_operation: str
    error_message: str
    traceback: str
    context_before_failure: Dict  # All outputs from steps 1..(N-1)
    completed_steps: List[int]
    original_workflow: Dict


REPAIR_SYSTEM_PROMPT = """
You are a GIS workflow repair specialist. A pipeline execution failed mid-run.
You must produce a corrected workflow that:
1. Keeps all successfully completed steps (step_ids 1..N-1) EXACTLY as before
2. Fixes step N (the failed step) based on the error
3. Adjusts subsequent steps (N+1..end) if their inputs depend on the fixed step
4. Returns ONLY raw JSON — no markdown, no explanation

Common execution failures and fixes:
- FileNotFoundError: Previous step didn't produce expected output key → check output keys match input keys
- ValueError in flow_direction: DEM has sinks not filled → ensure fill_depressions ran before flow_direction
- MemoryError: Raster too large → add a "clip_to_boundary" step earlier, or coarsen resolution
- WhiteboxTools error: Check tool parameter names (e.g., "dem" vs "input", "output" vs "out")
- CRS mismatch: Reproject step missing or wrong CRS → enforce EPSG:32644 before processing
- No stream cells found: Flow accumulation threshold too high → lower threshold (try 100 instead of 500)
- HAND analysis fails: No streams extracted → check extract_streams threshold and flow_accumulation output

Rules:
- step_id must remain sequential 1,2,3...
- depends_on must reference valid prior step_ids
- Keep completed steps UNCHANGED
- Only modify failed step and onward
"""


async def repair_execution(
    snapshot: ExecutionSnapshot,
    doc_context: str = ""
) -> Dict:
    """
    Send failed execution to LLM for repair.
    Returns corrected workflow JSON.
    """
    if not GROQ_API_KEY:
        raise RuntimeError("Automatic runtime repair requires GROQ_API_KEY")

    # Build repair prompt with full context
    repair_prompt = f"""
## EXECUTION FAILURE REPORT

Failed at Step {snapshot.failed_step_id}: {snapshot.failed_operation}

Error: {snapshot.error_message}

Traceback:
{snapshot.traceback[:800]}

## SUCCESSFULLY COMPLETED STEPS
{json.dumps([s for s in snapshot.original_workflow.get("steps", []) 
             if s["step_id"] in snapshot.completed_steps], indent=2)}

## FAILED WORKFLOW
{json.dumps(snapshot.original_workflow, indent=2)}

## DOCUMENTATION
{doc_context[:1500]}

## INSTRUCTION
Fix the failed step and any dependent subsequent steps.
Keep completed steps 1-{snapshot.failed_step_id - 1} EXACTLY identical.
Return corrected full workflow JSON only.
"""

    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(
            GROQ_URL,
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {"role": "system", "content": REPAIR_SYSTEM_PROMPT},
                    {"role": "user", "content": repair_prompt},
                ],
                "temperature": 0.1,
            }
        )
        response.raise_for_status()

    raw_text = response.json()["choices"][0]["message"]["content"]

    # Clean markdown fences
    cleaned = raw_text.strip()
    for fence in ["```json", "```"]:
        if cleaned.startswith(fence):
            cleaned = cleaned[len(fence):]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    cleaned = cleaned.strip()

    return json.loads(cleaned)


async def execute_with_recovery(
    workflow,
    execute_fn: Callable,
    dispatch_fn: Callable,
    doc_context: str = "",
    max_runtime_repairs: int = 2,
    log_callback = None
):
    """
    Execute workflow with runtime failure recovery.

    Args:
        workflow: Validated GISWorkflow object
        execute_fn: Base execute function (executor.execute_workflow or whitebox_engine.execute_workflow)
        dispatch_fn: Base dispatch function
        doc_context: RAG documentation for repairs
        max_runtime_repairs: Max repair attempts per failure
        log_callback: Optional logging function

    Returns:
        dict with execution result or raises RuntimeError if unrecoverable
    """
    from schemas import GISWorkflow
    from pydantic import ValidationError

    def log(msg: str):
        print(msg)
        if log_callback:
            log_callback(msg)

    current_workflow = workflow
    repair_count = 0
    resume_context = None
    completed_steps = []

    while repair_count <= max_runtime_repairs:
        try:
            # Attempt execution
            log(f"[RuntimeRepair] Executing workflow (attempt {repair_count + 1})...")
            kwargs = {"dispatch_override": dispatch_fn}
            if resume_context is not None:
                kwargs.update(initial_context=resume_context, completed_steps=completed_steps)
            result = await execute_fn(current_workflow, **kwargs)
            log(f"[RuntimeRepair] ✓ Execution successful")
            # NOTE: success is logged once by the caller (GeoThinkOrchestrator).
            # Logging here too caused a duplicate "[RuntimeRepair] ✓ Execution
            # successful" line when log_callback was wired through.
            result["runtime_repairs"] = repair_count
            return result

        except RuntimeError as e:
            error_msg = str(e)

            # Check if this is a step-specific failure we can parse
            if "Step" in error_msg and "failed:" in error_msg:
                # Parse step info from error: "Step N (operation) failed: ..."
                parts = error_msg.split("Step ")[1].split(" ")
                failed_step_id = int(parts[0])
                failed_op = parts[1].strip("()")

                log(f"[RuntimeRepair] ✗ Step {failed_step_id} ({failed_op}) failed")

                if repair_count >= max_runtime_repairs:
                    log(f"[RuntimeRepair] ✗ Max repairs ({max_runtime_repairs}) exceeded")
                    raise

                # Build snapshot from current execution state
                # We need to extract context from the partial execution
                snapshot = ExecutionSnapshot(
                    failed_step_id=failed_step_id,
                    failed_operation=failed_op,
                    error_message=error_msg,
                    traceback=error_msg,  # In real use, capture full traceback
                    context_before_failure=getattr(e, "context", {}),
                    completed_steps=getattr(e, "completed_steps", list(range(1, failed_step_id))),
                    original_workflow=current_workflow.model_dump()
                )

                log(f"[RuntimeRepair] Requesting LLM repair...")

                try:
                    repaired_json = await repair_execution(snapshot, doc_context)

                    # Validate repaired workflow
                    repaired_workflow = GISWorkflow.model_validate(repaired_json)
                    for step_id in snapshot.completed_steps:
                        if repaired_workflow.steps[step_id - 1] != current_workflow.steps[step_id - 1]:
                            raise ValueError("Repair modified a successfully completed step")
                    current_workflow = repaired_workflow
                    resume_context = snapshot.context_before_failure or None
                    completed_steps = snapshot.completed_steps
                    repair_count += 1

                    log(f"[RuntimeRepair] ✓ Repaired workflow validated, retrying...")
                    log(f"[RuntimeRepair] Repair {repair_count}/{max_runtime_repairs} applied")

                except (json.JSONDecodeError, ValidationError) as repair_error:
                    log(f"[RuntimeRepair] ✗ Repair invalid: {repair_error}")
                    raise RuntimeError(f"Execution failed and repair invalid: {repair_error}")
                except Exception as repair_error:
                    log(f"[RuntimeRepair] ✗ Repair failed: {repair_error}")
                    raise RuntimeError(f"{error_msg}; automatic repair failed: {repair_error}") from repair_error
            else:
                # Non-step-specific error (e.g., import error, system error)
                log(f"[RuntimeRepair] ✗ Non-recoverable error: {error_msg}")
                raise

    raise RuntimeError("Runtime repair loop exhausted")
