"""Typed contracts for document ingestion and retrieval."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class DocumentMetadata(BaseModel):
    """Identity and provenance of a source document."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    document_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    version: str = Field(min_length=1)
    domain: str = Field(min_length=1)
    source: str = Field(min_length=1)
    source_type: Literal["pdf", "markdown"]
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    synthetic: bool = False


class DocumentPage(BaseModel):
    """A page or logical section extracted from a document."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    metadata: DocumentMetadata
    page_number: int | None = Field(default=None, ge=1)
    section: str | None = None
    text: str = Field(min_length=1)


class DocumentChunk(BaseModel):
    """A searchable passage with source provenance."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    chunk_id: str = Field(pattern=r"^[a-f0-9]{64}$")
    metadata: DocumentMetadata
    page_number: int | None = Field(default=None, ge=1)
    section: str | None = None
    chunk_index: int = Field(ge=0)
    text: str = Field(min_length=1)
