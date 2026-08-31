"""OpenAlex subfield -> UKOD L2 gömlem eşleştirmesi.

WoS/YÖK subfield çalışmasıyla aynı yöntem: 245 subfield'in her biri, UKOD'un
230 L2 düğümüne karşı embed edilip top-5 aday çıkarılıyor. Bu, önceki UKOD
köprü çalışmasından (data/raw/ukod_bridge_level3.json) tamamen bağımsız,
sıfırdan bir iş — o dosyaya bakılmıyor, kullanılmıyor.

Çıktı: ukod_koprusu/subfield_l2_gomlem_sonucu.json
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import torch

from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.embed.e5 import embed_texts

UKOD_NODES = ROOT / "data" / "raw" / "ukod_nodes.json"
OUT_PATH = ROOT / "ukod_koprusu" / "subfield_l2_gomlem_sonucu.json"

TOP_K = 5
ORNEK_TOPIC_SAYISI = 6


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


def main() -> None:
    catalog = load_catalog()
    l2_rows = load_l2_rows()
    print(f"{len(l2_rows)} UKOD L2 düğümü.")

    topics_by_subfield: dict[str, list] = defaultdict(list)
    for topic in catalog:
        topics_by_subfield[topic.subfield.display_name].append(topic)

    subfields = sorted(topics_by_subfield)
    print(f"{len(subfields)} subfield.")

    def subfield_text(subfield: str) -> str:
        topics = topics_by_subfield[subfield]
        field = topics[0].field.display_name
        ornekler = [t.display_name for t in topics[:ORNEK_TOPIC_SAYISI]]
        return f"{subfield}. {field}. Örnek konular: " + "; ".join(ornekler)

    def l2_text(row: dict) -> str:
        return f"{row['l1_tr']} > {row['l2_tr']} = {row['l2_en']}"

    subfield_vecs = embed_texts([subfield_text(s) for s in subfields], prefix="query: ")
    l2_vecs = embed_texts([l2_text(r) for r in l2_rows], prefix="passage: ")

    sims = subfield_vecs @ l2_vecs.T

    results = []
    for i, subfield in enumerate(subfields):
        topics = topics_by_subfield[subfield]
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
                "subfield": subfield,
                "field": topics[0].field.display_name,
                "topic_count": len(topics),
                "adaylar": adaylar,
            }
        )

    OUT_PATH.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"yazıldı: {OUT_PATH}")


if __name__ == "__main__":
    main()
