"""Download and verify the pinned embedding model."""

from time import perf_counter

from payguard.embedding_contract import (
    MODEL_ID,
    MODEL_REVISION,
)
from payguard.embeddings import BGEEmbedder


def main() -> None:
    print("Model:", MODEL_ID)
    print("Revision:", MODEL_REVISION)

    start = perf_counter()

    embedder = BGEEmbedder(
        device="cpu",
        local_files_only=False,
    )

    elapsed = perf_counter() - start

    parameters = sum(parameter.numel() for parameter in embedder.model.parameters())

    parameter_bytes = sum(
        parameter.numel() * parameter.element_size() for parameter in embedder.model.parameters()
    )

    print("Model loaded successfully.")
    print("Parameters:", f"{parameters:,}")
    print(
        "Parameter memory MiB:",
        round(parameter_bytes / 1024**2, 2),
    )
    print("Load time seconds:", round(elapsed, 3))


if __name__ == "__main__":
    main()
