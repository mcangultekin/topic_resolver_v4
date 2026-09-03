"""Son katman -> son katman köprü denemesi: multilingual-e5-base gömlemi.

Kullanıcının TF-IDF örnek çalışmasıyla aynı fikir (OpenAlex topic <-> UKOD
yaprağı, kademe yok, "(Diğer)" yapraklar dahil) ama benzerlik TF-IDF yerine
gömlem kosinüsüyle hesaplanıyor. Tek seferlik karşılaştırma amaçlı; kütüphane
buradan import etmiyor (bkz. docs/MIMARI.md).

Çıktı: data/processed/gomlem_esleme_e5base.json — her topic için top-3 UKOD
yaprağı adayı + skor.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import torch

from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.catalog.ukod import load_taxonomy
from topic_resolver.embed.e5 import embed_texts
from topic_resolver.paths import DATA_PROCESSED

TOP_K = 3


def topic_text(topic) -> str:
    parts = [topic.display_name, topic.display_name]  # hafif ağırlık
    if topic.keywords:
        parts.append(", ".join(topic.keywords))
    parts.append(topic.subfield.display_name)
    parts.append(topic.field.display_name)
    return ". ".join(p for p in parts if p)


def leaf_text(leaf) -> str:
    en = leaf.en or leaf.tr
    parts = [en, en]  # hafif ağırlık
    if len(leaf.path_en) >= 2:
        parts.append(leaf.path_en[-2])  # L2
    if len(leaf.path_en) >= 1:
        parts.append(leaf.path_en[0])  # L1
    return ". ".join(p for p in parts if p)


def main() -> None:
    catalog = load_catalog()
    taxonomy = load_taxonomy()
    leaves = taxonomy.leaves()

    topics = list(catalog)
    print(f"{len(topics)} topic, {len(leaves)} UKOD yaprağı embed ediliyor...")

    topic_vecs = embed_texts([topic_text(t) for t in topics], prefix="query: ")
    leaf_vecs = embed_texts([leaf_text(l) for l in leaves], prefix="passage: ")

    sims = topic_vecs @ leaf_vecs.T  # (n_topics, n_leaves), zaten normlu -> kosinüs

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

    out_path = DATA_PROCESSED / "gomlem_esleme_e5base.json"
    out_path.write_text(
        json.dumps({"model": "intfloat/multilingual-e5-base", "eslesmeler": results}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"yazıldı: {out_path}")


if __name__ == "__main__":
    main()
