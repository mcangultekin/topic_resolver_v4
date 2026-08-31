"""OpenAlex topic'inden Scopus ASJC konusuna çeviri.

UKOD/WoS köprülerindeki kalıbın aynısı: taban katman subfield adının Scopus
listesindeki birebir karşılığından her topic'e yayılır (bkz.
`scopus_subjects/build_scopus_bridge.py`). Şimdilik topic seviyesinde elle
düzeltme gerekmedi (isim eşleşmesi zaten spesifik); `duzeltmeler` dosyası
varsa WoS köprüsündeki gibi üzerine biner, henüz üretilmedi.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from ..catalog.scopus import ScopusCatalog, load_categories
from ..paths import SCOPUS_BRIDGE_DUZELTMELERI, SCOPUS_BRIDGE_LEVEL2


class ScopusBridgeError(ValueError):
    """Scopus köprü verisi beklenen sözleşmeyi ihlal ettiğinde yükseltilir."""


@dataclass(frozen=True)
class ScopusBridgeEntry:
    topic_id: str
    asjc_code: int
    category: str
    belirsiz: bool = False
    duzeltildi: bool = False


@dataclass(frozen=True)
class ScopusBridge:
    entries: dict[str, ScopusBridgeEntry]
    categories: ScopusCatalog

    def __len__(self) -> int:
        return len(self.entries)

    def category_for(self, topic_id: str) -> str | None:
        entry = self.entries.get(topic_id)
        return entry.category if entry else None

    def entry_for(self, topic_id: str) -> ScopusBridgeEntry | None:
        return self.entries.get(topic_id)


def load_scopus_bridge(
    path: Path | None = None,
    categories: ScopusCatalog | None = None,
    duzeltmeler: Path | None = None,
    duzeltmeleri_uygula: bool = True,
) -> ScopusBridge:
    """Taban köprüyü okur; varsa elle düzeltmeleri üzerine uygular."""
    path = path or SCOPUS_BRIDGE_LEVEL2
    categories = categories or load_categories()
    payload = json.loads(path.read_text(encoding="utf-8"))

    entries: dict[str, ScopusBridgeEntry] = {}
    for mapping in payload["mappings"]:
        topic_id = mapping["topic_id"]
        asjc_code = int(mapping["scopus_asjc_code"])
        row = categories.by_code(asjc_code)
        if row is None or row.name != mapping["scopus_category"]:
            raise ScopusBridgeError(f"köprüdeki ASJC kodu listeyle uyuşmuyor: {asjc_code} ({topic_id})")
        entries[topic_id] = ScopusBridgeEntry(topic_id=topic_id, asjc_code=asjc_code, category=row.name)

    if not entries:
        raise ScopusBridgeError("köprü boş")

    duzeltmeler = SCOPUS_BRIDGE_DUZELTMELERI if duzeltmeler is None else duzeltmeler
    if duzeltmeleri_uygula and duzeltmeler.exists():
        for kayit in json.loads(duzeltmeler.read_text(encoding="utf-8"))["duzeltmeler"]:
            topic_id = kayit["topic_id"]
            if topic_id not in entries:
                raise ScopusBridgeError(f"düzeltme köprüde olmayan topic'e işaret ediyor: {topic_id}")
            asjc_code = int(kayit["yeni_asjc_code"])
            row = categories.by_code(asjc_code)
            if row is None:
                raise ScopusBridgeError(f"düzeltme geçersiz ASJC koduna işaret ediyor: {asjc_code}")
            entries[topic_id] = ScopusBridgeEntry(
                topic_id=topic_id,
                asjc_code=asjc_code,
                category=row.name,
                belirsiz=bool(kayit.get("belirsiz", False)),
                duzeltildi=True,
            )

    return ScopusBridge(entries=entries, categories=categories)
