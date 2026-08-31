"""Büyük/karışık subfield'lerdeki topic'leri UKOD'un 230 L2 düğümüne karşı
embed eder. WoS köprüsünde Sociology/PoliSci vb. için yapılan topic-seviyesi
bölme işinin UKOD karşılığı.

Çıktı: ukod_koprusu/topic_split_gomlem_sonucu.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import torch

from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.embed.e5 import embed_texts

UKOD_NODES = ROOT / "data" / "raw" / "ukod_nodes.json"
OUT_PATH = ROOT / "ukod_koprusu" / "topic_split_gomlem_sonucu.json"

HEDEF_SUBFIELDLER = {
    "Sociology and Political Science",
    "Political Science and International Relations",
    "Education",
    "History",
    "Philosophy",
    "Plant Science",
    "Nuclear and High Energy Physics",
}

TOP_K = 5


def load_l2_rows() -> list[dict]:
    nodes = json.loads(UKOD_NODES.read_text(encoding="utf-8"))
    by_id = {n["id"]: n for n in nodes}
    l2 = [n for n in nodes if n["level"] == 2]
    return [
        {
            "l2_id": n["id"],
            "l2_tr": n["tr"],
            "l2_en": n["en"],
            "l1_tr": by_id[n["parent_id"]]["tr"],
        }
        for n in l2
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

    l2_rows = load_l2_rows()
    print(f"{len(l2_rows)} UKOD L2 düğümü.")

    topic_vecs = embed_texts([topic_text(t) for t in topics], prefix="query: ")
    l2_vecs = embed_texts([f"{r['l1_tr']} > {r['l2_tr']} = {r['l2_en']}" for r in l2_rows], prefix="passage: ")

    sims = topic_vecs @ l2_vecs.T

    results = []
    for i, topic in enumerate(topics):
        scores, idx = torch.topk(sims[i], TOP_K)
        adaylar = [
            {
                "l2_id": l2_rows[j]["l2_id"],
                "l2_tr": l2_rows[j]["l2_tr"],
                "l2_en": l2_rows[j]["l2_en"],
                "l1_tr": l2_rows[j]["l1_tr"],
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
