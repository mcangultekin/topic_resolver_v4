"""OpenAlex subfield -> YÖK Tez Merkezi konu tasnifi gömlem eşleştirmesi.

YÖK listesi (194 konu) Scopus/WoS'a göre çok daha kaba bir liste; OpenAlex'in
245 subfield'inin sadece 38'i İngilizce adla birebir eşleşiyor. Bu yüzden
Scopus'taki gibi isim eşleşmesi yetmiyor, WoS'taki gibi gömlem benzerliği +
elle inceleme gerekiyor — ama bu kez topic (4516) değil subfield (245)
seviyesinde, çünkü YÖK'ün granülaritesi zaten subfield'den kaba.

Her subfield için sorgu metni: subfield adı + o subfield'deki örnek topic
adları (subfield'in kendi adı çoğu zaman tek başına yeterince betimleyici
değil). Aday tarafı: YÖK'ün "tr = en" birleşik metni.

Çıktı: yok_tez_konulari/yok_subfield_gomlem_sonucu.json
"""

from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import torch

from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.embed.e5 import embed_texts

YOK_CSV = ROOT / "yok_tez_konulari" / "YOK_Konu_Tasnifi.csv"
OUT_PATH = ROOT / "yok_tez_konulari" / "yok_subfield_gomlem_sonucu.json"

TOP_K = 5
ORNEK_TOPIC_SAYISI = 6


def load_yok_rows() -> list[dict]:
    with YOK_CSV.open(encoding="utf-8") as f:
        return [
            {"kod": int(row["kod"]), "tr": row["tr"].strip(), "en": row["en"].strip()}
            for row in csv.DictReader(f)
        ]


def main() -> None:
    catalog = load_catalog()
    yok_rows = load_yok_rows()
    print(f"{len(yok_rows)} YÖK konusu.")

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

    def yok_text(row: dict) -> str:
        return f"{row['tr']} = {row['en']}"

    subfield_vecs = embed_texts([subfield_text(s) for s in subfields], prefix="query: ")
    yok_vecs = embed_texts([yok_text(r) for r in yok_rows], prefix="passage: ")

    sims = subfield_vecs @ yok_vecs.T

    results = []
    for i, subfield in enumerate(subfields):
        topics = topics_by_subfield[subfield]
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
