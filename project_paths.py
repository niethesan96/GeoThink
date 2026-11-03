"""Project paths and region identifiers shared by all entry points."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "outputs"


def region_slug(region):
    slug = re.sub(r"[^a-z0-9]+", "_", region.strip().lower()).strip("_")
    if not slug:
        raise ValueError("Region must contain letters or numbers")
    return {"tiruchirappalli": "trichy", "tiruchi": "trichy", "madras": "chennai",
            "bangalore": "bengaluru", "mysore": "mysuru", "cochin": "kochi", "kochin": "kochi"}.get(slug, slug)
