"""Turn text into embedding vectors using a small, fast Sentence Transformers model.

The model downloads automatically on first use (~80MB) and is cached by
Hugging Face afterward, so later runs are fast and work offline.
"""
import threading

from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"  # 384-dimensional, small, fast on CPU
EMBEDDING_DIM = 384

_lock = threading.Lock()
_model: SentenceTransformer | None = None


def _get_model() -> SentenceTransformer:
    global _model
    with _lock:
        if _model is None:
            _model = SentenceTransformer(MODEL_NAME)
        return _model


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed a batch of strings. Returns one vector (list of floats) per input."""
    if not texts:
        return []
    model = _get_model()
    vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return vectors.tolist()


def embed_query(text: str) -> list[float]:
    """Embed a single piece of text, e.g. a user's question."""
    return embed_texts([text])[0]