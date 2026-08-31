"""Temiz subfield'ler için topic->WoS gömlem eşleştirmesi.

Nuclear and High Energy Physics / Geography, Planning and Development /
Atomic and Molecular Physics, and Optics subfield'lerindeki her topic'i
WoS'un tam 254 kategorisine karşı embed edip top-3 aday çıkarır. Elle
doğrulama sonraki adım; bu script sadece aday üretir (bkz. Sociology/
PoliSci için yapılan aynı iş).

Çıktı: wos_subject_categories/wos_topic_split_temiz_gomlem_sonucu.json
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import torch

from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.embed.e5 import embed_texts

ROOT = Path(__file__).resolve().parents[1]
WOS_CSV = ROOT / "wos_subject_categories" / "WoS_Core_Collection_Subject_Categories_2026.csv"
OUT_PATH = ROOT / "wos_subject_categories" / "wos_topic_split_temiz_gomlem_sonucu.json"

HEDEF_SUBFIELDLER = {
    "Nuclear and High Energy Physics",
    "Geography, Planning and Development",
    "Atomic and Molecular Physics, and Optics",
}

TOP_K = 3


def load_wos_categories() -> list[str]:
    with WOS_CSV.open(encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        assert header[0].strip().lstrip("﻿") == "WoS Subject Category"
        return [row[0].strip() for row in reader if row and row[0].strip()]


def topic_text(topic) -> str:
    parts = [topic.display_name, topic.display_name]
    if topic.keywords:
        parts.append(", ".join(topic.keywords))
    parts.append(topic.subfield.display_name)
    return ". ".join(p for p in parts if p)


def main() -> None:
    catalog = load_catalog()
    topics = [t for t in catalog if t.subfield.display_name in HEDEF_SUBFIELDLER]
    print(f"{len(topics)} topic hedef subfield'lerden bulundu.")

    categories = load_wos_categories()
    print(f"{len(categories)} WoS kategorisi.")

    topic_vecs = embed_texts([topic_text(t) for t in topics], prefix="query: ")
    cat_vecs = embed_texts(categories, prefix="passage: ")

    sims = topic_vecs @ cat_vecs.T

    results = []
    for i, topic in enumerate(topics):
        scores, idx = torch.topk(sims[i], TOP_K)
        adaylar = [
            {"wos_category": categories[j], "skor": round(float(s), 4)}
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

    OUT_PATH.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"yazıldı: {OUT_PATH}")


if __name__ == "__main__":
    main()
