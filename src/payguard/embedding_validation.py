"""Validation for embedding inputs and numerical outputs."""

from collections.abc import Sequence
from typing import Any

import numpy as np
from numpy.typing import NDArray

from payguard.embedding_contract import (
    EMBEDDING_DIMENSION,
    MAX_SEQUENCE_LENGTH,
)


def validate_texts(texts: Sequence[str]) -> None:
    """Reject invalid embedding inputs."""
    if isinstance(texts, str):
        raise TypeError("Expected a sequence of strings.")

    if not texts:
        raise ValueError("At least one text is required.")

    for index, text in enumerate(texts):
        if not isinstance(text, str):
            raise TypeError(f"Input {index} must be a string.")

        if not text.strip():
            raise ValueError(f"Input {index} is blank.")


def validate_batch_size(batch_size: int) -> None:
    """Require a positive batch size."""
    if batch_size <= 0:
        raise ValueError("Batch size must be positive.")


def validate_token_lengths(
    lengths: Sequence[int],
    *,
    start_index: int = 0,
) -> None:
    """Reject inputs that exceed the model's token budget."""
    for index, length in enumerate(lengths):
        if length <= 0:
            raise ValueError("Token length must be positive.")

        if length > MAX_SEQUENCE_LENGTH:
            raise ValueError(
                f"Input {start_index + index} contains "
                f"{length} tokens; maximum allowed is "
                f"{MAX_SEQUENCE_LENGTH}."
            )


def validate_embeddings(
    embeddings: NDArray[Any],
    *,
    expected_count: int,
) -> None:
    """Validate embedding shape, dtype and normalization."""
    expected_shape = (
        expected_count,
        EMBEDDING_DIMENSION,
    )

    if embeddings.shape != expected_shape:
        raise ValueError(
            f"Unexpected embedding shape: {embeddings.shape}; expected {expected_shape}."
        )

    if embeddings.dtype != np.float32:
        raise ValueError("Embeddings must use float32.")

    if not np.isfinite(embeddings).all():
        raise ValueError("Embeddings contain non-finite values.")

    norms = np.linalg.norm(embeddings, axis=1)

    if not np.allclose(
        norms,
        1.0,
        atol=1e-5,
        rtol=0.0,
    ):
        raise ValueError("Embeddings are not L2-normalized.")
