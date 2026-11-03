# build_index.py
import asyncio
from faiss_rag import FAISSDocStore

async def main():
    print("=" * 50)
    print("Building FAISS Index for GeoThink")
    print("Indexing full cached manuals with deterministic TF-IDF vectors")
    print("=" * 50)
    
    store = FAISSDocStore()
    success = await store.build_index(force_rebuild=True)
    
    if success:
        print("\n✓ Index built successfully!")
        # Quick test
        result = store.search("flood risk hand analysis", k=2)
        print(f"✓ Test search returned {len(result)} chars")
    else:
        print("\n✗ Index build failed")

if __name__ == "__main__":
    asyncio.run(main())
