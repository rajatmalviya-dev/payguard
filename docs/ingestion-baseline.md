
# Document Ingestion Baseline

## Corpus

- PCI DSS v4.0.1: 397 PDF pages.
- Synthetic payment dispute policy v1.0: 11 sections.
- Original PCI DSS PDF size: 4,458,346 bytes.
- Raw PDF extracted characters: 811,340.
- Combined cleaned corpus characters: 726,990.

## Implementation

- PDF parser: pypdf 7.2.0.
- Text splitter: langchain-text-splitters 1.2.0.
- Strategy: page-aware recursive character splitting.
- Maximum chunk size: 1,000 characters.
- Target overlap: 150 characters.
- Deterministic SHA-256 chunk identifiers.
- Pydantic-validated document contracts.
- JSONL corpus with a reproducibility manifest.

## Measured results

| Metric | Result |
|---|---:|
| Total chunks | 1,010 |
| PCI DSS chunks | 999 |
| Synthetic policy chunks | 11 |
| Unique chunk identifiers | 1,010 |
| Minimum chunk length | 11 |
| Maximum chunk length | 1,000 |
| Mean chunk length | 789.03 |
| Median chunk length | 953 |
| Corpus build wall time | 10.740 seconds |
| Automated tests passed | 39 |
| Branch-aware test coverage | 94% |

## Reproducibility

Two independent local builds produced byte-for-byte
identical corpus and manifest files.

Corpus SHA-256:

    508a1e1b110ee1115742f4d23f87e6555ab85f131765e1fc5e15593ae8760f94

## Known limitations

- PDF table relationships are not explicitly preserved.
- PDF requirement-level metadata is not yet extracted.
- Chunk sizing is character-based rather than token-based.
- Some chunks are unusually short.
- Cross-page context is not preserved.
- Loaders are specific to the selected documents.
- Retrieval quality has not yet been evaluated.
- Positive PDF ingestion requires an automated synthetic fixture.

## Governance

The synthetic dispute policy is fictional.

PCI DSS is published by the PCI Security Standards Council.
The original source and derived corpus remain local and are
excluded from version control.

Source:
https://www.pcisecuritystandards.org/document_library/

External processing and redistribution permissions have
not yet been established.

This project does not provide authoritative compliance advice.
