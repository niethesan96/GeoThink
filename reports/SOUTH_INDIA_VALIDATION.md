# South India integration validation - 29 October 2026

Eight city-centred AOIs across five southern states were processed with real DEMs, the local planner and the installed WhiteboxTools v2.0.0 engine. All 11 data-integrity checks passed for every AOI. These checks do not measure observed flood accuracy.

| City | State | UTM CRS | Classified raster cells | Integrity checks |
|---|---|---|---:|---|
| Bengaluru | Karnataka | EPSG:32643 | 96.41% | 11/11 passed |
| Hyderabad | Telangana | EPSG:32644 | 95.65% | 11/11 passed |
| Kochi | Kerala | EPSG:32643 | 98.23% | 11/11 passed |
| Coimbatore | Tamil Nadu | EPSG:32643 | 96.56% | 11/11 passed |
| Vijayawada | Andhra Pradesh | EPSG:32644 | 97.43% | 11/11 passed |
| Mysuru | Karnataka | EPSG:32643 | 97.08% | 11/11 passed |
| Trichy | Tamil Nadu | EPSG:32644 | 97.75% | 11/11 passed |
| Chennai | Tamil Nadu | EPSG:32644 | 98.66% | 11/11 passed |

Coverage is the fraction of raster cells receiving a HAND-based class, not accuracy or the fraction of exposed land. Unclassified cells are unknown; coastal AOIs include open water. Rectangles are research AOIs, not official municipal boundaries.

## Defects caught and corrected

- Plans used to select UTM zone 44 for every city. The planner now derives the zone from the actual DEM location, checks LLM projection output and rejects a mismatched execution CRS. Bengaluru, Mysuru, Kochi and Coimbatore correctly use zone 43.
- WhiteboxTools v2.0.0 saved flat gradients as float32, rounding away sub-ULP differences on elevated plateaus. The precision-aware flat increment is now logged in each run. Interior unresolved flow sinks were zero in all eight corrected runs. Flood classification thresholds were not tuned to increase coverage.

| Same AOI, native engine | Before precision fix | After precision fix |
|---|---:|---:|
| Bengaluru classified coverage | 59.363% | 96.412% |
| Hyderabad classified coverage | 22.734% | 95.648% |

## Additional checks and limits

- The NumPy fallback was also exercised on Bengaluru and Kochi. Their classified coverage was 95.668% and 88.445%, respectively; the latter is partial coverage, not observed dry land.
- An auto/LLM provider probe on Bengaluru fell back to the local template because the provider was unavailable. A regression test separately verifies that incorrect LLM projection choices are rejected. Successful live-LLM operation across these cities is not claimed.
- The automated regression suite passed 32 tests, including a native high-elevation plateau drainage test.
- Existing Trichy/Chennai DEMs were preserved; their original acquisition provenance was not recorded. The six new AOIs use [Mapzen Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), a historical blended elevation product. One-arc-second output sampling does not establish native sensor resolution. URLs/hashes/attribution are stored with each new DEM and in the JSON report.
- Terrain attribution: global ETOPO1 (NOAA), SRTM/GMTED2010 (USGS), Mapzen/Terrain Tiles; [provider attribution details](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).
- No observed flood-event benchmark was supplied, so no measured IoU, precision, recall or predictive accuracy is reported.

## Artifacts and reproduction

![City map gallery](city_maps.png)

[Machine-readable JSON](city_validation.json) | [CSV matrix](city_validation.csv)

```powershell
.\venv\Scripts\python.exe prepare_city_dem.py
.\venv\Scripts\python.exe validate_cities.py
```

Full per-run output locations, conditioning parameters and source manifests are recorded in the JSON matrix.