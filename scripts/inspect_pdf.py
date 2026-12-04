"""Inspect PDF extraction quality before designing the ingestion pipeline."""

import argparse
import hashlib
import json
from pathlib import Path

from pypdf import PdfReader


def inspect_pdf(path: Path) -> dict:
    """Collect basic extraction diagnostics for a local PDF."""
    if not path.is_file():
        raise FileNotFoundError(f"PDF not found: {path}")

    reader = PdfReader(path)

    if reader.is_encrypted:
        raise ValueError("Encrypted PDFs are not supported.")

    page_stats = []
    empty_pages = []
    total_characters = 0

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = text.strip()

        character_count = len(text)
        word_count = len(text.split())

        total_characters += character_count

        if not text:
            empty_pages.append(page_number)

        page_stats.append(
            {
                "page_number": page_number,
                "characters": character_count,
                "words": word_count,
            }
        )

    page_count = len(reader.pages)

    return {
        "filename": path.name,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "file_size_bytes": path.stat().st_size,
        "page_count": page_count,
        "total_characters": total_characters,
        "average_characters_per_page": (
            round(total_characters / page_count, 2) if page_count else 0
        ),
        "empty_pages": empty_pages,
        "page_stats": page_stats,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect PDF text extraction.")
    parser.add_argument("pdf", type=Path)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("outputs/inspection/pdf-report.json"),
    )
    args = parser.parse_args()

    report = inspect_pdf(args.pdf)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2) + "\n",
        encoding="utf-8",
    )

    summary = {key: value for key, value in report.items() if key != "page_stats"}

    print(json.dumps(summary, indent=2))
    print(f"\nFull report: {args.output}")


if __name__ == "__main__":
    main()
