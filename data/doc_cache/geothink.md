# GeoThink methodology and parameter scope

HAND means Height Above Nearest Drainage along a connected downstream flow path.
Priority-Flood fills enclosed DEM depressions to their spill elevation. D8 routing
chooses steepest metric slope and resolves flats with an acyclic drainage tree.
Classify HAND, not absolute DEM elevation. HAND thresholds are heuristic and need
local calibration against held-out observations; GIS manuals alone do not validate
flood predictions. Nobre et al. 2011: https://doi.org/10.1016/j.jhydrol.2011.03.051

Use a metric UTM projection before hydrology and vector buffering. Propagate NoData.
An observed flood polygon does not declare dry coverage outside its surveyed AOI.
Benchmark raster unknown/permanent-water classes must be excluded unless documented
otherwise. Align grids before IoU/precision/recall/F1 calculation. Building footprints
represent exposure indicators, not measured building damage or population impacts.
