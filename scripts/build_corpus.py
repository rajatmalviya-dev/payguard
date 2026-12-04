"""Build a reproducible local document corpus for retrieval."""

import argparse
import json
import statistics
from collections import Counter
from importlib.metadata import version
from pathlib import Path

from payguard.chunking import ChunkingConfig, chunk_pages
from payguard.ingestion import (
    file_sha256,
    load_dispute_policy,
    load_pci_pdf,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the PayGuard document corpus.")

    parser.add_argument(
        "--pdf",
        type=Path,
        default=Path("data/raw/pci-dss-v4.0.1.pdf"),
    )

    parser.add_argument(
        "--policy",
        type=Path,
        default=Path("data/synthetic/payment-dispute-policy-v1.md"),
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/processed"),
    )

    parser.add_argument("--chunk-size", type=int, default=1000)
    parser.add_argument("--chunk-overlap", type=int, default=150)

    args = parser.parse_args()

    config = ChunkingConfig(
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
    )

    pdf_pages = load_pci_pdf(args.pdf)
    policy_sections = load_dispute_policy(args.policy)

    pages = pdf_pages + policy_sections
    chunks = chunk_pages(pages, config)

    if not chunks:
        raise ValueError("Corpus contains no chunks.")

    chunk_ids = {chunk.chunk_id for chunk in chunks}

    if len(chunk_ids) != len(chunks):
        raise ValueError("Duplicate chunk identifiers detected.")

    lengths = [len(chunk.text) for chunk in chunks]

    if max(lengths) > config.chunk_size:
        raise ValueError("Chunk size limit exceeded.")

    args.output_dir.mkdir(parents=True, exist_ok=True)

    corpus_path = args.output_dir / "chunks.jsonl"

    with corpus_path.open("w", encoding="utf-8", newline="\n") as handle:
        for chunk in chunks:
            handle.write(chunk.model_dump_json() + "\n")

    document_counts = Counter(chunk.metadata.document_id for chunk in chunks)

    documents = {page.metadata.document_id: page.metadata.model_dump() for page in pages}

    manifest = {
        "schema_version": 1,
        "chunking": config.model_dump(),
        "dependencies": {
            "pypdf": version("pypdf"),
            "langchain-text-splitters": version("langchain-text-splitters"),
        },
        "documents": documents,
        "pdf_pages_retained": len(pdf_pages),
        "policy_sections_retained": len(policy_sections),
        "cleaned_characters": sum(len(page.text) for page in pages),
        "total_chunks": len(chunks),
        "unique_chunk_ids": len(chunk_ids),
        "chunks_per_document": dict(document_counts),
        "chunk_length_characters": {
            "min": min(lengths),
            "max": max(lengths),
            "mean": round(statistics.mean(lengths), 2),
            "median": statistics.median(lengths),
        },
        "corpus_sha256": file_sha256(corpus_path),
    }

    manifest_path = args.output_dir / "corpus-manifest.json"

    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    print(json.dumps(manifest, indent=2))
    print(f"\nCorpus: {corpus_path}")
    print(f"Manifest: {manifest_path}")


if __name__ == "__main__":
    main()
