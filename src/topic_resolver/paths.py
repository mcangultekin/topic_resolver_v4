"""Proje kökü ve veri dosyalarının tek adresi.

Kütüphane kodunun içine mutlak yol gömülmez; her yol buradan türetilir.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
DATA_EVAL = ROOT / "data" / "eval"
ARTIFACTS = ROOT / "artifacts"

OPENALEX_TOPICS = DATA_RAW / "openalex_topics.json"
UKOD_NODES = DATA_RAW / "ukod_nodes.json"
UKOD_BRIDGE_LEVEL3 = DATA_RAW / "ukod_bridge_level3.json"
UKOD_BRIDGE_DUZELTMELERI = DATA_PROCESSED / "ukod_bridge_duzeltmeleri.json"

WOS_CATEGORIES_CSV = ROOT / "wos_subject_categories" / "WoS_Core_Collection_Subject_Categories_2026.csv"
WOS_BRIDGE_LEVEL2 = DATA_RAW / "wos_bridge_level2.json"
WOS_BRIDGE_DUZELTMELERI = DATA_PROCESSED / "wos_bridge_duzeltmeleri.json"

SCOPUS_CATEGORIES_CSV = ROOT / "scopus_subjects" / "Scopus_ASJC_Subject_List.csv"
SCOPUS_BRIDGE_LEVEL2 = DATA_RAW / "scopus_bridge_level2.json"
SCOPUS_BRIDGE_DUZELTMELERI = DATA_PROCESSED / "scopus_bridge_duzeltmeleri.json"

YOK_CATEGORIES_CSV = ROOT / "yok_tez_konulari" / "YOK_Konu_Tasnifi.csv"
YOK_BRIDGE_LEVEL2 = DATA_RAW / "yok_bridge_level2.json"
YOK_BRIDGE_DUZELTMELERI = DATA_PROCESSED / "yok_bridge_duzeltmeleri.json"
