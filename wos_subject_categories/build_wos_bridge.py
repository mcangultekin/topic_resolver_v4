"""OpenAlex->WoS köprüsünü üretir: taban katman (data/raw) + düzeltmeler (data/processed).

Taban katman: 4516 topic'in her biri, subfield'inin taşındığı tek WoS
kategorisine bağlanır (SUBFIELD_TO_WOS, 245 subfield). Düzeltmeler: bazı
subfield'lerin birden fazla WoS kategorisine karşılık gelmesi nedeniyle
topic seviyesinde elle incelenmiş 407 kayıt (wos_topic_split_reviewed.json +
wos_topic_split_temiz_reviewed.json), UKOD köprüsündeki duzeltmeler
katmanıyla aynı rolü oynar.
"""

from __future__ import annotations

import csv
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from topic_resolver.catalog.openalex import load_catalog  # noqa: E402

WOS_DIR = ROOT / "wos_subject_categories"
WOS_CSV = WOS_DIR / "WoS_Core_Collection_Subject_Categories_2026.csv"
LEVEL2_OUT = ROOT / "data" / "raw" / "wos_bridge_level2.json"
DUZELTME_OUT = ROOT / "data" / "processed" / "wos_bridge_duzeltmeleri.json"


def load_subfield_map() -> dict[str, str]:
    spec = importlib.util.spec_from_file_location(
        "wos_bridge_subfield_map", WOS_DIR / "wos_bridge_subfield_map.py"
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module.SUBFIELD_TO_WOS


def load_wos_categories() -> set[str]:
    with WOS_CSV.open(encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        next(reader)
        return {row[0].strip() for row in reader if row and row[0].strip()}


def main() -> None:
    catalog = load_catalog()
    subfield_map = load_subfield_map()
    kategoriler = load_wos_categories()

    eksik = {t.subfield.display_name for t in catalog} - set(subfield_map)
    if eksik:
        raise SystemExit(f"SUBFIELD_TO_WOS'ta karşılığı olmayan subfield: {eksik}")
    gecersiz = set(subfield_map.values()) - kategoriler
    if gecersiz:
        raise SystemExit(f"SUBFIELD_TO_WOS'ta WoS listesinde olmayan kategori: {gecersiz}")

    mappings = [
        {
            "topic_id": topic.topic_id,
            "topic_name": topic.display_name,
            "subfield_name": topic.subfield.display_name,
            "wos_category": subfield_map[topic.subfield.display_name],
        }
        for topic in catalog
    ]
    by_topic_id = {m["topic_id"]: m for m in mappings}

    LEVEL2_OUT.write_text(
        json.dumps(
            {
                "_aciklama": (
                    "Taban katman: her topic, subfield'inin SUBFIELD_TO_WOS ile bağlandığı "
                    "tek WoS kategorisini taşır. Elle düzeltmeler data/processed/"
                    "wos_bridge_duzeltmeleri.json'da ayrı tutulur, bu dosya değiştirilmez."
                ),
                "mappings": mappings,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"yazıldı: {LEVEL2_OUT} ({len(mappings)} topic)")

    duzeltmeler = []
    for reviewed_path in (
        WOS_DIR / "wos_topic_split_reviewed.json",
        WOS_DIR / "wos_topic_split_temiz_reviewed.json",
    ):
        for kayit in json.loads(reviewed_path.read_text(encoding="utf-8")):
            topic_id = kayit["topic_id"]
            taban = by_topic_id[topic_id]
            yeni = kayit["wos_category"]
            if yeni not in kategoriler:
                raise SystemExit(f"düzeltme geçersiz WoS kategorisine işaret ediyor: {yeni} ({topic_id})")
            duzeltmeler.append(
                {
                    "topic_id": topic_id,
                    "topic_name": kayit["topic"],
                    "subfield_name": kayit["subfield"],
                    "eski_wos_category": taban["wos_category"],
                    "yeni_wos_category": yeni,
                    "belirsiz": bool(kayit.get("belirsiz", False)),
                    "gerekce": kayit.get("not") or "elle doğrulandı, subfield taban katmanı yetersiz",
                }
            )

    DUZELTME_OUT.write_text(
        json.dumps(
            {
                "_aciklama": (
                    "Karışık subfield'lerin (Sociology and Political Science, Political "
                    "Science and International Relations) ve temiz ama çok-kategorili "
                    "subfield'lerin (Nuclear and High Energy Physics, Geography Planning "
                    "and Development, Atomic and Molecular Physics and Optics) topic "
                    "seviyesinde elle doğrulanmış WoS ataması. `belirsiz: true` olanlar "
                    "en iyi tahmin ama gerçek bir tercih meselesi olarak işaretli."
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
