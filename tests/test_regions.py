import unittest
from unittest.mock import patch, AsyncMock
from pathlib import Path
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
import numpy as np
import asyncio
import json
import tempfile

from regions import CITY_AOIS, utm_crs, surface_utm_crs, target_crs_for_region
from project_paths import region_slug
from planner import local_workflow
from schemas import GISWorkflow
from prepare_city_dem import tiles_for_bounds


class RegionTests(unittest.TestCase):
    def test_south_india_utm_zones_are_not_all_zone_44(self):
        expected = {"bengaluru": "EPSG:32643", "mysuru": "EPSG:32643", "kochi": "EPSG:32643",
            "coimbatore": "EPSG:32643", "hyderabad": "EPSG:32644", "vijayawada": "EPSG:32644"}
        for city, crs in expected.items():
            with self.subTest(city=city):
                self.assertEqual(target_crs_for_region(city), crs)
                workflow = GISWorkflow.model_validate(local_workflow("Find flood prone areas", city))
                self.assertEqual(workflow.steps[1].inputs["target_crs"], crs)
                self.assertTrue(all(step.crs == crs for step in workflow.steps[1:]))

    def test_city_aliases_share_the_same_dataset_identifier(self):
        self.assertEqual(region_slug("Bangalore"), "bengaluru")
        self.assertEqual(region_slug("Mysore"), "mysuru")
        self.assertEqual(region_slug("Cochin"), "kochi")

    def test_projection_is_derived_from_raster_not_a_city_name(self):
        with MemoryFile() as file:
            with file.open(driver="GTiff", width=10, height=10, count=1, dtype="float32", crs="EPSG:4326",
                           transform=from_origin(77.5, 13.0, 0.01, 0.01)) as src:
                src.write(np.ones((10, 10), dtype="float32"), 1)
                self.assertEqual(surface_utm_crs(src), "EPSG:32643")
        self.assertEqual(utm_crs(80.6, 16.5), "EPSG:32644")
        self.assertEqual(utm_crs(77.5, -13), "EPSG:32743")

    def test_named_aois_have_bounded_unique_real_tile_requests(self):
        for city, info in CITY_AOIS.items():
            tiles = tiles_for_bounds(info["bounds"])
            self.assertTrue(1 <= len(tiles) <= 64, city)
            self.assertEqual(len(tiles), len(set(tiles)))

    def test_llm_cannot_override_the_city_projection(self):
        from agents import DirectorAgent, PipelineState
        director = DirectorAgent()
        wrong_zone = local_workflow("flood risk", "Hyderabad")
        state = PipelineState(query="flood risk", region="Bengaluru")
        with patch.object(director, "call_llm", new=AsyncMock(return_value=json.dumps(wrong_zone))):
            with self.assertRaisesRegex(RuntimeError, "expected EPSG:32643"):
                asyncio.run(director.run(state))

    def test_native_plateau_drainage_survives_float32_output(self):
        from whitebox_engine import whitebox_binary, fill_with_whitebox, run_whitebox
        import rasterio
        if whitebox_binary() is None:
            self.skipTest("Native Whitebox executable not installed")
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            surface = np.full((20, 20), 900.0, dtype="float32")
            surface[-1, 10] = 899.0
            with rasterio.open(root / "plateau.tif", "w", driver="GTiff", width=20, height=20, count=1,
                dtype="float32", crs="EPSG:32643", transform=from_origin(500000, 1400000, 30, 30), nodata=-9999) as dst:
                dst.write(surface, 1)
            filled = fill_with_whitebox(root / "plateau.tif", root)
            pointer = run_whitebox("D8Pointer", {"dem": filled}, root, "pointer.tif", ("--esri_pntr",))
            with rasterio.open(pointer) as src:
                values = src.read(1)
            self.assertTrue(np.all(values[1:-1, 1:-1] > 0))
            metadata = json.loads((root / "conditioning.json").read_text())
            self.assertGreaterEqual(metadata["flat_increment_m"], float(np.spacing(np.float32(900))))


if __name__ == "__main__":
    unittest.main()
