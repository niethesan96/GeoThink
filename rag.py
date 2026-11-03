# rag.py
"""
RAG system with Firecrawl fallback and local cache.
"""

import httpx
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))

FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")
FIRECRAWL_URL = "https://api.firecrawl.dev/v1/scrape"

# Local cache directory
from project_paths import DATA_DIR
CACHE_DIR = DATA_DIR / "doc_cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

DOC_SOURCES = {
    "whitebox": "https://www.whiteboxgeo.com/manual/wbt_book/available_tools/hydrological_analysis.html",
    "geopandas": "https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.html",
    "rasterio": "https://rasterio.readthedocs.io/en/latest/api/rasterio.html",
}

KEYWORD_MAP = {
    "whitebox": ["dem", "elevation", "hand", "flow", "drainage", "watershed", "breach", "depression", "stream", "terrain"],
    "geopandas": ["vector", "shapefile", "join", "clip", "dissolve", "geodataframe", "boundary"],
    "rasterio": ["raster", "tif", "pixel", "band", "reproject", "mask", "classify"],
}


async def _fetch_with_cache(url: str, source_name: str, refresh: bool = False) -> str:
    """
    Fetch doc with local file cache fallback.
    If Firecrawl fails, try to load from local cache.
    """
    cache_file = CACHE_DIR / f"{source_name}.md"
    
    # Prefer available reference material for fast, reproducible local runs.
    if cache_file.exists() and not refresh:
        return cache_file.read_text(encoding="utf-8")

    # Fetch when no local source is available
    if FIRECRAWL_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(
                    FIRECRAWL_URL,
                    headers={
                        "Authorization": f"Bearer {FIRECRAWL_API_KEY}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "url": url,
                        "formats": ["markdown"],
                        "onlyMainContent": True,
                    }
                )
                response.raise_for_status()
            
            data = response.json()
            markdown = data.get("data", {}).get("markdown", "")
            
            # Save to cache for future fallback
            if markdown:
                try:
                    with open(cache_file, "w", encoding="utf-8") as f:
                        f.write(markdown)
                except Exception:
                    pass
            
            return markdown
            
        except Exception as e:
            print(f"[RAG] Firecrawl failed for {source_name}: {e}")
    
    # Fallback: load from cache
    if cache_file.exists():
        print(f"[RAG] Using cached docs for {source_name}")
        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                return f.read()
        except Exception:
            pass
    
    # Ultimate fallback: return empty but don't crash
    print(f"[RAG] WARNING: No docs available for {source_name}")
    return ""


async def enrich_with_docs(query: str) -> str:
    """
    Main entry point — fetches docs with fallback.
    """
    # Determine relevant sources
    q = query.lower()
    relevant_sources = []
    
    for source, keywords in KEYWORD_MAP.items():
        if any(k in q for k in keywords):
            relevant_sources.append(source)
    
    if not relevant_sources:
        relevant_sources = ["whitebox"]  # Default

    print(f"[RAG] Relevant sources for query: {relevant_sources}")

    # Fetch docs with fallback
    context_parts = []
    for source in relevant_sources:
        url = DOC_SOURCES.get(source)
        if not url:
            continue
        
        text = await _fetch_with_cache(url, source)
        if text:
            # Cap length to prevent context overflow
            import re
            terms = set(re.findall(r"[a-z]{3,}", query.lower())) | {"hand", "flow", "depression", "drainage"}
            chunks = [text[i:i + 1200] for i in range(0, len(text), 1000)]
            ranked = sorted(enumerate(chunks), key=lambda item: sum(item[1].lower().count(term) for term in terms), reverse=True)
            capped = "\n...\n".join(chunk for _, chunk in ranked[:3])
            context_parts.append(f"## {source}\n{capped}")
            print(f"[RAG] Fetched {len(text)} chars from {url}")

    total_context = "\n\n".join(context_parts)
    print(f"[RAG] Total context: {len(total_context)} chars")
    return total_context


# The active retrieval backend indexes the complete cached manuals with FAISS.
from doc_index import enrich_with_docs, retrieve_with_sources


async def refresh_documentation():
    import asyncio
    import time
    from datetime import datetime, timezone
    started = time.time()
    results = await asyncio.gather(*[_fetch_with_cache(url, name, refresh=True) for name, url in DOC_SOURCES.items()])
    from doc_index import doc_store
    await doc_store().build_index(force_rebuild=True)
    summary = {}
    for name, text in zip(DOC_SOURCES, results):
        path = CACHE_DIR / f"{name}.md"
        modified = path.stat().st_mtime if path.exists() else 0
        summary[name] = {"characters_available": len(text), "source": DOC_SOURCES[name],
            "refreshed": modified >= started,
            "cache_updated_at": datetime.fromtimestamp(modified, timezone.utc).isoformat() if modified else None,
            "refresh_attempted": bool(FIRECRAWL_API_KEY)}
    return summary
