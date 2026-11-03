"""A reproducible flood-screening plan for local/offline operation."""
import re
from project_paths import region_slug


def local_workflow(query, region, thresholds=None):
    if not re.search(r"flood|risk|river|drain|terrain|hand|inundat|water", query, re.I):
        raise ValueError("GeoThink currently supports terrain-based flood screening. Try 'Find flood-prone areas near rivers'.")
    region_slug(region)
    from regions import target_crs_for_region
    target_crs = target_crs_for_region(region)
    thresholds = thresholds or {}
    operations = [
        ("fetch_dem", "Load the region's local elevation raster", {}, []),
        ("reproject", "Project elevations to the DEM-centred UTM zone in metres", {"target_crs": target_crs}, [1]),
        ("fill_depressions", "Fill enclosed pits to their spill elevation", {}, [2]),
        ("flow_direction", "Route D8 flow downhill and across flats", {}, [3]),
        ("flow_accumulation", "Count contributing upstream cells", {}, [4]),
        ("extract_streams", "Extract the terrain-derived drainage network", {}, [5]),
        ("hand_analysis", "Measure height above downstream connected drainage", {}, [3, 4, 6]),
        ("threshold_classify", "Classify relative flood susceptibility from HAND", {
            "low_hand": thresholds.get("low_hand", 2.0),
            "high_hand": thresholds.get("high_hand", 5.0),
        }, [7]),
        ("export_result", "Export the GeoTIFF and reproducibility manifest", {}, [8]),
    ]
    return {
        "query": query, "region": region,
        "reasoning_summary": "Use depression-filled terrain and D8 flow paths to identify low-lying areas connected to drainage. Classify relative susceptibility using explicit HAND thresholds.",
        "expected_output": "flood_susceptibility_map",
        "steps": [dict(step_id=i, operation=op, description=description, inputs=inputs,
                       depends_on=deps, crs="EPSG:4326" if i == 1 else target_crs)
                  for i, (op, description, inputs, deps) in enumerate(operations, 1)],
    }
