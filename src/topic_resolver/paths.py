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
