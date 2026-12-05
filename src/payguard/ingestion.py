"""Load source documents with deterministic provenance."""

import hashlib
import re
from pathlib import Path

from pypdf import PdfReader

from payguard.cleaning import clean_pci_text, normalize_text
from payguard.schemas import DocumentMetadata, DocumentPage


def file_sha256(path: Path) -> str:
    """Calculate a file fingerprint without loading it entirely into memory."""
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def load_pci_pdf(path: Path) -> list[DocumentPage]:
    """Extract and clean pages from the PCI DSS v4.0.1 PDF."""
    if not path.is_file():
        raise FileNotFoundError(path)

    metadata = DocumentMetadata(
        document_id="pci-dss",
        title="Payment Card Industry Data Security Standard",
        version="4.0.1",
        domain="payments",
        source="https://www.pcisecuritystandards.org/document_library/",
        source_type="pdf",
        sha256=file_sha256(path),
        synthetic=False,
    )

    reader = PdfReader(path)

    if reader.is_encrypted:
        raise ValueError("Encrypted PDFs are not supported.")

    pages: list[DocumentPage] = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = clean_pci_text(
            page.extract_text() or "",
            page_number=page_number,
        )

        if not text:
            continue

        pages.append(
            DocumentPage(
                metadata=metadata,
                page_number=page_number,
                text=text,
            )
        )

    if not pages:
        raise ValueError("No usable text extracted from PDF.")

    return pages


def load_dispute_policy(path: Path) -> list[DocumentPage]:
    """Load the synthetic dispute policy as logical sections."""
    if not path.is_file():
        raise FileNotFoundError(path)

    metadata = DocumentMetadata(
        document_id="payment-dispute-policy",
        title="PayGuard Synthetic Payment Dispute Policy",
        version="1.0",
        domain="payments",
        source="data/synthetic/payment-dispute-policy-v1.md",
        source_type="markdown",
        sha256=file_sha256(path),
        synthetic=True,
    )

    text = path.read_text(encoding="utf-8")

    sections = re.split(
        r"(?m)^##\s+",
        text,
    )

    pages: list[DocumentPage] = []

    for section in sections[1:]:
        heading, _, body = section.partition("\n")

        heading = heading.strip()
        body = normalize_text(body)

        if not heading or not body:
            continue

        pages.append(
            DocumentPage(
                metadata=metadata,
                section=heading,
                text=f"{heading}\n\n{body}",
            )
        )

    if not pages:
        raise ValueError("No usable sections extracted from policy.")

    return pages
