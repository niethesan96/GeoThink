"""GeoThink HTTP API. Start with: python -m uvicorn main:app --reload"""
import asyncio
from contextlib import asynccontextmanager
import os
import re
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, ValidationError, field_validator
from starlette.concurrency import run_in_threadpool
from agents import GeoThinkOrchestrator
from executor import WorkflowExecutionError
from project_paths import DATA_DIR, OUTPUT_DIR, region_slug
from schemas import GISWorkflow
from storage import get_repository
from jobs import submit_job, start_worker


@asynccontextmanager
async def lifespan(app):
    worker = None
    if os.getenv("GEOTHINK_EMBEDDED_WORKER", "1") != "0":
        worker = await run_in_threadpool(start_worker)
    yield
    if worker:
        worker.stop()


app = FastAPI(title="GeoThink API", version="1.0.0", lifespan=lifespan)
orchestrator = GeoThinkOrchestrator()


class AnalysisRequest(BaseModel):
    query: str = Field(min_length=1, max_length=4000)
    region: str = Field(default="Trichy", min_length=1, max_length=100)

    @field_validator("query", "region")
    @classmethod
    def nonblank(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Must not be blank")
        return value


@app.get("/health")
def health():
    return {"status": "ok", "message": "GeoThink backend is running"}


@app.get("/regions")
def regions():
    return {"regions": [p.stem.removeprefix("dem_") for p in sorted(DATA_DIR.glob("dem_*.tif"))]}


@app.get("/analyses")
def analyses(bbox: str = "", limit: int = 50):
    bounds = None
    if bbox:
        try:
            bounds = [float(v) for v in bbox.split(",")]
            if len(bounds) != 4 or not (-180 <= bounds[0] < bounds[2] <= 180 and -90 <= bounds[1] < bounds[3] <= 90):
                raise ValueError()
        except ValueError as exc:
            raise HTTPException(422, "bbox must be west,south,east,north in WGS84") from exc
    return {"analyses": get_repository().analyses(bounds, limit)}


@app.post("/jobs", status_code=202)
def create_job(payload: AnalysisRequest):
    try:
        slug = region_slug(payload.region)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    if not (DATA_DIR / f"dem_{slug}.tif").is_file():
        raise HTTPException(404, "No DEM for that region")
    return submit_job(payload.query, payload.region)


@app.get("/jobs")
def jobs():
    return {"jobs": get_repository().jobs()}


@app.get("/jobs/{job_id}")
def job(job_id: str):
    record = get_repository().job(job_id)
    if record is None:
        raise HTTPException(404, "Job not found")
    return record


@app.post("/jobs/{job_id}/cancel")
def cancel_job(job_id: str):
    record = get_repository().cancel_job(job_id)
    if record is None:
        raise HTTPException(404, "Job not found")
    return record


@app.post("/jobs/{job_id}/retry", status_code=202)
def retry_job(job_id: str):
    record = get_repository().job(job_id)
    if record is None:
        raise HTTPException(404, "Job not found")
    if record["status"] not in {"failed", "cancelled", "interrupted"}:
        raise HTTPException(409, "Only failed, interrupted or cancelled jobs can be retried")
    return submit_job(record["query"], record["region"])


@app.post("/execute")
async def execute(payload: AnalysisRequest):
    try:
        slug = region_slug(payload.region)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    if not (DATA_DIR / f"dem_{slug}.tif").exists():
        raise HTTPException(404, f"No DEM for {payload.region}. Add data/dem_{slug}.tif.")
    try:
        result = await run_in_threadpool(lambda: asyncio.run(
            orchestrator.run(payload.query, payload.region)))
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    except (RuntimeError, WorkflowExecutionError) as exc:
        raise HTTPException(422, str(exc)) from exc
    run_id = Path(result["outputs"]["output_dir"]).name
    result["run_id"] = run_id
    result["downloads"] = {
        key: f"/artifacts/{run_id}/{Path(value).name}"
        for key, value in result["outputs"].items()
        if isinstance(value, str) and Path(value).is_file()
        and Path(value).parent == OUTPUT_DIR / run_id
    }
    return result


@app.post("/validate")
def validate_only(payload: dict):
    try:
        workflow = GISWorkflow.model_validate(payload)
        return {"valid": True, "steps": len(workflow.steps)}
    except ValidationError as exc:
        return {"valid": False, "error": str(exc)}


@app.get("/artifacts/{run_id}/{filename}")
def artifact(run_id: str, filename: str):
    if not re.fullmatch(r"[a-z0-9_]+_[a-f0-9]{12}", run_id):
        raise HTTPException(404, "Unknown analysis")
    root = (OUTPUT_DIR / run_id).resolve()
    path = (root / filename).resolve()
    if path.parent != root or path.suffix not in {".tif", ".png", ".html", ".json", ".svg", ".geojson"} or not path.is_file():
        raise HTTPException(404, "Artifact not found")
    return FileResponse(path, filename=path.name)
