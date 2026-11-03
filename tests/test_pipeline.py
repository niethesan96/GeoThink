import asyncio
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, AsyncMock

import numpy as np
import rasterio
from rasterio.transform import from_origin
from fastapi.testclient import TestClient
from pydantic import ValidationError

import executor
import hydrology
from planner import local_workflow
from schemas import GISWorkflow, WorkflowStep


class HydrologyTests(unittest.TestCase):
    def test_pit_is_raised_and_water_is_conserved_at_outlets(self):
        dem = np.array([[5, 5, 5, 5, 5], [5, 4, 4, 4, 5],
                        [5, 4, 0, 4, 3], [5, 4, 4, 4, 5], [5, 5, 5, 5, 5]], dtype=float)
        valid = np.ones(dem.shape, dtype=bool)
        filled, parents = hydrology.priority_flood(dem, valid)
        self.assertEqual(filled[2, 2], 4)
        self.assertTrue(np.all(filled >= dem))
        direction = hydrology.flow_direction(filled, valid, parents)
        acc = hydrology.accumulation(direction, valid)
        downstream, _ = hydrology.drainage_graph(direction, valid)
        self.assertEqual(acc.ravel()[downstream < 0].sum(), dem.size)

    def test_hand_uses_connected_stream_not_closest_stream(self):
        elevation = np.array([[10., 1., 0.], [8., 7., 2.], [6., 5., 4.]])
        direction = np.array([[4, 0, 0], [4, 0, 0], [1, 0, 0]])
        streams = np.zeros((3, 3), dtype=bool)
        streams[0, 1] = True  # Close spatially, but in a different catchment.
        streams[2, 1] = True
        result = hydrology.hand(elevation, direction, streams, np.ones((3, 3), dtype=bool))
        self.assertEqual(result[0, 0], 5)
        self.assertEqual(result[2, 1], 0)
        self.assertEqual(result[0, 2], -9999)  # Outlet unconnected to drainage.

    def test_nodata_cells_never_contribute_flow(self):
        valid = np.array([[True, False], [True, True]])
        direction = np.array([[4, 255], [1, 0]])
        result = hydrology.accumulation(direction, valid)
        self.assertEqual(result[1, 1], 3)
        self.assertEqual(result[0, 1], 0)

    def test_cycle_rejected(self):
        with self.assertRaisesRegex(ValueError, "cycle"):
            hydrology.accumulation(np.array([[1, 16]]), np.array([[True, True]]))

    def test_diagonal_uses_slope_instead_of_lowest_neighbor(self):
        elevation = np.array([[20., 20., 20.], [20., 10., 8.], [20., 20., 7.5]])
        direction = hydrology.flow_direction(elevation, np.ones((3, 3), dtype=bool), np.zeros((3, 3), dtype=np.uint8))
        self.assertEqual(direction[1, 1], 1)  # E drop 2 > SE drop 2.5 / sqrt(2).


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.data = self.root / "data"
        self.data.mkdir()
        self.outputs = self.root / "outputs"
        self.outputs.mkdir()
        y, x = np.indices((20, 20))
        dem = (100 - y * 2 + abs(x - 10)).astype("float32")
        dem[0, 0] = -9999
        with rasterio.open(self.data / "dem_trichy.tif", "w", driver="GTiff", width=20,
                           height=20, count=1, dtype="float32", crs="EPSG:32644",
                           transform=from_origin(500000, 1200000, 30, 30), nodata=-9999) as dst:
            dst.write(dem, 1)

    def execute(self):
        plan = GISWorkflow.model_validate(local_workflow("Find flood zones near rivers", "Tiruchirappalli"))
        with patch.object(executor, "DATA_DIR", self.data), patch.object(executor, "OUTPUT_DIR", self.outputs):
            return asyncio.run(executor.execute_workflow(plan))

    def test_real_raster_pipeline_and_isolation(self):
        first, second = self.execute(), self.execute()
        self.assertNotEqual(first["outputs"]["output_dir"], second["outputs"]["output_dir"])
        for result in (first, second):
            outputs = result["outputs"]
            self.assertIsInstance(outputs["stats"], dict)
            with rasterio.open(outputs["final_output"]) as src:
                risk = src.read(1)
                self.assertEqual(risk[0, 0], 0)
                self.assertTrue(set(np.unique(risk)).issubset({0, 1, 2, 3}))
                self.assertTrue(np.any(risk == 3))
            json.dumps(result, allow_nan=False)
            for key in ("streams_path", "hand_path", "final_output"):
                self.assertEqual(Path(outputs[key]).parent, Path(outputs["output_dir"]))

    def test_wrong_order_and_fake_operations_rejected(self):
        plan = local_workflow("flood risk", "Trichy")
        plan["steps"][6]["depends_on"] = [3]
        with self.assertRaises(ValidationError):
            GISWorkflow.model_validate(plan)
        plan = local_workflow("flood risk", "Trichy")
        plan["steps"][7]["operation"] = "coastal_classify"
        with self.assertRaises(ValidationError):
            GISWorkflow.model_validate(plan)

    def test_repair_resumes_and_does_not_repeat_completed_steps(self):
        import runtime_repair
        plan = GISWorkflow.model_validate(local_workflow("flood risk", "Trichy"))
        calls = []
        failed_once = False

        def dispatch(step, context):
            nonlocal failed_once
            calls.append(step.step_id)
            if step.step_id == 3 and not failed_once:
                failed_once = True
                raise ValueError("transient failure")
            return {f"step_{step.step_id}": True}

        with patch.object(executor, "OUTPUT_DIR", self.outputs), patch.object(
            runtime_repair, "repair_execution", new=AsyncMock(return_value=plan.model_dump(mode="json"))
        ):
            result = asyncio.run(runtime_repair.execute_with_recovery(
                plan, executor.execute_workflow, dispatch, max_runtime_repairs=1))
        self.assertEqual(calls.count(1), 1)
        self.assertEqual(calls.count(2), 1)
        self.assertEqual(calls.count(3), 2)
        self.assertEqual(result["runtime_repairs"], 1)


