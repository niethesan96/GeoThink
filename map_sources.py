"""Public map APIs. Display imagery is never treated as binary reference data."""
import json
import time
from datetime import date
import xml.etree.ElementTree as ET
import httpx
from project_paths import DATA_DIR

GIBS_WMS = "https://gibs.earthdata.nasa.gov/wms/epsg3857/best/wms.cgi"
FLOOD_LAYER = "MODIS_Combined_Flood_3-Day"
CEMS_API = "https://rapidmapping.emergency.copernicus.eu/backend/dashboard-api/public-activations-info/"


def nasa_flood_metadata(refresh=False):
    cache = DATA_DIR / "map_sources" / "nasa_flood.json"
    if not refresh and cache.exists() and time.time() - cache.stat().st_mtime < 86400:
        return json.loads(cache.read_text(encoding="utf-8"))
    try:
        response = httpx.get(GIBS_WMS, params={"service": "WMS", "request": "GetCapabilities", "version": "1.3.0"}, timeout=25)
        response.raise_for_status()
        ns = {"w": "http://www.opengis.net/wms"}
        root = ET.fromstring(response.content)
        for layer in root.findall(".//w:Layer", ns):
            name = layer.find("w:Name", ns)
            if name is not None and name.text == FLOOD_LAYER:
                dimension = next(d for d in layer.findall("w:Dimension", ns) if d.get("name") == "time")
                result = {"layer": FLOOD_LAYER, "latest": dimension.get("default"),
                          "intervals": dimension.text.split(","), "wms": GIBS_WMS,
                          "source": "NASA GIBS / LANCE MODIS 3-day flood composite"}
                cache.parent.mkdir(parents=True, exist_ok=True)
                cache.write_text(json.dumps(result, indent=2), encoding="utf-8")
                return result
        raise ValueError("NASA flood layer missing from service capabilities")
    except (httpx.HTTPError, ValueError, ET.ParseError):
        if cache.exists():
            result = json.loads(cache.read_text(encoding="utf-8"))
            result["cached"] = True
            return result
        raise RuntimeError("NASA metadata is unavailable. Turn off the satellite layer to use the map.")


def validate_nasa_date(value, metadata=None):
    try:
        day = date.fromisoformat(value)
    except (ValueError, TypeError) as exc:
        raise ValueError("Satellite observation date must be YYYY-MM-DD") from exc
    metadata = metadata or nasa_flood_metadata()
    for interval in metadata["intervals"]:
        parts = interval.split("/")
        start, end = parts[0], parts[1] if len(parts) > 1 else parts[0]
        if date.fromisoformat(start) <= day <= date.fromisoformat(end):
            return day.isoformat()
    raise ValueError(f"NASA has no advertised image for {value}. Latest: {metadata['latest']}.")


def search_copernicus(query=""):
    response = httpx.get(CEMS_API, params={"limit": 1000}, timeout=30)
    response.raise_for_status()
    results = []
    terms = query.casefold().split()
    for event in response.json().get("results", []):
        if "flood" not in str(event.get("category", "")).casefold():
            continue
        if all(term in json.dumps(event).casefold() for term in terms):
            results.append({key: event.get(key) for key in ("code", "name", "countries", "eventTime", "centroid")})
    return results
