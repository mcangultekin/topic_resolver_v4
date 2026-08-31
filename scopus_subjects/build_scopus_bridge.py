"""OpenAlex->Scopus ASJC köprüsünü üretir: taban katman (data/raw).

OpenAlex'in subfield taksonomisi Scopus ASJC'den türetilmiş görünüyor: 245
subfield'in 244'ü, Scopus'un 334 konu adıyla büyük/küçük harf farkı dışında
birebir aynı. Bu yüzden WoS köprüsünün aksine elle bir SUBFIELD_TO_* sözlüğü
gerekmiyor — eşleştirme doğrudan isim karşılaştırmasıyla kuruluyor. Tek
istisna "Health" subfield'i (OpenAlex'te Social Sciences altında halk
sağlığı/sosyal sağlık topic'leri barındırıyor, çıplak "Health" adında Scopus
kategorisi yok) -> elle "Health (social science)" (ASJC 3306) atanıyor.

Çıktı: data/raw/scopus_bridge_level2.json — 4516 topic, hepsi subfield
seviyesinden. Topic seviyesinde elle düzeltme gereken subfield çıkarsa (WoS'ta
Sociology and Political Science gibi), o zaman data/processed/
scopus_bridge_duzeltmeleri.json ile aynı UKOD/WoS düzeltme kalıbı eklenir;
bugün için böyle bir ihtiyaç görülmedi (isim eşleşmesi zaten spesifik).
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from topic_resolver.catalog.openalex import load_catalog  # noqa: E402

SCOPUS_CSV = ROOT / "scopus_subjects" / "Scopus_ASJC_Subject_List.csv"
LEVEL2_OUT = ROOT / "data" / "raw" / "scopus_bridge_level2.json"

ELLE_ISTISNA = {
    "Health": "Health (social science)",
}

# Bazı subfield adları OpenAlex'te birden fazla field altında tekrar ediyor
# (aynı isim, farklı bağlam) ve Scopus'ta da tam bu ayrımı yapan ayrı bir
# "(medical)/(clinical)/(arts and humanities)" kategorisi var. Sade isim
# eşleşmesi bu farkı kaçırıp hepsini tek (yanlış bağlamdaki) kategoriye
# bağlıyordu; burada (subfield, field) çiftine göre doğru varyant seçiliyor.
FIELD_BAZLI_ISTISNA = {
    ("Biochemistry", "Medicine"): "Biochemistry (medical)",
    ("Genetics", "Medicine"): "Genetics (clinical)",
    ("Microbiology", "Medicine"): "Microbiology (medical)",
    ("Neurology", "Medicine"): "Neurology (clinical)",
    ("Pharmacology", "Medicine"): "Pharmacology (medical)",
    ("Physiology", "Medicine"): "Physiology (medical)",
    ("Archeology", "Arts and Humanities"): "Archeology (arts and humanities)",
}


def load_scopus_rows() -> list[dict]:
    with SCOPUS_CSV.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return [
            {
                "asjc_code": int(row["ASJC Code"]),
                "name": row["Subject Area Classification"].strip(),
                "broad_area": row["Scopus Broad Subject Area"].strip(),
            }
            for row in reader
        ]


def main() -> None:
    catalog = load_catalog()
    rows = load_scopus_rows()
    by_name_lower = {r["name"].lower(): r for r in rows}
    by_name_exact = {r["name"]: r for r in rows}

    subfield_to_row: dict[str, dict] = {}
    for subfield in {t.subfield.display_name for t in catalog}:
        if subfield in ELLE_ISTISNA:
            row = by_name_exact[ELLE_ISTISNA[subfield]]
        else:
            row = by_name_lower.get(subfield.lower())
        if row is None:
            raise SystemExit(f"Scopus'ta karşılığı bulunamayan subfield: {subfield!r}")
        subfield_to_row[subfield] = row

    def row_for(topic) -> dict:
        override = FIELD_BAZLI_ISTISNA.get((topic.subfield.display_name, topic.field.display_name))
        if override is not None:
            return by_name_exact[override]
        return subfield_to_row[topic.subfield.display_name]

    mappings = [
        {
            "topic_id": topic.topic_id,
            "topic_name": topic.display_name,
            "subfield_name": topic.subfield.display_name,
            "scopus_asjc_code": row_for(topic)["asjc_code"],
            "scopus_category": row_for(topic)["name"],
        }
        for topic in catalog
    ]

    LEVEL2_OUT.write_text(
        json.dumps(
            {
                "_aciklama": (
                    "Taban katman: her topic, subfield adının Scopus ASJC listesindeki "
                    "birebir (büyük/küçük harf duyarsız) karşılığına bağlanır. 'Health' "
                    "subfield'i elle 'Health (social science)' (ASJC 3306) kodunu alır, "
                    "çünkü çıplak 'Health' adında Scopus kategorisi yok."
                ),
                "mappings": mappings,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"yazıldı: {LEVEL2_OUT} ({len(mappings)} topic)")


if __name__ == "__main__":
    main()
