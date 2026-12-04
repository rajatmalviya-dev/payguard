"""Page-aware recursive chunking with deterministic identifiers."""

import hashlib
import json

from langchain_text_splitters import RecursiveCharacterTextSplitter
from pydantic import BaseModel, ConfigDict, Field, model_validator

from payguard.schemas import DocumentChunk, DocumentPage


class ChunkingConfig(BaseModel):
    """Validated chunking parameters."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    chunk_size: int = Field(default=1000, gt=0)
    chunk_overlap: int = Field(default=150, ge=0)

    @model_validator(mode="after")
    def validate_overlap(self) -> "ChunkingConfig":
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("Chunk overlap must be smaller than chunk size.")

        return self


def create_chunk_id(
    page: DocumentPage,
    chunk_index: int,
    text: str,
) -> str:
    """Generate a stable identifier from provenance and chunk content."""
    identity = {
        "document_id": page.metadata.document_id,
        "version": page.metadata.version,
        "sha256": page.metadata.sha256,
        "page_number": page.page_number,
        "section": page.section,
        "chunk_index": chunk_index,
        "text": text,
    }

    serialized = json.dumps(
        identity,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    )

    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def chunk_pages(
    pages: list[DocumentPage],
    config: ChunkingConfig,
) -> list[DocumentChunk]:
    """Split individual pages or sections without crossing boundaries."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.chunk_size,
        chunk_overlap=config.chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
        keep_separator=True,
        strip_whitespace=True,
    )

    chunks: list[DocumentChunk] = []

    for page in pages:
        passages = splitter.split_text(page.text)

        for chunk_index, passage in enumerate(passages):
            passage = passage.strip()

            if not passage:
                continue

            chunks.append(
                DocumentChunk(
                    chunk_id=create_chunk_id(
                        page,
                        chunk_index,
                        passage,
                    ),
                    metadata=page.metadata,
                    page_number=page.page_number,
                    section=page.section,
                    chunk_index=chunk_index,
                    text=passage,
                )
            )

    return chunks
