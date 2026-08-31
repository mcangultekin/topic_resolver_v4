"""OpenAlex topic'inden WoS Subject Category'sine çeviri.

UKOD köprüsündeki kalıbın aynısı (bkz. `lookup.py`): taban katman
subfield->WoS (245 subfield, `SUBFIELD_TO_WOS`) tek tek dict aramasıyla her
topic'e yayılır; bazı subfield'ler birden fazla WoS kategorisine karşılık
geldiği için topic seviyesinde elle doğrulanmış 407 kayıtlık düzeltme katmanı
yükleme sırasında üzerine biner (bkz. `wos_subject_categories/build_wos_bridge.py`).

Ham taban dosya (`data/raw/wos_bridge_level2.json`) hiçbir durumda
değiştirilmez; düzeltmeler ayrı dosyada durur.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from ..catalog.wos import WosCatalog, load_categories
from ..paths import WOS_BRIDGE_DUZELTMELERI, WOS_BRIDGE_LEVEL2


class WosBridgeError(ValueError):
    """WoS köprü verisi beklenen sözleşmeyi ihlal ettiğinde yükseltilir."""


@dataclass(frozen=True)
class WosBridgeEntry:
    topic_id: str
    wos_category: str
    belirsiz: bool = False
    duzeltildi: bool = False


@dataclass(frozen=True)
class WosBridge:
    entries: dict[str, WosBridgeEntry]
    categories: WosCatalog

    def __len__(self) -> int:
        return len(self.entries)

    def category_for(self, topic_id: str) -> str | None:
        entry = self.entries.get(topic_id)
        return entry.wos_category if entry else None

    def entry_for(self, topic_id: str) -> WosBridgeEntry | None:
        return self.entries.get(topic_id)


def load_wos_bridge(
    path: Path | None = None,
    categories: WosCatalog | None = None,
    duzeltmeler: Path | None = None,
    duzeltmeleri_uygula: bool = True,
) -> WosBridge:
    """Taban köprüyü okur ve elle düzeltmeleri üzerine uygular."""
    path = path or WOS_BRIDGE_LEVEL2
    categories = categories or load_categories()
    payload = json.loads(path.read_text(encoding="utf-8"))

    entries: dict[str, WosBridgeEntry] = {}
    for mapping in payload["mappings"]:
        topic_id = mapping["topic_id"]
        category = mapping["wos_category"]
        if category not in categories:
            raise WosBridgeError(f"köprüdeki kategori WoS listesinde yok: {category} ({topic_id})")
        entries[topic_id] = WosBridgeEntry(topic_id=topic_id, wos_category=category)

    if not entries:
        raise WosBridgeError("köprü boş")

    duzeltmeler = WOS_BRIDGE_DUZELTMELERI if duzeltmeler is None else duzeltmeler
    if duzeltmeleri_uygula and duzeltmeler.exists():
        for kayit in json.loads(duzeltmeler.read_text(encoding="utf-8"))["duzeltmeler"]:
            topic_id = kayit["topic_id"]
            if topic_id not in entries:
                raise WosBridgeError(f"düzeltme köprüde olmayan topic'e işaret ediyor: {topic_id}")
            category = kayit["yeni_wos_category"]
            if category not in categories:
                raise WosBridgeError(f"düzeltme geçersiz kategoriye işaret ediyor: {category}")
            entries[topic_id] = WosBridgeEntry(
                topic_id=topic_id,
                wos_category=category,
                belirsiz=bool(kayit.get("belirsiz", False)),
                duzeltildi=True,
            )

    return WosBridge(entries=entries, categories=categories)
