import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import box

from benchmark import compare_benchmark
from map_sources import validate_nasa_date
from world_map import create_interactive_map, map_iframe


class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.pred = self.write("prediction.tif", [[3, 3], [1, 1]], nodata=0)

    def write(self, name, values, nodata=255, transform=None):
        values = np.array(values, dtype="uint8")
        path = self.root / name
        with rasterio.open(path, "w", driver="GTiff", count=1, width=values.shape[1],
                           height=values.shape[0], dtype="uint8", crs="EPSG:32644",
                           transform=transform or from_origin(500000, 1200000, 30, 30), nodata=nodata) as dst:
            dst.write(values, 1)
        return path

    def test_known_confusion_matrix(self):
        ref = self.write("reference.tif", [[1, 0], [1, 0]])
        result = compare_benchmark(self.pred, ref)
        scores = result["metrics"]
        self.assertEqual([scores[k] for k in ("TP", "TN", "FP", "FN")], [1, 1, 1, 1])
        self.assertAlmostEqual(scores["iou"], 1 / 3, places=5)
        self.assertEqual(scores["f1"], 0.5)
        with rasterio.open(result["difference_tif"]) as src:
            np.testing.assert_array_equal(src.read(1), [[1, 3], [4, 2]])
        json.dumps(result, allow_nan=False)

    def test_unknown_and_nodata_are_not_dry(self):
        ref = self.write("unknown.tif", [[1, 255], [7, 0]])
        result = compare_benchmark(self.pred, ref)
        self.assertEqual(result["joint_valid_cells"], 2)
        self.assertEqual(result["metrics"]["FP"], 0)
        self.assertEqual(result["metrics"]["FN"], 0)

    def test_coarse_reference_is_scored_at_native_resolution(self):
        pred = self.write("fine.tif", [[3, 3, 3, 3], [3, 3, 3, 3], [1, 1, 1, 1], [1, 1, 1, 1]],
                          nodata=0, transform=from_origin(500000, 1200000, 15, 15))
        ref = self.write("coarse.tif", [[1, 0], [1, 0]])
        result = compare_benchmark(pred, ref)
        self.assertEqual(result["joint_valid_cells"], 4)

    def test_nonoverlap_rejected(self):
        ref = self.write("elsewhere.tif", [[1, 0], [0, 0]], transform=from_origin(900000, 2000000, 30, 30))
        with self.assertRaisesRegex(ValueError, "no spatial overlap"):
            compare_benchmark(self.pred, ref)

    def test_polygon_needs_observation_coverage_for_scores(self):
        ref = self.root / "flood.geojson"
        gpd.GeoDataFrame(geometry=[box(500000, 1199940, 500030, 1200000)], crs="EPSG:32644").to_file(ref, driver="GeoJSON")
        result = compare_benchmark(self.pred, ref)
        self.assertEqual(result["status"], "overlay_only")
        self.assertNotIn("metrics", result)
        aoi = self.root / "aoi.geojson"
        gpd.GeoDataFrame(geometry=[box(500000, 1199940, 500060, 1200000)], crs="EPSG:32644").to_file(aoi, driver="GeoJSON")
        scored = compare_benchmark(self.pred, ref, coverage_path=aoi)
        self.assertEqual(scored["metrics"]["f1"], 0.5)
        self.assertEqual(scored["joint_valid_cells"], 4)

    def test_class_overlap_rejected_and_no_flood_metrics_undefined(self):
        ref = self.write("dry.tif", [[0, 0], [0, 0]])
        with self.assertRaisesRegex(ValueError, "disjoint"):
            compare_benchmark(self.pred, ref, flood_values="0,1", dry_values="0")
        result = compare_benchmark(self.pred, ref)
        self.assertIsNone(result["metrics"]["recall"])

    def test_map_has_real_coordinates_dated_api_and_embeddable_document(self):
        with patch("world_map.validate_nasa_date", return_value="2023-12-05"):
            path = create_interactive_map("Test place", self.pred, show_nasa=True, observation_date="2023-12-05")
        html = Path(path).read_text(encoding="utf-8")
        for value in ("MODIS_Combined_Flood_3-Day", "2023-12-05", "OpenStreetMap", "World_Imagery", "EPSG3857"):
            self.assertIn(value, html)
        self.assertIn("srcdoc=", map_iframe(path))
        self.assertNotIn("500000.0, 1200000.0", html)

    def test_date_validation_rejects_service_gaps(self):
        metadata = {"latest": "2026-10-28", "intervals": ["2023-07-26/2026-10-28/P1D"]}
        self.assertEqual(validate_nasa_date("2023-12-05", metadata), "2023-12-05")
        with self.assertRaises(ValueError):
            validate_nasa_date("2015-12-01", metadata)


if __name__ == "__main__":
    unittest.main()
