import hashlib
from pathlib import Path

import pytest
from pypdf import PdfWriter

from payguard.ingestion import (
    file_sha256,
    load_dispute_policy,
    load_pci_pdf,
)


def test_file_sha256(tmp_path: Path) -> None:
    path = tmp_path / "example.txt"
    path.write_bytes(b"example")

    assert file_sha256(path) == hashlib.sha256(b"example").hexdigest()


def test_markdown_section_ingestion(tmp_path: Path) -> None:
    path = tmp_path / "policy.md"

    path.write_text(
        "# Test Policy\n\n"
        "## DSP-001: Intake\n\n"
        "Every dispute requires an identifier.\n\n"
        "## DSP-002: Review\n\n"
        "Human approval is required.\n",
        encoding="utf-8",
    )

    sections = load_dispute_policy(path)

    assert len(sections) == 2
    assert sections[0].section == "DSP-001: Intake"
    assert sections[1].section == "DSP-002: Review"
    assert sections[0].page_number is None
    assert sections[0].metadata.synthetic is True
    assert sections[0].metadata.sha256 == file_sha256(path)
    assert "Every dispute" in sections[0].text


def test_empty_markdown_rejected(tmp_path: Path) -> None:
    path = tmp_path / "empty.md"
    path.write_text("# Empty policy", encoding="utf-8")

    with pytest.raises(ValueError, match="No usable sections"):
        load_dispute_policy(path)


def test_missing_markdown_rejected(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_dispute_policy(tmp_path / "missing.md")


def test_missing_pdf_rejected(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_pci_pdf(tmp_path / "missing.pdf")


def test_blank_pdf_rejected(tmp_path: Path) -> None:
    path = tmp_path / "blank.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    writer.write(path)

    with pytest.raises(ValueError, match="No usable text"):
        load_pci_pdf(path)


def test_encrypted_pdf_rejected(tmp_path: Path) -> None:
    path = tmp_path / "encrypted.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    writer.encrypt("test-password")
    writer.write(path)

    with pytest.raises(ValueError, match="Encrypted PDFs"):
        load_pci_pdf(path)
