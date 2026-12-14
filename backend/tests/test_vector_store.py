import pytest

from app.services import vector_store
from app.services.embedder import embed_texts


@pytest.fixture(autouse=True)
def isolate_faiss_index(tmp_path, monkeypatch):
    """Use a throwaway index file per test so tests do not interfere with
    each other or with your real knowledge-base index.
    """
    monkeypatch.setattr(vector_store.settings, "FAISS_INDEX_DIR", str(tmp_path))
    vector_store._index = None  # force a fresh in-memory index for this test
    yield
    vector_store._index = None


def test_add_and_search_returns_the_closest_vector():
    texts = ["tomato late blight symptoms", "potato early blight symptoms", "unrelated sentence about cars"]
    vectors = embed_texts(texts)
    vector_store.add_vectors([101, 102, 103], vectors)

    query_vector = embed_texts(["symptoms of late blight on tomato leaves"])[0]
    results = vector_store.search(query_vector, top_k=2)

    assert len(results) == 2
    top_id, top_score = results[0]
    assert top_id == 101  # the most similar text was about tomato late blight
    assert -1.0 <= top_score <= 1.0


def test_remove_vectors_excludes_them_from_future_searches():
    vectors = embed_texts(["apple scab", "apple black rot"])
    vector_store.add_vectors([201, 202], vectors)
    vector_store.remove_vectors([201])

    results = vector_store.search(embed_texts(["apple scab symptoms"])[0], top_k=5)
    returned_ids = [chunk_id for chunk_id, _ in results]
    assert 201 not in returned_ids
    assert 202 in returned_ids


def test_search_on_empty_index_returns_empty_list():
    results = vector_store.search(embed_texts(["anything"])[0], top_k=5)
    assert results == []


def test_total_vectors_reflects_additions():
    assert vector_store.total_vectors() == 0
    vector_store.add_vectors([1, 2, 3], embed_texts(["a", "b", "c"]))
    assert vector_store.total_vectors() == 3