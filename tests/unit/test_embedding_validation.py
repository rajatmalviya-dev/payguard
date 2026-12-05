"""Unit tests for embedding input and output contracts."""

import numpy as np
import pytest
from numpy.typing import NDArray

from payguard.embedding_contract import EMBEDDING_DIMENSION
from payguard.embedding_validation import (
    validate_batch_size,
    validate_embeddings,
    validate_texts,
    validate_token_lengths,
)


def unit_vectors(count: int = 2) -> NDArray[np.float32]:
    vectors = np.zeros(
        (count, EMBEDDING_DIMENSION),
        dtype=np.float32,
    )

    vectors[:, 0] = 1.0

    return vectors


def test_valid_texts() -> None:
    validate_texts(["First passage", "Second passage"])


def test_reject_empty_text_sequence() -> None:
    with pytest.raises(ValueError, match="At least one"):
        validate_texts([])


@pytest.mark.parametrize("text", ["", " ", "\n\t"])
def test_reject_blank_text(text: str) -> None:
    with pytest.raises(ValueError, match="blank"):
        validate_texts([text])


def test_reject_single_string() -> None:
    with pytest.raises(TypeError, match="sequence"):
        validate_texts("Not a sequence of passages")


@pytest.mark.parametrize("batch_size", [0, -1])
def test_reject_invalid_batch_size(batch_size: int) -> None:
    with pytest.raises(ValueError, match="positive"):
        validate_batch_size(batch_size)


def test_valid_batch_size() -> None:
    validate_batch_size(32)


def test_accept_maximum_token_length() -> None:
    validate_token_lengths([1, 327, 512])


def test_reject_oversized_input() -> None:
    with pytest.raises(ValueError, match="513 tokens"):
        validate_token_lengths([513])


def test_token_error_reports_global_index() -> None:
    with pytest.raises(ValueError, match="Input 33"):
        validate_token_lengths(
            [100, 600],
            start_index=32,
        )


def test_reject_zero_token_length() -> None:
    with pytest.raises(ValueError, match="positive"):
        validate_token_lengths([0])


def test_valid_embeddings() -> None:
    validate_embeddings(
        unit_vectors(),
        expected_count=2,
    )


def test_reject_wrong_embedding_dimension() -> None:
    vectors = np.zeros((2, 128), dtype=np.float32)

    with pytest.raises(ValueError, match="shape"):
        validate_embeddings(
            vectors,
            expected_count=2,
        )


def test_reject_wrong_embedding_count() -> None:
    with pytest.raises(ValueError, match="shape"):
        validate_embeddings(
            unit_vectors(),
            expected_count=3,
        )


def test_reject_wrong_dtype() -> None:
    vectors = unit_vectors().astype(np.float64)

    with pytest.raises(ValueError, match="float32"):
        validate_embeddings(
            vectors,
            expected_count=2,
        )


@pytest.mark.parametrize("value", [np.nan, np.inf, -np.inf])
def test_reject_nonfinite_embeddings(value: float) -> None:
    vectors = unit_vectors()
    vectors[0, 0] = value

    with pytest.raises(ValueError, match="non-finite"):
        validate_embeddings(
            vectors,
            expected_count=2,
        )


def test_reject_unnormalized_embeddings() -> None:
    vectors = unit_vectors() * np.float32(2.0)

    with pytest.raises(ValueError, match="L2-normalized"):
        validate_embeddings(
            vectors,
            expected_count=2,
        )


def test_reject_zero_vectors() -> None:
    vectors = np.zeros(
        (2, EMBEDDING_DIMENSION),
        dtype=np.float32,
    )

    with pytest.raises(ValueError, match="L2-normalized"):
        validate_embeddings(
            vectors,
            expected_count=2,
        )
