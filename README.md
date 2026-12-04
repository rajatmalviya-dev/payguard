# PayGuard

Governed retrieval-augmented generation (RAG) for financial policy intelligence.

## Objective

Build and evaluate a reliable AI system that answers financial policy
questions using verifiable document evidence, explicit citations and
controlled abstention when evidence is insufficient.

## Planned capabilities

- Reproducible document ingestion and chunking.
- Dense embeddings and vector search.
- Lexical and hybrid retrieval.
- Cross-encoder reranking.
- LLM-based grounded answer generation.
- Retrieval and generation evaluation.
- Citation validation and prompt injection resistance.
- FastAPI, observability and containerized deployment.

## Engineering principles

- Evidence-driven experimentation.
- Reproducible dependencies and model configurations.
- Typed interfaces and automated testing.
- Security and governance by design.
- Separation of retrieval, generation and application logic.
- Human review for consequential financial decisions.

## Development setup

Requires Python 3.12.16 and uv.

    uv sync --locked
    uv run --no-sync ruff check .
    uv run --no-sync ruff format --check .
    uv run --no-sync pyright
    uv run --no-sync pytest


## Document ingestion baseline

The ingestion pipeline processes PCI DSS v4.0.1 and a
fictional payment dispute policy.

The initial corpus contains 1,010 deterministic chunks
with source, version, domain, page or section metadata.

Two independent local builds produced identical corpus
and manifest files.

The ingestion milestone passed 39 automated tests with
94% branch-aware test coverage.

See [ingestion baseline](docs/ingestion-baseline.md)
for measured results and known limitations.

### Build the local corpus

Obtain the PCI DSS v4.0.1 PDF from the official source
subject to applicable usage terms and place it at:

    data/raw/pci-dss-v4.0.1.pdf

Run:

    uv run --no-sync python scripts/build_corpus.py

Generated corpus files are written to `data/processed/`
and are excluded from version control.

## Status

Under active development.

This is an independent portfolio project using public or synthetic
financial policy information. It is not affiliated with any financial
institution and does not provide authoritative compliance advice.