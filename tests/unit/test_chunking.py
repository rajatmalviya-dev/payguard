import pytest
from pydantic import ValidationError

from payguard.chunking import ChunkingConfig, chunk_pages
from payguard.schemas import DocumentMetadata, DocumentPage


@pytest.fixture
def page() -> DocumentPage:
    metadata = DocumentMetadata(
        document_id="test-policy",
        title="Test Policy",
        version="1.0",
        domain="payments",
        source="test.pdf",
        source_type="pdf",
        sha256="a" * 64,
    )

    return DocumentPage(
        metadata=metadata,
        page_number=10,
        text="Every dispute requires supporting evidence. " * 100,
    )


def test_chunk_size_limit(page: DocumentPage) -> None:
    config = ChunkingConfig(
        chunk_size=200,
        chunk_overlap=30,
    )

    chunks = chunk_pages([page], config)

    assert len(chunks) > 1
    assert all(0 < len(chunk.text) <= 200 for chunk in chunks)


def test_preserve_provenance(page: DocumentPage) -> None:
    chunks = chunk_pages([page], ChunkingConfig())

    assert all(chunk.metadata == page.metadata for chunk in chunks)
    assert all(chunk.page_number == 10 for chunk in chunks)


def test_deterministic_chunk_ids(page: DocumentPage) -> None:
    config = ChunkingConfig()

    first = chunk_pages([page], config)
    second = chunk_pages([page], config)

    assert first == second


def test_unique_chunk_ids(page: DocumentPage) -> None:
    chunks = chunk_pages([page], ChunkingConfig())

    assert len({chunk.chunk_id for chunk in chunks}) == len(chunks)


def test_page_boundaries_preserved(page: DocumentPage) -> None:
    first = page.model_copy(update={"page_number": 1, "text": "FIRST PAGE"})

    second = page.model_copy(update={"page_number": 2, "text": "SECOND PAGE"})

    chunks = chunk_pages(
        [first, second],
        ChunkingConfig(),
    )

    assert len(chunks) == 2
    assert chunks[0].text == "FIRST PAGE"
    assert chunks[1].text == "SECOND PAGE"
    assert chunks[0].page_number == 1
    assert chunks[1].page_number == 2


def test_document_revision_changes_chunk_id(
    page: DocumentPage,
) -> None:
    revised_metadata = page.metadata.model_copy(update={"version": "2.0", "sha256": "b" * 64})

    revised_page = page.model_copy(update={"metadata": revised_metadata})

    config = ChunkingConfig()

    original = chunk_pages([page], config)
    revised = chunk_pages([revised_page], config)

    assert original[0].chunk_id != revised[0].chunk_id


def test_invalid_overlap() -> None:
    with pytest.raises(ValidationError):
        ChunkingConfig(
            chunk_size=100,
            chunk_overlap=100,
        )


def test_empty_page_collection() -> None:
    assert chunk_pages([], ChunkingConfig()) == []


def test_sequential_chunk_indices(page: DocumentPage) -> None:
    chunks = chunk_pages([page], ChunkingConfig())

    assert [chunk.chunk_index for chunk in chunks] == list(range(len(chunks)))
