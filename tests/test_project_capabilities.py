import asyncio
from concurrent.futures import ThreadPoolExecutor
import gzip
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import box, mapping
from pydantic import ValidationError

from doc_index import FAISSDocStore
from exposure import screen_buildings, import_buildings, quadkey_bounds
from jobs import JobWorker
from planner import local_workflow
from schemas import GISWorkflow
from storage import RunRepository


class CapabilitiesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.risk = self.root / "risk.tif"
        with rasterio.open(self.risk, "w", driver="GTiff", width=2, height=2, count=1,
            crs="EPSG:32644", transform=from_origin(500000, 1200000, 30, 30), dtype="uint8", nodata=0) as dst:
            dst.write(np.array([[3, 2], [1, 0]], "uint8"), 1)

    def test_faiss_retrieves_beyond_document_introduction_and_reloads(self):
        docs = self.root / "docs"
        docs.mkdir()
        (docs / "whitebox.md").write_text("Introduction to tools. " * 400 + "\nHAND elevation_above_stream computes downstream drainage height. " * 20)
        (docs / "rasterio.md").write_text("Raster bands are arrays of pixels. " * 40)
        store = FAISSDocStore(self.root / "index" / "docs.index", docs)
        hits = store.retrieve("HAND elevation_above_stream drainage")
        self.assertEqual(hits[0]["source"], "whitebox")
        self.assertIn("elevation_above_stream", hits[0]["text"])
        reloaded = FAISSDocStore(store.index_path, docs)
        self.assertEqual(reloaded.retrieve("HAND elevation_above_stream")[0]["source"], "whitebox")
        self.assertFalse(store.metadata_path.with_suffix(".pkl").exists())

    def test_strict_contract_rejects_unknown_and_nonfinite_parameters(self):
        for inputs in ({"invented_argument": 5}, {"threshold": float("inf")}, {"threshold": "500"}, {"threshold": True}):
            plan = local_workflow("flood risk", "Trichy")
            plan["steps"][5]["inputs"] = inputs
            with self.assertRaises(ValidationError):
                GISWorkflow.model_validate(plan)

    def test_repository_persists_and_queries_spatial_extent(self):
        db_path = self.root / "state.sqlite3"
        first = RunRepository(db_path)
        run = {"region": "Trichy", "workflow": {"query": "flood risk"},
               "outputs": {"final_output": str(self.risk), "output_dir": str(self.root / "trichy_123456789abc")}}
        first.save_analysis(run)
        second = RunRepository(db_path)
        self.assertEqual(len(second.analyses()), 1)
        self.assertEqual(second.analyses((0, 0, 1, 1)), [])
        self.assertEqual(len(second.analyses((80, 10, 82, 12))), 1)

    def test_job_claim_is_atomic_and_worker_success_persists(self):
        repo = RunRepository(self.root / "jobs.sqlite3")
        job_id = repo.create_job("flood risk", "Trichy")
        with ThreadPoolExecutor(max_workers=2) as pool:
            claimed = list(pool.map(lambda _: repo.claim_job(), range(2)))
        self.assertEqual(sum(job is not None for job in claimed), 1)
        repo.finish_job(job_id, "interrupted")
        queued = repo.create_job("flood risk", "Trichy")
        async def run(query, region, log_callback=None):
            log_callback("step")
            return {"status": "success", "region": region}
        self.assertTrue(JobWorker(repo, run).run_one())
        self.assertEqual(repo.job(queued)["status"], "succeeded")
        self.assertEqual(RunRepository(repo.path).job(queued)["result"]["status"], "success")

    def test_job_cancellation_and_failure_are_terminal(self):
        repo = RunRepository(self.root / "jobs.sqlite3")
        cancelled = repo.create_job("flood", "Trichy")
        repo.cancel_job(cancelled)
        self.assertIsNone(repo.claim_job())
        queued = repo.create_job("flood", "Trichy")
        async def fail(*args, **kwargs):
            raise ValueError("bad CRS")
        JobWorker(repo, fail).run_one()
        self.assertEqual(repo.job(queued)["status"], "failed")
        self.assertIn("bad CRS", repo.job(queued)["error"])

    def test_building_centroid_exposure_and_gzip_import(self):
        buildings = gpd.GeoDataFrame(geometry=[box(500001, 1199971, 500020, 1199990),
                                             box(500001, 1199941, 500020, 1199960)], crs="EPSG:32644")
        target = self.root / "buildings.geojson"
        buildings.to_crs("EPSG:4326").to_file(target, driver="GeoJSON")
        run = {"outputs": {"final_output": str(self.risk), "output_dir": str(self.root)}}
        result = screen_buildings(run, target, "test reference")
        self.assertEqual(result["counts"]["high"], 1)
        self.assertEqual(result["counts"]["low"], 1)
        gz = self.root / "buildings.geojsonl.gz"
        with gzip.open(gz, "wt", encoding="utf-8") as stream:
            for feature in json.loads(target.read_text())["features"]:
                stream.write(json.dumps(feature) + "\n")
        imported = import_buildings(gz, (80, 10, 82, 12))
        self.assertEqual(len(imported), 2)
        self.assertEqual(quadkey_bounds("3")[0], 0)


if __name__ == "__main__":
    unittest.main()
