"""FAISS index over complete GIS manuals with deterministic TF-IDF vectors.

No pretrained model download or pickle metadata is needed. TF-IDF is lexical
retrieval, not a claim of transformer-based semantic embedding.
"""
import asyncio
from collections import Counter
import hashlib
import json
import re
from uuid import uuid4
from pathlib import Path
from threading import RLock
import numpy as np
from project_paths import DATA_DIR

SOURCES = {
    "whitebox": "https://www.whiteboxgeo.com/manual/wbt_book/available_tools/hydrological_analysis.html",
    "rasterio": "https://rasterio.readthedocs.io/en/latest/api/rasterio.html",
    "geopandas": "https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.html",
    "geothink": "project:methodology",
}
_LOCK = RLock()


def tokens(text):
    return re.findall(r"[a-z][a-z0-9_]{2,}", text.lower())


class FAISSDocStore:
    def __init__(self, index_path=None, docs_dir=None):
        self.index_path = Path(index_path or DATA_DIR / "faiss_index" / "docs.index")
        self.metadata_path = self.index_path.with_suffix(".json")
        self.docs_dir = Path(docs_dir or DATA_DIR / "doc_cache")
        self.index = None
        self.documents = []
        self.vocabulary = {}
        self.idf = None
        self.fingerprint = ""

    def _fingerprint(self):
        digest = hashlib.sha256(b"geothink-tfidf-faiss-v1")
        for path in sorted(self.docs_dir.glob("*.md")):
            digest.update(path.name.encode())
            digest.update(path.read_bytes())
        return digest.hexdigest()

    def _encode(self, texts):
        values = np.zeros((len(texts), len(self.vocabulary)), dtype="float32")
        for row, text in enumerate(texts):
            for word, count in Counter(tokens(text)).items():
                col = self.vocabulary.get(word)
                if col is not None:
                    values[row, col] = (1 + np.log(count)) * self.idf[col]
        return values / np.maximum(np.linalg.norm(values, axis=1, keepdims=True), 1e-12)

    def ensure_index(self, force=False):
        import faiss
        faiss.omp_set_num_threads(2)
        with _LOCK:
            fingerprint = self._fingerprint()
            if not force and self.index is not None and fingerprint == self.fingerprint:
                return True
            if not force and self.load(fingerprint):
                return True
            documents = []
            for path in sorted(self.docs_dir.glob("*.md")):
                text = path.read_text(encoding="utf-8")
                for start in range(0, len(text), 1300):
                    chunk = text[start:start + 1600]
                    if chunk.strip():
                        documents.append({"id": f"{path.stem}:{start}", "source": path.stem,
                            "url": SOURCES.get(path.stem, f"local:{path.name}"), "text": chunk})
            if not documents:
                raise RuntimeError("No cached GIS manuals to index")
            df = Counter()
            for doc in documents:
                df.update(set(tokens(doc["text"])))
            words = [word for word, _ in sorted(df.items(), key=lambda x: (-x[1], x[0]))[:4096]]
            self.vocabulary = {word: i for i, word in enumerate(words)}
            self.idf = np.array([np.log((len(documents) + 1) / (df[w] + 1)) + 1 for w in words], "float32")
            self.documents = documents
            self.index = faiss.IndexFlatIP(len(words))
            self.index.add(self._encode([doc["text"] for doc in documents]))
            self.fingerprint = fingerprint
            self.index_path.parent.mkdir(parents=True, exist_ok=True)
            temporary_index = self.index_path.with_name(f"{self.index_path.name}.{uuid4().hex}.tmp")
            temporary_metadata = self.metadata_path.with_name(f"{self.metadata_path.name}.{uuid4().hex}.tmp")
            faiss.write_index(self.index, str(temporary_index))
            checksum = hashlib.sha256(temporary_index.read_bytes()).hexdigest()
            temporary_metadata.write_text(json.dumps({"fingerprint": fingerprint, "documents": documents,
                "vocabulary": self.vocabulary, "idf": self.idf.tolist(), "embedding": "tfidf",
                "index_sha256": checksum}), encoding="utf-8")
            temporary_index.replace(self.index_path)
            temporary_metadata.replace(self.metadata_path)
            return True

    async def build_index(self, force_rebuild=False):
        return await asyncio.to_thread(self.ensure_index, force_rebuild)

    def load(self, expected_fingerprint=None):
        import faiss
        if not self.index_path.exists() or not self.metadata_path.exists():
            return False
        try:
            data = json.loads(self.metadata_path.read_text(encoding="utf-8"))
            if expected_fingerprint and data["fingerprint"] != expected_fingerprint:
                return False
            if data.get("index_sha256") != hashlib.sha256(self.index_path.read_bytes()).hexdigest():
                return False
            self.index = faiss.read_index(str(self.index_path))
            self.documents = data["documents"]
            self.vocabulary = data["vocabulary"]
            self.idf = np.asarray(data["idf"], dtype="float32")
            self.fingerprint = data["fingerprint"]
            return self.index.ntotal == len(self.documents) and self.index.d == len(self.vocabulary)
        except (ValueError, KeyError, OSError, RuntimeError):
            return False

    def retrieve(self, query, k=4):
        self.ensure_index()
        scores, indices = self.index.search(self._encode([query]), min(k, len(self.documents)))
        return [{**self.documents[int(idx)], "score": round(float(score), 6), "retriever": "faiss-tfidf"}
                for score, idx in zip(scores[0], indices[0]) if idx >= 0 and score > 0]

    def search(self, query, k=4):
        return format_context(self.retrieve(query, k))


def format_context(passages):
    return "\n\n".join(f"## [{d['id']}] {d['source']} | {d['url']} | similarity {d['score']:.3f}\n{d['text']}" for d in passages)


_store = None


def doc_store():
    global _store
    with _LOCK:
        if _store is None:
            _store = FAISSDocStore()
        return _store


async def get_doc_store():
    store = doc_store()
    await store.build_index()
    return store


async def retrieve_with_sources(query):
    return await asyncio.to_thread(doc_store().retrieve, query)


async def enrich_with_docs(query):
    return format_context(await retrieve_with_sources(query))
