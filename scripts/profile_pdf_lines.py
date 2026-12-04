"""Identify recurring lines that may represent PDF boilerplate."""

import argparse
import re
from collections import Counter
from pathlib import Path

from pypdf import PdfReader


def normalize_line(line: str) -> str:
    """Normalize whitespace and common page-number variations."""
    line = " ".join(line.split())

    return re.sub(
        r"\bPage\s+\d+(?:\s+of\s+\d+)?\b",
        "Page <NUMBER>",
        line,
        flags=re.IGNORECASE,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf", type=Path)
    args = parser.parse_args()

    reader = PdfReader(args.pdf)

    first_lines: Counter[str] = Counter()
    last_lines: Counter[str] = Counter()

    for page in reader.pages:
        text = page.extract_text() or ""

        lines = [normalize_line(line) for line in text.splitlines() if line.strip()]

        first_lines.update(set(lines[:8]))
        last_lines.update(set(lines[-8:]))

    print(f"Pages inspected: {len(reader.pages)}")

    print("\nMost common lines near extracted page start:")

    for line, count in first_lines.most_common(15):
        print(f"{count:>4} pages | {line[:180]}")

    print("\nMost common lines near extracted page end:")

    for line, count in last_lines.most_common(15):
        print(f"{count:>4} pages | {line[:180]}")


if __name__ == "__main__":
    main()
