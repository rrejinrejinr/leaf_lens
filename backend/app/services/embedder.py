"""Turn text into embedding vectors using a small, fast ONNX-based embedding model.

Uses fastembed instead of sentence-transformers to avoid pulling in the full
transformers/torch stack a second time (the disease classifier already needs
torch/torchvision) -- this keeps memory usage low enough for constrained
environments like Render's free tier. The model downloads automatically on
first use (~80MB) and is cached afterward, so later runs are fast.
"""
import threading

from fastembed import TextEmbedding

MODEL_NAME = "BAAI/bge-small-en-v1.5"  # 384-dimensional, small, fast on CPU
EMBEDDING_DIM = 384

_lock = threading.Lock()
_model: TextEmbedding | None = None


def _get_model() -> TextEmbedding:
    global _model
    with _lock:
        if _model is None:
            _model = TextEmbedding(model_name=MODEL_NAME)
        return _model


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed a batch of strings. Returns one vector (list of floats) per input."""
    if not texts:
        return []
    model = _get_model()
    vectors = list(model.embed(texts))
    return [v.tolist() for v in vectors]


def embed_query(text: str) -> list[float]:
    """Embed a single piece of text, e.g. a user's question."""
    return embed_texts([text])[0]