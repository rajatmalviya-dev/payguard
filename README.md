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

## Embedding inference baseline

PayGuard uses a pinned BGE-small-en-v1.5 embedding model with local Hugging Face Transformers inference.

- 33.36 million model parameters.
- 384-dimensional, L2-normalized float32 embeddings.
- Explicit CPU and CUDA execution.
- Strict token-budget validation without silent truncation.
- Separate document and query encoding methods.
- 996 validated document chunks.
- Zero oversized chunks.
- Byte-for-byte reproducible corpus and manifest.
- Independently validated CPU-only and GPU environments.
- 82 automated tests and 93% combined branch-aware coverage.

### Measured local performance

| Metric | Result |
|---|---:|
| Full-corpus CPU embedding | 68.01 seconds median |
| Full-corpus GPU embedding | 4.80 seconds median |
| GPU acceleration | 14.17x |
| GPU embedding throughput | 207.50 chunks/second |
| Peak CUDA allocated memory | 302.77 MiB |
| Single-query CPU embedding median | 25.65 ms |
| Single-query CPU embedding P95 | 31.76 ms |
| Minimum CPU/GPU paired cosine similarity | 0.9999999 |

Measurements were obtained on an AMD Ryzen 5 7235HS and NVIDIA RTX 3050 Laptop GPU under WSL2.

These are local embedding benchmarks, not end-to-end RAG or cloud deployment performance measurements.

### Local model setup

CPU environment:

```bash
uv sync --locked --extra cpu
```

GPU environment:

```bash
uv sync --locked --extra gpu
```

Download the pinned model:

```bash
uv run --no-sync python scripts/download_embedding_model.py
```

Run model integration tests:

```bash
HF_HUB_OFFLINE=1 uv run --no-sync pytest \
    tests/integration/test_embeddings.py -v
```

See [Embedding baseline](docs/embedding-baseline.md) for benchmark methodology, numerical validation, reproducibility, dependency security and limitations.

## Status

Under active development.

This is an independent portfolio project using public or synthetic
financial policy information. It is not affiliated with any financial
institution and does not provide authoritative compliance advice.