"""Integration tests using the locally cached embedding model."""

import numpy as np
import pytest

from payguard.embeddings import BGEEmbedder

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module")
def embedder() -> BGEEmbedder:
    return BGEEmbedder(device="cpu")


def test_document_embedding_shape(
    embedder: BGEEmbedder,
) -> None:
    vectors = embedder.embed_documents(["Payment dispute evidence.", "Cardholder data protection."])

    assert vectors.shape == (2, 384)
    assert vectors.dtype == np.float32

    np.testing.assert_allclose(
        np.linalg.norm(vectors, axis=1),
        1.0,
        atol=1e-5,
    )


def test_query_embedding_shape(
    embedder: BGEEmbedder,
) -> None:
    vectors = embedder.embed_queries(["What evidence is required?"])

    assert vectors.shape == (1, 384)


def test_batch_size_consistency(
    embedder: BGEEmbedder,
) -> None:
    texts = [
        "Human approval is required.",
        "Disputes require supporting evidence.",
        "Protect sensitive payment information.",
    ]

    individual = embedder.embed_documents(
        texts,
        batch_size=1,
    )

    batched = embedder.embed_documents(
        texts,
        batch_size=3,
    )

    np.testing.assert_allclose(
        individual,
        batched,
        atol=1e-5,
        rtol=1e-4,
    )


def test_repeated_inference_consistency(
    embedder: BGEEmbedder,
) -> None:
    texts = ["Payment dispute review."]

    first = embedder.embed_documents(texts)
    second = embedder.embed_documents(texts)

    np.testing.assert_allclose(
        first,
        second,
        atol=1e-6,
        rtol=1e-5,
    )


def test_reject_oversized_document(
    embedder: BGEEmbedder,
) -> None:
    with pytest.raises(ValueError, match="maximum allowed"):
        embedder.embed_documents(["payment " * 600])


def test_reject_oversized_query(
    embedder: BGEEmbedder,
) -> None:
    with pytest.raises(ValueError, match="maximum allowed"):
        embedder.embed_queries(["payment " * 600])


def test_semantic_retrieval(
    embedder: BGEEmbedder,
) -> None:
    documents = [
        "Supporting evidence is required for payment disputes.",
        "Bananas grow in tropical climates.",
    ]

    document_vectors = embedder.embed_documents(documents)

    query_vector = embedder.embed_queries(["What evidence is needed for a disputed payment?"])

    scores = query_vector @ document_vectors.T

    assert scores[0, 0] > scores[0, 1]
