"""FAISS vector index for chunk embeddings.

FAISS stores vectors only — no text. We use each chunk's database `id` as
its FAISS vector id (IndexIDMap), so a search result's id looks up directly
into the `chunks` SQL table for the actual text, page number, and document.

The index lives on disk at settings.FAISS_INDEX_DIR / "chunks.index" and is
rebuilt in memory from that file each time the app starts.
"""
import threading
from pathlib import Path

import faiss
import numpy as np

from app.config import settings
from app.services.embedder import EMBEDDING_DIM

_lock = threading.Lock()
_index: faiss.IndexIDMap | None = None


def _index_path() -> Path:
    return Path(settings.FAISS_INDEX_DIR) / "chunks.index"


def _new_empty_index() -> faiss.IndexIDMap:
    # Inner product on normalized vectors == cosine similarity.
    base = faiss.IndexFlatIP(EMBEDDING_DIM)
    return faiss.IndexIDMap(base)


def _get_index() -> faiss.IndexIDMap:
    global _index
    with _lock:
        if _index is None:
            path = _index_path()
            if path.exists():
                _index = faiss.read_index(str(path))
            else:
                _index = _new_empty_index()
        return _index


def save_index() -> None:
    path = _index_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(_get_index(), str(path))


def add_vectors(chunk_ids: list[int], vectors: list[list[float]]) -> None:
    """Add vectors to the index, keyed by their chunk database ids."""
    if not chunk_ids:
        return
    index = _get_index()
    ids_array = np.array(chunk_ids, dtype=np.int64)
    vectors_array = np.array(vectors, dtype=np.float32)
    index.add_with_ids(vectors_array, ids_array)
    save_index()


def remove_vectors(chunk_ids: list[int]) -> None:
    """Remove vectors for the given chunk ids (used when a document is deleted)."""
    if not chunk_ids:
        return
    index = _get_index()
    ids_array = np.array(chunk_ids, dtype=np.int64)
    index.remove_ids(ids_array)
    save_index()


def search(query_vector: list[float], top_k: int = 5) -> list[tuple[int, float]]:
    """Return up to top_k (chunk_id, similarity_score) pairs, best first.

    similarity_score is a cosine similarity in [-1, 1] (close to 1 = very similar).
    """
    index = _get_index()
    if index.ntotal == 0:
        return []

    query_array = np.array([query_vector], dtype=np.float32)
    k = min(top_k, index.ntotal)
    scores, ids = index.search(query_array, k)

    results = []
    for chunk_id, score in zip(ids[0], scores[0]):
        if chunk_id == -1:  # FAISS pads with -1 if fewer than k results exist
            continue
        results.append((int(chunk_id), float(score)))
    return results


def total_vectors() -> int:
    return _get_index().ntotal