#!/usr/bin/env python3
"""
Download SRTM DEM for Chennai using the elevation package.
Run: pip install elevation
Then: python download_chennai_dem.py
"""

import subprocess
import sys
from pathlib import Path

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

def download_chennai_dem():
    """Download SRTM 30m DEM for Chennai metropolitan area."""

    output_file = DATA_DIR / "dem_chennai.tif"

    # Chennai bounding box (WGS84)
    # Covers: 12.9°N to 13.2°N, 80.1°E to 80.3°E
    # Includes: Marina Beach, Adyar, Cooum, Anna Nagar, T. Nagar
    bounds = {
        'west': 80.1,
        'south': 12.9,
        'east': 80.3,
        'north': 13.2
    }

    print("Downloading SRTM 30m DEM for Chennai...")
    print(f"Bounds: {bounds}")
    print(f"Output: {output_file}")

    try:
        # Use elevation CLI
        cmd = [
            'eio', 'clip',
            '-o', str(output_file),
            '--bounds', str(bounds['west']), str(bounds['south']),
            str(bounds['east']), str(bounds['north'])
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

        if result.returncode == 0:
            print(f"✅ Success: {output_file}")
            print(f"   Size: {output_file.stat().st_size / 1024 / 1024:.1f} MB")

            # Verify with rasterio
            try:
                import rasterio
                with rasterio.open(output_file) as src:
                    print(f"   CRS: {src.crs}")
                    print(f"   Size: {src.width}×{src.height}")
                    print(f"   Bounds: {src.bounds}")
            except ImportError:
                pass

            return True
        else:
            print(f"❌ Error: {result.stderr}")
            return False

    except FileNotFoundError:
        print("❌ 'eio' command not found. Install with: pip install elevation")
        return False
    except subprocess.TimeoutExpired:
        print("❌ Download timed out (5 minutes). Try again or use manual download.")
        return False


def download_alternative():
    """Alternative: Use requests to download from OpenTopography API."""
    import requests

    print("Trying alternative download from OpenTopography...")

    # OpenTopography SRTM download URL
    url = "https://portal.opentopography.org/API/globaldem"
    params = {
        'demtype': 'SRTMGL3',  # SRTM 90m (faster, smaller)
        'west': 80.1,
        'south': 12.9,
        'east': 80.3,
        'north': 13.2,
        'outputFormat': 'GTiff'
    }

    output_file = DATA_DIR / "dem_chennai.tif"

    try:
        response = requests.get(url, params=params, timeout=120)
        if response.status_code == 200:
            with open(output_file, 'wb') as f:
                f.write(response.content)
            print(f"✅ Downloaded: {output_file} ({len(response.content)/1024/1024:.1f} MB)")
            return True
        else:
            print(f"❌ HTTP {response.status_code}: {response.text[:200]}")
            return False
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("CHENNAI DEM DOWNLOADER")
    print("=" * 50)

    if not download_chennai_dem():
        print("Trying alternative method...")
        download_alternative()

    print("" + "=" * 50)
    print("NEXT STEPS:")
    print("=" * 50)
    print("1. If download succeeded, rename file:")
    print("   copy data\dem_chennai.tif data\dem.tif")
    print("   (Or modify executor.py to use dem_chennai.tif)")
    print("2. Run the pipeline:")
    print("   python app.py")
    print("   Query: Show flood risk for Chennai coastal area")
    print("   Region: Chennai")