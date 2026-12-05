"""Conservative text normalization and PCI DSS boilerplate removal."""

import re
import unicodedata

PCI_TITLE = re.compile(
    r"Payment Card Industry Data Security Standard:\s*"
    r"Requirements and Testing Procedures,\s*"
    r"v4\.0\.1\s+June\s+2024",
    re.IGNORECASE,
)

PCI_FOOTER = re.compile(
    r"©\s*2006\s*[-\u2013]\s*2024\s+"
    r"PCI Security Standards Council,\s*LLC\.\s*"
    r"All Rights Reserved\.\s*"
    r"Page\s+(?:\d+|[ivxlcdm]+)"
    r"(?:\s+of\s+\d+)?",
    re.IGNORECASE,
)

CONTINUATION_MARKER = re.compile(
    r"\(continued(?: on next page)?\)",
    re.IGNORECASE,
)

TOC_DOT_LEADERS = re.compile(r"\s*\.{5,}\s*(?=\d+\s*$)")

PCI_CONTENTS_PAGES = frozenset({3, 4})


def normalize_text(text: str) -> str:
    """Normalize Unicode and whitespace while preserving line boundaries."""
    text = unicodedata.normalize("NFC", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    lines = [re.sub(r"[^\S\n]+", " ", line).strip() for line in text.split("\n")]

    normalized = "\n".join(lines)
    normalized = re.sub(r"\n{3,}", "\n\n", normalized)

    return normalized.strip()


def clean_pci_text(
    text: str,
    *,
    page_number: int | None = None,
) -> str:
    """Remove known PCI DSS v4.0.1 formatting artifacts."""
    normalized = normalize_text(text)

    lines: list[str] = []

    for line in normalized.split("\n"):
        if (
            PCI_TITLE.fullmatch(line)
            or PCI_FOOTER.fullmatch(line)
            or CONTINUATION_MARKER.fullmatch(line)
        ):
            continue

        if page_number in PCI_CONTENTS_PAGES:
            line = TOC_DOT_LEADERS.sub(" - ", line)

        lines.append(line)

    return normalize_text("\n".join(lines))
