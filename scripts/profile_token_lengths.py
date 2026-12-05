"""Profile corpus token lengths using the pinned embedding tokenizer."""

import argparse
import statistics
from pathlib import Path

from transformers import AutoTokenizer

from payguard.embedding_contract import (
    MAX_SEQUENCE_LENGTH,
    MODEL_ID,
    MODEL_REVISION,
)
from payguard.schemas import DocumentChunk


def main() -> None:
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--corpus",
        type=Path,
        default=Path("data/processed/chunks.jsonl"),
    )

    parser.add_argument(
        "--show-preview",
        action="store_true",
        help="Display local previews of oversized chunks.",
    )

    args = parser.parse_args()

    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_ID,
        revision=MODEL_REVISION,
        trust_remote_code=False,
        local_files_only=True,
    )

    chunks = [
        DocumentChunk.model_validate_json(line)
        for line in args.corpus.read_text(encoding="utf-8").splitlines()
    ]

    if not chunks:
        raise ValueError("Corpus is empty.")

    lengths: list[int] = []
    oversized = 0

    for chunk in chunks:
        encoded = tokenizer(
            chunk.text,
            add_special_tokens=True,
            truncation=False,
            verbose=False,
        )

        token_count = len(encoded["input_ids"])
        lengths.append(token_count)

        if token_count <= MAX_SEQUENCE_LENGTH:
            continue

        oversized += 1

        print("\nOversized chunk")
        print("Document:", chunk.metadata.document_id)
        print("Page:", chunk.page_number)
        print("Section:", chunk.section)
        print("Chunk index:", chunk.chunk_index)
        print("Chunk ID:", chunk.chunk_id)
        print("Characters:", len(chunk.text))
        print("Tokens:", token_count)
        print(
            "Tokens per character:",
            round(token_count / len(chunk.text), 3),
        )
        print(
            "Whitespace percentage:",
            round(
                100 * sum(c.isspace() for c in chunk.text) / len(chunk.text),
                2,
            ),
        )
        print(
            "Non-ASCII percentage:",
            round(
                100 * sum(not c.isascii() for c in chunk.text) / len(chunk.text),
                2,
            ),
        )

        if args.show_preview:
            print("Start:", repr(chunk.text[:250]))
            print("End:", repr(chunk.text[-150:]))

    print("\nCorpus summary")
    print("Total chunks:", len(chunks))
    print("Minimum tokens:", min(lengths))
    print("Maximum tokens:", max(lengths))
    print("Mean tokens:", round(statistics.mean(lengths), 2))
    print("Median tokens:", statistics.median(lengths))
    print("Oversized chunks:", oversized)


if __name__ == "__main__":
    main()
