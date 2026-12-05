"""Local BGE embedding inference using Hugging Face Transformers."""

from collections.abc import Sequence
from typing import Literal

import numpy as np
import torch
import torch.nn.functional as F
from numpy.typing import NDArray
from transformers import AutoModel, AutoTokenizer

from payguard.embedding_contract import (
    EMBEDDING_DIMENSION,
    MAX_SEQUENCE_LENGTH,
    MODEL_ID,
    MODEL_REVISION,
    QUERY_PREFIX,
)
from payguard.embedding_validation import (
    validate_batch_size,
    validate_embeddings,
    validate_texts,
    validate_token_lengths,
)

Device = Literal["cpu", "cuda"]


class BGEEmbedder:
    """Pinned, local, batched BGE embedding inference."""

    def __init__(
        self,
        *,
        device: Device = "cpu",
        local_files_only: bool = True,
    ) -> None:
        if device not in ("cpu", "cuda"):
            raise ValueError(f"Unsupported device: {device}")

        if device == "cuda" and not torch.cuda.is_available():
            raise RuntimeError("CUDA was requested but is unavailable.")

        self.device = torch.device(device)

        self.tokenizer = AutoTokenizer.from_pretrained(
            MODEL_ID,
            revision=MODEL_REVISION,
            trust_remote_code=False,
            local_files_only=local_files_only,
        )

        self.model = AutoModel.from_pretrained(
            MODEL_ID,
            revision=MODEL_REVISION,
            trust_remote_code=False,
            use_safetensors=True,
            local_files_only=local_files_only,
            dtype=torch.float32,
        )

        if self.model.config.hidden_size != EMBEDDING_DIMENSION:
            raise RuntimeError("Unexpected model embedding dimension.")

        if self.model.config.max_position_embeddings != MAX_SEQUENCE_LENGTH:
            raise RuntimeError("Unexpected model sequence length.")

        if self.tokenizer.model_max_length != MAX_SEQUENCE_LENGTH:
            raise RuntimeError("Unexpected tokenizer sequence length.")

        self.model.to(self.device)
        self.model.eval()

    def embed_documents(
        self,
        texts: Sequence[str],
        *,
        batch_size: int = 32,
    ) -> NDArray[np.float32]:
        """Embed document passages without query instructions."""
        validate_texts(texts)

        return self._encode(
            texts,
            batch_size=batch_size,
        )

    def embed_queries(
        self,
        queries: Sequence[str],
        *,
        batch_size: int = 32,
    ) -> NDArray[np.float32]:
        """Embed retrieval queries with the BGE instruction."""
        validate_texts(queries)

        instructed_queries = [QUERY_PREFIX + query.strip() for query in queries]

        return self._encode(
            instructed_queries,
            batch_size=batch_size,
        )

    @torch.inference_mode()
    def _encode(
        self,
        texts: Sequence[str],
        *,
        batch_size: int,
    ) -> NDArray[np.float32]:
        validate_batch_size(batch_size)

        batches: list[NDArray[np.float32]] = []

        for start in range(0, len(texts), batch_size):
            batch = list(texts[start : start + batch_size])

            encoded = self.tokenizer(
                batch,
                add_special_tokens=True,
                truncation=False,
                padding=False,
                verbose=False,
            )

            lengths = [len(token_ids) for token_ids in encoded["input_ids"]]

            validate_token_lengths(
                lengths,
                start_index=start,
            )

            inputs = self.tokenizer.pad(
                encoded,
                padding=True,
                return_tensors="pt",
            ).to(self.device)

            outputs = self.model(**inputs)

            cls_embeddings = outputs.last_hidden_state[:, 0, :]

            normalized = F.normalize(
                cls_embeddings.float(),
                p=2,
                dim=1,
            )

            vectors = normalized.cpu().numpy()

            validate_embeddings(
                vectors,
                expected_count=len(batch),
            )

            batches.append(vectors)

        embeddings = np.concatenate(batches, axis=0)

        validate_embeddings(
            embeddings,
            expected_count=len(texts),
        )

        return embeddings
