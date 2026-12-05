"""Benchmark full-corpus embedding inference."""

import argparse
import json
import statistics
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from payguard.embedding_contract import (
    MODEL_ID,
    MODEL_REVISION,
)
from payguard.embeddings import BGEEmbedder
from payguard.ingestion import file_sha256
from payguard.schemas import DocumentChunk


def synchronize(device: str) -> None:
    if device == "cuda":
        torch.cuda.synchronize()


def main() -> None:
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--device",
        choices=["cpu", "cuda"],
        default="cpu",
    )

    parser.add_argument(
        "--batch-size",
        type=int,
        default=32,
    )

    parser.add_argument(
        "--repeats",
        type=int,
        default=3,
    )

    parser.add_argument(
        "--cpu-threads",
        type=int,
        default=4,
    )

    parser.add_argument(
        "--corpus",
        type=Path,
        default=Path("data/processed/chunks.jsonl"),
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs/embedding-benchmarks"),
    )

    args = parser.parse_args()

    if args.repeats <= 0:
        raise ValueError("Repeats must be positive.")

    if args.cpu_threads <= 0:
        raise ValueError("CPU threads must be positive.")

    if args.batch_size <= 0:
        raise ValueError("Batch size must be positive.")

    torch.set_num_threads(args.cpu_threads)

    chunks = [
        DocumentChunk.model_validate_json(line)
        for line in args.corpus.read_text(encoding="utf-8").splitlines()
    ]

    if not chunks:
        raise ValueError("Corpus is empty.")

    texts = [chunk.text for chunk in chunks]

    start = perf_counter()

    embedder = BGEEmbedder(
        device=args.device,
    )

    synchronize(args.device)

    load_seconds = perf_counter() - start

    # Warm-up is excluded from measured inference.
    embedder.embed_documents(
        texts[: args.batch_size],
        batch_size=args.batch_size,
    )

    synchronize(args.device)

    if args.device == "cuda":
        torch.cuda.reset_peak_memory_stats()

    durations: list[float] = []
    vectors: np.ndarray | None = None

    for repeat in range(args.repeats):
        synchronize(args.device)
        start = perf_counter()

        vectors = embedder.embed_documents(
            texts,
            batch_size=args.batch_size,
        )

        synchronize(args.device)

        elapsed = perf_counter() - start

        durations.append(elapsed)

        print(f"Run {repeat + 1}: {elapsed:.3f}s | {len(texts) / elapsed:.2f} chunks/s")

    if vectors is None:
        raise RuntimeError("No embeddings generated.")

    median_seconds = statistics.median(durations)

    norms = np.linalg.norm(vectors, axis=1)

    result = {
        "model_id": MODEL_ID,
        "model_revision": MODEL_REVISION,
        "corpus_sha256": file_sha256(args.corpus),
        "device": args.device,
        "device_name": (torch.cuda.get_device_name(0) if args.device == "cuda" else "CPU"),
        "torch_version": str(torch.__version__),
        "cpu_threads": torch.get_num_threads(),
        "batch_size": args.batch_size,
        "repeats": args.repeats,
        "chunks": len(chunks),
        "embedding_shape": list(vectors.shape),
        "embedding_dtype": str(vectors.dtype),
        "model_load_seconds": round(load_seconds, 4),
        "run_seconds": [round(duration, 4) for duration in durations],
        "median_seconds": round(median_seconds, 4),
        "chunks_per_second": round(
            len(chunks) / median_seconds,
            4,
        ),
        "vector_bytes": vectors.nbytes,
        "minimum_norm": float(norms.min()),
        "maximum_norm": float(norms.max()),
        "all_finite": bool(np.isfinite(vectors).all()),
        "peak_cuda_allocated_mib": (
            round(
                torch.cuda.max_memory_allocated() / 1024**2,
                2,
            )
            if args.device == "cuda"
            else None
        ),
    }

    args.output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    stem = f"{args.device}-batch-{args.batch_size}"

    vector_path = args.output_dir / f"{stem}.npy"
    result_path = args.output_dir / f"{stem}.json"
    ids_path = args.output_dir / f"{stem}-ids.json"

    np.save(
        vector_path,
        vectors,
        allow_pickle=False,
    )

    ids_path.write_text(
        json.dumps(
            [chunk.chunk_id for chunk in chunks],
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    result["vector_sha256"] = file_sha256(vector_path)
    result["ids_sha256"] = file_sha256(ids_path)

    result_path.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    print("\nBenchmark results:")
    print(json.dumps(result, indent=2))

    print("\nVectors:", vector_path)
    print("Chunk IDs:", ids_path)
    print("Report:", result_path)


if __name__ == "__main__":
    main()
