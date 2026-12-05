# Embedding and Dense Retrieval Baseline

## Objective

Establish a reproducible, local embedding pipeline for financial policy retrieval, with explicit input validation, pinned model identity and measured CPU/GPU performance.

## Model configuration

- Model: BAAI/bge-small-en-v1.5
- Revision: `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`
- Reported model license: MIT
- Architecture: BERT
- Parameters: 33,360,000
- Transformer layers: 12
- Attention heads: 12
- Embedding dimension: 384
- Maximum sequence length: 512 tokens
- Pooling: CLS
- Normalization: L2
- Precision: float32
- Parameter memory: 127.26 MiB
- Model weights: Safetensors
- Remote model code: disabled
- Default inference mode: local cached files

Query inputs receive the BGE retrieval instruction. Document passages are embedded without the query instruction.

## Corpus preprocessing improvement

The original corpus contained 1,010 chunks, including five chunks exceeding the model's token budget.

Investigation identified decorative dot leaders in table-of-contents pages as the cause of excessive tokenization.

Targeted preprocessing changes:

- Normalize dot leaders on physical PDF pages 3 and 4.
- Remove known copyright footers containing Roman numeral page labels.
- Remove standalone continuation markers.
- Preserve substantive policy text and page provenance.

| Metric | Original | Revised |
|---|---:|---:|
| PDF pages retained | 397 | 397 |
| Synthetic policy sections | 11 | 11 |
| Total chunks | 1,010 | 996 |
| Cleaned characters | 726,990 | 721,200 |
| Maximum token length | 802 | 327 |
| Oversized chunks | 5 | 0 |

Source document fingerprints and chunking parameters remain unchanged.

Revised corpus SHA-256:

`1af900a51c5140e2442e021897e989f3018faedc89155f2a4626e26c93b29b99`

The original corpus is retained locally for experimental comparison.

## Benchmark methodology

- Hardware: AMD Ryzen 5 7235HS and NVIDIA RTX 3050 Laptop GPU, 6GB VRAM
- Environment: Ubuntu under WSL2
- PyTorch: 2.15.0+cu132
- Transformers: 5.26.0
- NumPy: 2.5.5
- CPU threads: 4
- Batch size: 32
- Corpus: 996 chunks
- Warm-up: one batch, excluded from measured inference
- Measured repetitions: three per device
- Reported aggregate: median wall-clock duration
- CUDA synchronization: explicit

Inference timing includes tokenization, validation, padding, transformer execution, normalization and output transfer.

## Measured performance

| Metric | CPU | GPU |
|---|---:|---:|
| Cached model load (s) | 1.8445 | 2.4293 |
| Run 1 (s) | 68.0074 | 4.8472 |
| Run 2 (s) | 67.9115 | 4.7499 |
| Run 3 (s) | 82.5681 | 4.8000 |
| Median inference (s) | 68.0074 | 4.8000 |
| Chunks per second | 14.6455 | 207.5021 |
| Peak CUDA allocated memory (MiB) | N/A | 302.77 |

GPU inference achieved approximately 14.17x speedup and a 92.94% reduction in full-corpus processing time.

Both devices generated 996 vectors of 384 dimensions, with a raw float32 array size of 1,529,856 bytes.

## Numerical agreement

- Maximum absolute CPU/GPU difference: 4.172325e-07
- Mean absolute difference: 3.387437e-08
- Minimum paired cosine similarity: 0.9999999
- Mean paired cosine similarity: 1.0 at reported precision
- NumPy allclose: passed
- Chunk ordering: identical
- All vector values finite: true

The numerical agreement supports GPU-based document indexing and CPU-based query embedding, subject to retrieval ranking validation.

## Automated validation

- Unit tests: 75 passed
- Real-model integration tests: 7 passed
- Combined tests: 82 passed
- Combined branch-aware coverage: 93%
- Embedding engine combined coverage: 85%
- Ruff lint and formatting: passed
- Pyright: zero errors and warnings

## Limitations

- Benchmark results are specific to the tested local hardware and software environment.
- The CPU benchmark used the CUDA-enabled PyTorch distribution with CPU execution.
- Peak CUDA allocated memory does not represent total GPU memory consumption.
- CPU runtime variation was observed but its cause was not established.
- Batch throughput does not establish interactive query latency.
- Semantic smoke tests do not establish corpus-wide retrieval accuracy.
- PDF table structure and cross-page relationships are not explicitly preserved.
- Model revision pinning does not establish full cryptographic model artifact verification.
- Vector database indexing, retrieval ranking evaluation and cloud deployment remain pending.

## Governance

All corpus embedding inference is performed locally.

The PCI DSS source document and derived corpus and vector artifacts are excluded from version control. External processing and redistribution permissions have not been established.

The synthetic payment dispute policy is fictional and is not an official payment processor policy.

Model reference: https://huggingface.co/BAAI/bge-small-en-v1.5

PCI DSS publisher: PCI Security Standards Council, LLC. Copyright 2006–2024. All rights reserved.

## Reproducibility validation

The revised 996-chunk corpus was independently rebuilt using the same source documents, dependency versions and chunking configuration.

Both the corpus JSONL file and its manifest were verified byte-for-byte identical using `cmp`.

The SHA-256 fingerprint of both corpus builds was:

`1af900a51c5140e2442e021897e989f3018faedc89155f2a4626e26c93b29b99`

This fingerprint also matches the corpus fingerprint recorded in the CPU and GPU embedding benchmark reports.

The existing embedding artifacts therefore remain associated with the reproducible revised corpus.

## CPU-only environment validation

The project supports mutually exclusive CPU and GPU dependency configurations through UV optional dependencies and a shared lockfile.

