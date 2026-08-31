"""OpenAlex topic'inden YÖK Tez Merkezi konu tasnifine çeviri.

UKOD/WoS/Scopus köprülerindeki kalıbın aynısı: taban katman subfield->YÖK
(245 subfield, `yok_subfield_reviewed.json`) her topic'e yayılır; Sociology
and Political Science / Political Science and International Relations
subfield'leri için topic seviyesinde elle doğrulanmış 342 kayıtlık düzeltme
katmanı yükleme sırasında üzerine biner (bkz.
`yok_tez_konulari/build_yok_bridge.py`).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from ..catalog.yok import YokCatalog, load_categories
from ..paths import YOK_BRIDGE_DUZELTMELERI, YOK_BRIDGE_LEVEL2


class YokBridgeError(ValueError):
    """YÖK köprü verisi beklenen sözleşmeyi ihlal ettiğinde yükseltilir."""


@dataclass(frozen=True)
class YokBridgeEntry:
    topic_id: str
    kod: int
    tr: str
    en: str
    belirsiz: bool = False
    duzeltildi: bool = False


@dataclass(frozen=True)
class YokBridge:
    entries: dict[str, YokBridgeEntry]
    categories: YokCatalog

    def __len__(self) -> int:
        return len(self.entries)

    def entry_for(self, topic_id: str) -> YokBridgeEntry | None:
        return self.entries.get(topic_id)


def load_yok_bridge(
    path: Path | None = None,
    categories: YokCatalog | None = None,
    duzeltmeler: Path | None = None,
    duzeltmeleri_uygula: bool = True,
) -> YokBridge:
    """Taban köprüyü okur ve elle düzeltmeleri üzerine uygular."""
    path = path or YOK_BRIDGE_LEVEL2
    categories = categories or load_categories()
    payload = json.loads(path.read_text(encoding="utf-8"))

    entries: dict[str, YokBridgeEntry] = {}
    for mapping in payload["mappings"]:
        topic_id = mapping["topic_id"]
        kod = mapping["yok_kod"]
        row = categories.by_kod(kod)
        if row is None or row.tr != mapping["yok_tr"] or row.en != mapping["yok_en"]:
            raise YokBridgeError(f"köprüdeki YÖK kodu listeyle uyuşmuyor: {kod} ({topic_id})")
        entries[topic_id] = YokBridgeEntry(topic_id=topic_id, kod=kod, tr=row.tr, en=row.en)

    if not entries:
        raise YokBridgeError("köprü boş")

    duzeltmeler = YOK_BRIDGE_DUZELTMELERI if duzeltmeler is None else duzeltmeler
    if duzeltmeleri_uygula and duzeltmeler.exists():
        for kayit in json.loads(duzeltmeler.read_text(encoding="utf-8"))["duzeltmeler"]:
            topic_id = kayit["topic_id"]
            if topic_id not in entries:
                raise YokBridgeError(f"düzeltme köprüde olmayan topic'e işaret ediyor: {topic_id}")
            kod = kayit["yeni_yok_kod"]
            row = categories.by_kod(kod)
            if row is None:
                raise YokBridgeError(f"düzeltme geçersiz YÖK koduna işaret ediyor: {kod}")
            entries[topic_id] = YokBridgeEntry(
                topic_id=topic_id,
                kod=kod,
                tr=row.tr,
                en=row.en,
                belirsiz=bool(kayit.get("belirsiz", False)),
                duzeltildi=True,
            )

    return YokBridge(entries=entries, categories=categories)
