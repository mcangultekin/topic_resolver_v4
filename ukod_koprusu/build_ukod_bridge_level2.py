"""OpenAlex->UKOD köprüsü taban katmanını üretir (subfield->L2, 245 subfield).

Bu, önceki UKOD köprü çalışmasından (data/raw/ukod_bridge_level3.json)
tamamen bağımsız, sıfırdan kurulan köprünün taban katmanı. WoS/Scopus/YÖK
köprülerindeki _level2.json kalıbının aynısı: her topic, subfield'inin
bağlandığı tek L2 düğümünü taşır. Topic-seviyesi düzeltmeler (büyük/karışık
subfield'lerin bölünmesi) ayrı bir aşamada, ayrı bir düzeltme dosyasında
üzerine binecek — bu script sadece taban katmanı üretir.

Çıktı: data/raw/ukod_bridge_level2.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from topic_resolver.catalog.openalex import load_catalog  # noqa: E402

UKOD_DIR = ROOT / "ukod_koprusu"
UKOD_NODES = ROOT / "data" / "raw" / "ukod_nodes.json"
OUT_PATH = ROOT / "data" / "raw" / "ukod_bridge_level2.json"


def main() -> None:
    catalog = load_catalog()
    l2_ids = {n["id"] for n in json.loads(UKOD_NODES.read_text(encoding="utf-8")) if n["level"] == 2}

    subfield_reviewed = json.loads((UKOD_DIR / "subfield_l2_reviewed.json").read_text(encoding="utf-8"))
    subfield_to_l2: dict[str, dict] = {}
    for kayit in subfield_reviewed:
        if kayit["l2_id"] not in l2_ids:
            raise SystemExit(f"subfield eşlemesi geçersiz L2 id'sine işaret ediyor: {kayit['l2_id']} ({kayit['subfield']})")
        subfield_to_l2[kayit["subfield"]] = kayit

    eksik = {t.subfield.display_name for t in catalog} - set(subfield_to_l2)
    if eksik:
        raise SystemExit(f"subfield_l2_reviewed.json'da karşılığı olmayan subfield: {eksik}")

    mappings = [
        {
            "topic_id": topic.topic_id,
            "topic_name": topic.display_name,
            "subfield_name": topic.subfield.display_name,
            "l2_id": subfield_to_l2[topic.subfield.display_name]["l2_id"],
            "l2_tr": subfield_to_l2[topic.subfield.display_name]["l2_tr"],
            "l2_en": subfield_to_l2[topic.subfield.display_name]["l2_en"],
            "l1_tr": subfield_to_l2[topic.subfield.display_name]["l1_tr"],
        }
        for topic in catalog
    ]

    OUT_PATH.write_text(
        json.dumps(
            {
                "_aciklama": (
                    "Taban katman: her topic, subfield'inin ukod_koprusu/subfield_l2_reviewed.json "
                    "ile bağlandığı tek UKOD L2 düğümünü taşır. Büyük/karışık subfield'lerin "
                    "(Sociology and Political Science, Education, History, Philosophy, Plant Science, "
                    "Nuclear and High Energy Physics vb.) topic seviyesinde elle doğrulanmış düzeltmesi "
                    "ayrı bir dosyada (data/processed/ukod_bridge_duzeltmeleri2.json, henüz üretilmedi) "
                    "üzerine binecek. Önceki UKOD köprüsünden (ukod_bridge_level3.json) tamamen bağımsız."
                ),
                "mappings": mappings,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"yazıldı: {OUT_PATH} ({len(mappings)} topic)")


if __name__ == "__main__":
    main()