class APITests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        env = patch.dict(os.environ, {"GEOTHINK_DB_PATH": str(Path(temp.name) / "state.sqlite3")})
        env.start()
        self.addCleanup(env.stop)
    def test_request_validation_health_and_missing_dem(self):
        from main import app
        client = TestClient(app)
        self.assertEqual(client.get("/health").status_code, 200)
        for query in ("", "   ", 3):
            self.assertEqual(client.post("/execute", json={"query": query}).status_code, 422)
        response = client.post("/execute", json={"query": "flood risk", "region": "Unknown Area"})
        self.assertEqual(response.status_code, 404)
        self.assertEqual(client.get("/artifacts/invalid/file.tif").status_code, 404)

    def test_durable_job_endpoints_and_cancel(self):
        from main import app
        client = TestClient(app)
        with patch.dict(os.environ, {"GEOTHINK_EMBEDDED_WORKER": "0"}):
            created = client.post("/jobs", json={"query": "flood risk", "region": "Trichy"})
            self.assertEqual(created.status_code, 202)
            job_id = created.json()["job_id"]
            self.assertEqual(client.get(f"/jobs/{job_id}").json()["status"], "queued")
            self.assertEqual(client.post(f"/jobs/{job_id}/cancel").json()["status"], "cancelled")
            self.assertEqual(client.post(f"/jobs/{job_id}/retry").status_code, 202)
            self.assertEqual(client.get("/analyses?bbox=garbage").status_code, 422)

    def test_full_api_execution_and_downloads(self):
        import main
        fixture = PipelineTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        with patch.dict(os.environ, {"GEOTHINK_PLANNER": "local", "GEOTHINK_ENGINE": "numpy"}), \
             patch.object(main, "DATA_DIR", fixture.data), \
             patch.object(main, "OUTPUT_DIR", fixture.outputs), \
             patch.object(executor, "DATA_DIR", fixture.data), \
             patch.object(executor, "OUTPUT_DIR", fixture.outputs):
            client = TestClient(main.app)
            response = client.post("/execute", json={"query": "Find flood zones near rivers", "region": "Trichy"})
            self.assertEqual(response.status_code, 200, response.text)
            result = response.json()
            self.assertEqual(result["planner_mode"], "local")
            self.assertTrue(result["warnings"])
            self.assertIsInstance(result["outputs"]["stats"], dict)
            for key in ("final_output", "map_image", "interactive_map"):
                self.assertEqual(client.get(result["downloads"][key]).status_code, 200)

    def test_provider_failure_uses_explicit_local_fallback(self):
        import agents
        import httpx
        fixture = PipelineTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        orchestrator = agents.GeoThinkOrchestrator()
        with patch.dict(os.environ, {"GEOTHINK_PLANNER": "auto", "GEOTHINK_ENGINE": "numpy"}), \
             patch.object(agents, "GROQ_API_KEY", "test-placeholder"), \
             patch.object(orchestrator.librarian, "run", new=AsyncMock(side_effect=httpx.ConnectError("offline"))), \
             patch.object(executor, "DATA_DIR", fixture.data), \
             patch.object(executor, "OUTPUT_DIR", fixture.outputs):
            result = asyncio.run(orchestrator.run("flood risk", "Trichy", enable_runtime_repair=False))
        self.assertEqual(result["planner_mode"], "local")
        self.assertTrue(any("LLM planning unavailable" in warning for warning in result["warnings"]))


if __name__ == "__main__":
    unittest.main()
