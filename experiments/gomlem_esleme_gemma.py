"""Aynı deney (gomlem_esleme.py), bu sefer embeddinggemma-300m ile.

Metin kurulumu birebir aynı (topic_text/leaf_text) — tek değişken model ve
prompt sözleşmesi, e5-base ile adil karşılaştırma için.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import torch

from gomlem_esleme import leaf_text, topic_text
from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.catalog.ukod import load_taxonomy
from topic_resolver.embed.gemma import embed_texts
from topic_resolver.paths import DATA_PROCESSED

TOP_K = 3


def main() -> None:
    catalog = load_catalog()
    taxonomy = load_taxonomy()
    leaves = taxonomy.leaves()

    topics = list(catalog)
    print(f"{len(topics)} topic, {len(leaves)} UKOD yaprağı embed ediliyor (embeddinggemma-300m)...")

    topic_vecs = embed_texts([topic_text(t) for t in topics], prompt_name="query")
    leaf_vecs = embed_texts([leaf_text(l) for l in leaves], prompt_name="document")

    sims = topic_vecs @ leaf_vecs.T

    results = []
    for i, topic in enumerate(topics):
        scores, idx = torch.topk(sims[i], TOP_K)
        adaylar = [
            {
                "leaf_id": leaves[j].node_id,
                "leaf_en": leaves[j].en,
                "leaf_path_en": list(leaves[j].path_en),
                "skor": round(float(s), 4),
            }
            for s, j in zip(scores.tolist(), idx.tolist())
        ]
        results.append(
            {
                "topic_id": topic.topic_id,
                "topic": topic.display_name,
                "subfield": topic.subfield.display_name,
                "adaylar": adaylar,
            }
        )

    out_path = DATA_PROCESSED / "gomlem_esleme_gemma300m.json"
    out_path.write_text(
        json.dumps({"model": "google/embeddinggemma-300m", "eslesmeler": results}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"yazıldı: {out_path}")


if __name__ == "__main__":
    main()
