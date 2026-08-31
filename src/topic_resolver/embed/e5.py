"""E5-ailesi gömlem modelleri için sağlayıcı.

E5 modelleri (intfloat/multilingual-e5-*) asimetrik: sorgu metni "query: ",
karşılaştırılan metin "passage: " önekiyle veriliyor — bu önekler modelin
eğitildiği sözleşme, atlanırsa skorlar bozuluyor. Havuzlama son katman
gizli durumlarının attention mask ile ağırlıklı ortalaması (mean pooling),
model kartının önerdiği yöntem.
"""

from __future__ import annotations

import torch
from transformers import AutoModel, AutoTokenizer

DEFAULT_MODEL = "intfloat/multilingual-e5-base"


def _device() -> str:
    if torch.backends.mps.is_available():
        return "mps"
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"


def _average_pool(last_hidden: torch.Tensor, attention_mask: torch.Tensor) -> torch.Tensor:
    mask = attention_mask[..., None].bool()
    masked = last_hidden.masked_fill(~mask, 0.0)
    return masked.sum(dim=1) / attention_mask.sum(dim=1)[..., None]


def embed_texts(
    texts: list[str],
    *,
    prefix: str,
    model_name: str = DEFAULT_MODEL,
    batch_size: int = 32,
    max_length: int = 128,
) -> torch.Tensor:
    """Metinleri gömlem uzayına döker; satır normlanmış (N, d) tensörü döner.

    `prefix` "query: " ya da "passage: " olmalı — E5'in eğitim sözleşmesi.
    """
    device = _device()
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModel.from_pretrained(model_name).to(device).eval()

    prefixed = [f"{prefix}{text}" for text in texts]
    chunks = []
    with torch.no_grad():
        for start in range(0, len(prefixed), batch_size):
            batch = prefixed[start : start + batch_size]
            encoded = tokenizer(
                batch,
                max_length=max_length,
                padding=True,
                truncation=True,
                return_tensors="pt",
            ).to(device)
            output = model(**encoded)
            pooled = _average_pool(output.last_hidden_state, encoded["attention_mask"])
            pooled = torch.nn.functional.normalize(pooled, p=2, dim=1)
            chunks.append(pooled.cpu())

    return torch.cat(chunks, dim=0)
