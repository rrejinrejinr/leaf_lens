import numpy as np
import pytest

from app.services.embedder import EMBEDDING_DIM, embed_query, embed_texts


def test_embed_texts_returns_one_vector_per_input():
    vectors = embed_texts(["tomato late blight", "potato early blight", "unrelated sentence about cars"])
    assert len(vectors) == 3
    assert all(len(v) == EMBEDDING_DIM for v in vectors)


def test_embed_texts_empty_list_returns_empty_list():
    assert embed_texts([]) == []


def test_similar_sentences_are_closer_than_unrelated_ones():
    a = np.array(embed_query("Tomato late blight causes dark lesions on leaves."))
    b = np.array(embed_query("Late blight in tomatoes produces dark spots on the foliage."))
    c = np.array(embed_query("The stock market rose sharply on Tuesday."))

    # Vectors are normalized, so dot product == cosine similarity.
    similar_score = float(np.dot(a, b))
    unrelated_score = float(np.dot(a, c))

    assert similar_score > unrelated_score