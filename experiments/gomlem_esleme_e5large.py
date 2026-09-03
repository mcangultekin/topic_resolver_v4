"""Aynı deney, multilingual-e5-large ile (bkz. gomlem_esleme.py)."""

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
from topic_resolver.embed.e5 import embed_texts
from topic_resolver.paths import DATA_PROCESSED

TOP_K = 3
MODEL = "intfloat/multilingual-e5-large"


def main() -> None:
    catalog = load_catalog()
    taxonomy = load_taxonomy()
    leaves = taxonomy.leaves()

    topics = list(catalog)
    print(f"{len(topics)} topic, {len(leaves)} UKOD yaprağı embed ediliyor ({MODEL})...")

    topic_vecs = embed_texts([topic_text(t) for t in topics], prefix="query: ", model_name=MODEL)
    leaf_vecs = embed_texts([leaf_text(l) for l in leaves], prefix="passage: ", model_name=MODEL)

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

    out_path = DATA_PROCESSED / "gomlem_esleme_e5large.json"
    out_path.write_text(
        json.dumps({"model": MODEL, "eslesmeler": results}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"yazıldı: {out_path}")


if __name__ == "__main__":
    main()