The CPU-only environment was independently validated using the following command:

```bash
uv sync --locked --extra cpu
```

### Runtime verification

| Property | Result |
|---|---|
| PyTorch version | 2.15.0+cpu |
| CUDA runtime | None |
| CUDA available | False |
| CPU-only environment verification | Passed |
| Dependency lockfile | 119 resolved packages |
| Pyright errors | 0 |
| Pyright warnings | 0 |

### Automated tests

| Test category | Result |
|---|---|
| Real-model integration tests | 7 passed |
| Integration test duration | 6.34 seconds |
| Unit tests | 75 passed |
| Unit test duration with coverage | 22.16 seconds |
| Unit-only branch-aware coverage | 79% |
| Embedding engine unit-only coverage | 25% |

The lower unit-only coverage is expected because real-model inference paths are exercised by integration tests.

The previously measured combined unit and integration coverage was 93%, including 85% coverage of the embedding engine.

All real-model integration tests passed using the CPU-only PyTorch distribution, confirming that embedding inference does not require CUDA libraries or GPU hardware.

## Dependency security validation

Dependency vulnerability audits were performed independently in both the GPU and CPU environments using:

```bash
uv run --no-sync pip-audit --skip-editable
```

### Audit results

| Audit scope | Result |
|---|---|
| GPU environment audited dependencies | No known vulnerabilities found |
| CPU environment audited dependencies | No known vulnerabilities found |
| CUDA-specific PyTorch 2.15.0+cu132 | Skipped by pip-audit |
| CPU-specific PyTorch 2.15.0+cpu | Skipped by pip-audit |
| Upstream PyTorch 2.15.0 vulnerability lookup | No known vulnerabilities found |
| Editable PayGuard package | Excluded |

The platform-specific PyTorch distributions were skipped because their exact versions could not be located through the standard PyPI index.

A separate vulnerability lookup was performed for the upstream PyTorch version:

```bash
printf 'torch==2.15.0\n' > outputs/torch-audit-requirements.txt

uv run --no-sync pip-audit \
    --no-deps \
    --disable-pip \
    -r outputs/torch-audit-requirements.txt
```

The upstream lookup reported no known vulnerabilities.

The lookup also produced advisory warnings recommending fully hashed dependency requirements. These warnings did not prevent the vulnerability lookup from completing.

### Security limitations

The upstream PyTorch vulnerability lookup is supplementary evidence and does not constitute comprehensive security verification of the platform-specific PyTorch wheels or their native libraries.

The audits establish that no known vulnerabilities were reported for the successfully audited packages at the time of testing.

They do not guarantee the absence of vulnerabilities.

Native libraries, operating system packages, container images and model artifact integrity require additional security validation before production deployment.

## Single-query CPU latency benchmark

### Objective

Evaluate whether CPU-only embedding inference is suitable as an initial approach for interactive query processing.

### Methodology

- Processor: AMD Ryzen 5 7235HS
- Environment: Ubuntu under WSL2
- PyTorch distribution: 2.15.0+cpu
- CPU threads: 4
- Model: pinned BGE-small-en-v1.5
- Precision: float32
- Query instruction: enabled
- Distinct synthetic queries: 5
- Warm-up: one inference per query
- Measured repetitions: 10 per query
- Total measured operations: 50
- Input batch size: 1
- Execution: sequential
- Timing: wall-clock duration using `perf_counter`
- Model initialization: excluded

The measured operation includes query instruction preparation, tokenization, token-budget validation, transformer inference, CLS pooling, L2 normalization and numerical output validation.

### Measured results

| Metric | Latency (ms) |
|---|---:|
| Minimum | 19.335 |
| Mean | 25.986 |
| Median | 25.653 |
| P95 | 31.763 |
| Maximum | 36.482 |

### Interpretation

The median single-query embedding latency was approximately 25.65 milliseconds, with a P95 latency of approximately 31.76 milliseconds.

These measurements support CPU-based query embedding as the initial serving architecture.

The results complement the earlier full-corpus GPU benchmark, which demonstrated approximately 14.17x acceleration for offline document embedding.

### Benchmark limitations

- Only five distinct synthetic queries were evaluated.
- The benchmark measured 50 sequential operations.
- Concurrent request performance was not evaluated.
- Model initialization and cold-start latency were excluded.
- Vector database search, reranking and LLM generation were excluded.
- Results are specific to the tested local hardware.
- Azure-hosted inference performance remains unverified.
- The measured P95 is an initial estimate based on a small sample, not a production service-level guarantee.

## Architecture decision

The initial PayGuard retrieval architecture separates offline indexing from online query processing.

| Workload | Selected approach |
|---|---|
| Initial document embedding | Local GPU |
| Document reindexing | Local GPU initially |
| Embedding precision | Float32 |
| Persistent vector storage | Qdrant |
| Online query embedding | CPU |
| Similarity metric | Cosine similarity |
| Cloud inference | CPU-first, subject to deployment validation |

This approach is supported by measured local CPU/GPU throughput, numerical agreement and single-query CPU latency.

GPU-generated document embeddings and CPU-generated query embeddings use the same pinned model, tokenizer, pooling and normalization configuration.

Retrieval ranking consistency and end-to-end response performance will be evaluated in subsequent milestones.

## Development environment restoration

After completing CPU-only validation, the GPU development environment was restored using:

```bash
uv sync --locked --extra gpu
```

Runtime verification confirmed:

- PyTorch version: 2.15.0+cu132
- CUDA available: True
- GPU development environment restoration: Passed

Both CPU-only and GPU dependency configurations have now been validated locally.

GitHub Actions verification of the updated CPU-only CI configuration remains pending until the embedding milestone is committed and pushed.