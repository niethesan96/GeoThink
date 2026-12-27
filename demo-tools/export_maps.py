"""Export checked GeoThink runs as data layers for the GitHub Pages viewer."""
import json
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image
from rasterio.warp import calculate_default_transform, reproject, transform_bounds


ROOT = Path(__file__).resolve().parents[1]
DEST = Path(__file__).resolve().parent / "dist"
WEB_CRS = "EPSG:3857"


def export_city(city, folder):
    with rasterio.open(folder / f"flood_risk_{city.lower()}.tif") as src:
        grid, width, height = calculate_default_transform(
            src.crs, WEB_CRS, src.width, src.height, *src.bounds
        )
        bounds = transform_bounds(
            WEB_CRS, "EPSG:4326", *rasterio.transform.array_bounds(height, width, grid)
        )
        counts = np.bincount(src.read(1).ravel(), minlength=4).tolist()

        def warp(dataset):
            out = np.zeros((height, width), np.uint8)
            reproject(rasterio.band(dataset, 1), out, dst_transform=grid,
                      dst_crs=WEB_CRS, dst_nodata=0)
            return out

        risk = warp(src)
        with rasterio.open(folder / "streams.tif") as streams:
            stream = warp(streams)

    # app.js reads class from bits 0–1 and the drainage flag from bit 2.
    packed = risk + 4 * (stream == 1).astype(np.uint8)
    Image.fromarray(packed).save(DEST / f"{city}.png", optimize=True)
    coverage = round(100 * sum(counts[1:]) / sum(counts), 3)
    return dict(bounds=bounds, counts=counts, coverage=coverage)


def main():
    report = ROOT / "reports" / "app_city_validation.json"
    runs = json.loads(report.read_text(encoding="utf-8"))["runs"]
    folders = {}
    for row in runs:
        # The checked-in report can contain paths from another Windows machine.
        name = Path(row.get("output_dir", "").replace("\\", "/")).name
        folder = ROOT / "outputs" / name
        city = row["city"]
        if (row.get("status") != "passed" or not (folder / "streams.tif").is_file()
                or not (folder / f"flood_risk_{city.lower()}.tif").is_file()):
            raise SystemExit(f"Missing or failed run for {city}. Run python validate_app_cities.py first.")
        folders[city] = folder
    if len(folders) != 8:
        raise SystemExit("Incomplete city report. Finish python validate_app_cities.py first.")

    DEST.mkdir(parents=True, exist_ok=True)
    cities = {city: export_city(city, folder) for city, folder in folders.items()}
    (DEST / "cities.js").write_text("const cities = " + json.dumps(cities) + ";", encoding="utf-8")
    print(f"Exported {len(cities)} cities to {DEST}")


if __name__ == "__main__":
    main()
