"""EmbeddingGemma (google/embeddinggemma-300m) için gömlem sağlayıcısı.

E5'in aksine bu model sentence-transformers formatında (pooling + iki Dense
katman + normalize adımı modelin parçası) ve görev bazlı prompt önekleri
kullanıyor ("task: ... | query: " / "title: none | text: ") — model kartının
kendi sözleşmesi, elle mean-pooling yapmak yeterli değil.
"""

from __future__ import annotations

import torch
from sentence_transformers import SentenceTransformer

DEFAULT_MODEL = "google/embeddinggemma-300m"


def _device() -> str:
    if torch.backends.mps.is_available():
        return "mps"
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"


def embed_texts(
    texts: list[str],
    *,
    prompt_name: str,
    model_name: str = DEFAULT_MODEL,
    batch_size: int = 32,
) -> torch.Tensor:
    """`prompt_name` modelin tanımladığı önek adı olmalı: "query" ya da "document"."""
    model = SentenceTransformer(model_name, device=_device())
    embeddings = model.encode(
        texts,
        prompt_name=prompt_name,
        batch_size=batch_size,
        convert_to_tensor=True,
        normalize_embeddings=True,
        show_progress_bar=True,
    )
    return embeddings.cpu()
