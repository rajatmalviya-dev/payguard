import pytest
from pydantic import ValidationError

from payguard.schemas import (
    DocumentChunk,
    DocumentMetadata,
    DocumentPage,
)


@pytest.fixture
def metadata() -> DocumentMetadata:
    return DocumentMetadata(
        document_id="test-policy",
        title="Test Policy",
        version="1.0",
        domain="payments",
        source="test-policy.pdf",
        source_type="pdf",
        sha256="a" * 64,
    )


def test_valid_metadata(metadata: DocumentMetadata) -> None:
    assert metadata.document_id == "test-policy"
    assert metadata.synthetic is False


def test_invalid_document_hash(metadata: DocumentMetadata) -> None:
    data = metadata.model_dump()
    data["sha256"] = "invalid"

    with pytest.raises(ValidationError):
        DocumentMetadata.model_validate(data)


def test_unknown_metadata_field(metadata: DocumentMetadata) -> None:
    data = metadata.model_dump()
    data["unexpected"] = True

    with pytest.raises(ValidationError):
        DocumentMetadata.model_validate(data)


def test_metadata_is_frozen(metadata: DocumentMetadata) -> None:
    with pytest.raises(ValidationError):
        metadata.version = "2.0"


def test_valid_page(metadata: DocumentMetadata) -> None:
    page = DocumentPage(
        metadata=metadata,
        page_number=1,
        text="Example policy requirement.",
    )

    assert page.page_number == 1


def test_invalid_page_number(metadata: DocumentMetadata) -> None:
    with pytest.raises(ValidationError):
        DocumentPage(
            metadata=metadata,
            page_number=0,
            text="Example text.",
        )


def test_empty_page_rejected(metadata: DocumentMetadata) -> None:
    with pytest.raises(ValidationError):
        DocumentPage(
            metadata=metadata,
            page_number=1,
            text="",
        )


def test_chunk_serialization(metadata: DocumentMetadata) -> None:
    chunk = DocumentChunk(
        chunk_id="b" * 64,
        metadata=metadata,
        page_number=1,
        chunk_index=0,
        text="Example policy requirement.",
    )

    restored = DocumentChunk.model_validate_json(chunk.model_dump_json())

    assert restored == chunk


def test_invalid_chunk_index(metadata: DocumentMetadata) -> None:
    with pytest.raises(ValidationError):
        DocumentChunk(
            chunk_id="b" * 64,
            metadata=metadata,
            chunk_index=-1,
            text="Example text.",
        )


def test_logical_section_without_page(
    metadata: DocumentMetadata,
) -> None:
    markdown_metadata = DocumentMetadata.model_validate(
        {
            **metadata.model_dump(),
            "source_type": "markdown",
            "synthetic": True,
        }
    )

    page = DocumentPage(
        metadata=markdown_metadata,
        section="DSP-001",
        text="Every dispute requires an identifier.",
    )

    assert page.page_number is None
    assert page.section == "DSP-001"
    assert page.metadata.synthetic is True
