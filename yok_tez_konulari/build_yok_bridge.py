"""OpenAlex->YÖK köprüsünü üretir: taban katman (data/raw) + düzeltmeler (data/processed).

Taban katman: 4516 topic'in her biri, subfield'inin `yok_subfield_reviewed.json`
ile bağlandığı tek YÖK kategorisini taşır (245 subfield, gömlem + elle
doğrulama). Düzeltmeler: Sociology and Political Science ve Political
Science and International Relations subfield'lerinin (342 topic) topic
seviyesinde elle doğrulanmış ataması, UKOD/WoS köprülerindeki duzeltmeler
katmanıyla aynı rolü oynar.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from topic_resolver.catalog.openalex import load_catalog  # noqa: E402
from topic_resolver.catalog.yok import load_categories  # noqa: E402

YOK_DIR = ROOT / "yok_tez_konulari"
LEVEL2_OUT = ROOT / "data" / "raw" / "yok_bridge_level2.json"
DUZELTME_OUT = ROOT / "data" / "processed" / "yok_bridge_duzeltmeleri.json"


def main() -> None:
    catalog = load_catalog()
    kategoriler = load_categories()
    kodlar = {c.kod for c in kategoriler}

    subfield_reviewed = json.loads((YOK_DIR / "yok_subfield_reviewed.json").read_text(encoding="utf-8"))
    subfield_to_kod: dict[str, dict] = {}
    for kayit in subfield_reviewed:
        kod = kayit["yok_kod"]
        if kod not in kodlar:
            raise SystemExit(f"subfield eşlemesi geçersiz YÖK koduna işaret ediyor: {kod} ({kayit['subfield']})")
        subfield_to_kod[kayit["subfield"]] = kayit

    eksik = {t.subfield.display_name for t in catalog} - set(subfield_to_kod)
    if eksik:
        raise SystemExit(f"yok_subfield_reviewed.json'da karşılığı olmayan subfield: {eksik}")

    mappings = [
        {
            "topic_id": topic.topic_id,
            "topic_name": topic.display_name,
            "subfield_name": topic.subfield.display_name,
            "yok_kod": subfield_to_kod[topic.subfield.display_name]["yok_kod"],
            "yok_tr": subfield_to_kod[topic.subfield.display_name]["yok_tr"],
            "yok_en": subfield_to_kod[topic.subfield.display_name]["yok_en"],
        }
        for topic in catalog
    ]
    by_topic_id = {m["topic_id"]: m for m in mappings}

    LEVEL2_OUT.write_text(
        json.dumps(
            {
                "_aciklama": (
                    "Taban katman: her topic, subfield'inin yok_subfield_reviewed.json ile "
                    "bağlandığı tek YÖK kategorisini taşır. Elle düzeltmeler data/processed/"
                    "yok_bridge_duzeltmeleri.json'da ayrı tutulur, bu dosya değiştirilmez."
                ),
                "mappings": mappings,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"yazıldı: {LEVEL2_OUT} ({len(mappings)} topic)")

    topic_reviewed = json.loads((YOK_DIR / "yok_topic_split_reviewed.json").read_text(encoding="utf-8"))
    duzeltmeler = []
    for kayit in topic_reviewed:
        topic_id = kayit["topic_id"]
        taban = by_topic_id[topic_id]
        yeni_kod = kayit["yok_kod"]
        if yeni_kod not in kodlar:
            raise SystemExit(f"düzeltme geçersiz YÖK koduna işaret ediyor: {yeni_kod} ({topic_id})")
        duzeltmeler.append(
            {
                "topic_id": topic_id,
                "topic_name": kayit["topic"],
                "subfield_name": kayit["subfield"],
                "eski_yok_kod": taban["yok_kod"],
                "yeni_yok_kod": yeni_kod,
                "yeni_yok_tr": kayit["yok_tr"],
                "yeni_yok_en": kayit["yok_en"],
                "belirsiz": bool(kayit.get("belirsiz", False)),
                "gerekce": kayit.get("not") or "elle doğrulandı, subfield taban katmanı yetersiz",
            }
        )

    DUZELTME_OUT.write_text(
        json.dumps(
            {
                "_aciklama": (
                    "Sociology and Political Science ve Political Science and International "
                    "Relations subfield'lerinin (342 topic, WoS köprüsündeki aynı çalışmanın "
                    "YÖK karşılığı) topic seviyesinde elle doğrulanmış YÖK ataması. "
                    "`belirsiz: true` olanlar en iyi tahmin ama gerçek bir tercih meselesi "
                    "veya YÖK'te dedike karşılığı olmadığı için zorlanarak atanmış."
                ),
                "duzeltmeler": duzeltmeler,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"yazıldı: {DUZELTME_OUT} ({len(duzeltmeler)} düzeltme)")


if __name__ == "__main__":
    main()
