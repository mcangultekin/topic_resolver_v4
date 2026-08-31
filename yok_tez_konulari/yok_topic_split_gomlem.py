"""Sociology and Political Science / Political Science and International
Relations subfield'lerindeki 342 topic'i YÖK'ün 194 konusuna karşı embed
eder. WoS köprüsünde aynı iki subfield için yapılan topic-seviyesi bölme
işleminin YÖK karşılığı.

Çıktı: yok_tez_konulari/yok_topic_split_gomlem_sonucu.json
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import torch

from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.embed.e5 import embed_texts

YOK_CSV = ROOT / "yok_tez_konulari" / "YOK_Konu_Tasnifi.csv"
OUT_PATH = ROOT / "yok_tez_konulari" / "yok_topic_split_gomlem_sonucu.json"

HEDEF_SUBFIELDLER = {
    "Sociology and Political Science",
    "Political Science and International Relations",
}

TOP_K = 5


def load_yok_rows() -> list[dict]:
    with YOK_CSV.open(encoding="utf-8") as f:
        return [
            {"kod": int(row["kod"]), "tr": row["tr"].strip(), "en": row["en"].strip()}
            for row in csv.DictReader(f)
        ]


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

    yok_rows = load_yok_rows()
    print(f"{len(yok_rows)} YÖK konusu.")

    topic_vecs = embed_texts([topic_text(t) for t in topics], prefix="query: ")
    yok_vecs = embed_texts([f"{r['tr']} = {r['en']}" for r in yok_rows], prefix="passage: ")

    sims = topic_vecs @ yok_vecs.T

    results = []
    for i, topic in enumerate(topics):
        scores, idx = torch.topk(sims[i], TOP_K)
        adaylar = [
            {
                "yok_kod": yok_rows[j]["kod"],
                "yok_tr": yok_rows[j]["tr"],
                "yok_en": yok_rows[j]["en"],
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

    OUT_PATH.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"yazıldı: {OUT_PATH}")


if __name__ == "__main__":
    main()
