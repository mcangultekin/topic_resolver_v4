"""OpenAlex topic'inden UKOD L2 düğümüne çeviri (sıfırdan kurulan köprü).

Önceki UKOD köprüsünden (`lookup.py`, `data/raw/ukod_bridge_level3.json`)
tamamen bağımsız. WoS/Scopus/YÖK köprülerindeki kalıbın aynısı: taban katman
subfield->L2 (245 subfield, `ukod_koprusu/subfield_l2_reviewed.json`) her
topic'e yayılır; büyük/karışık subfield'lerin topic seviyesinde elle
doğrulanmış düzeltmesi (henüz üretilmedi) yükleme sırasında üzerine binecek.

Şu an sadece L2 seviyesine kadar iniyor — L3 (yaprak) seviyesine inme kararı
henüz verilmedi.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from ..catalog.ukod import UkodNode, UkodTaxonomy, load_taxonomy
from ..paths import DATA_PROCESSED, DATA_RAW


class UkodBridgeError(ValueError):
    """UKOD köprü verisi beklenen sözleşmeyi ihlal ettiğinde yükseltilir."""


UKOD_BRIDGE_LEVEL2 = DATA_RAW / "ukod_bridge_level2.json"
UKOD_BRIDGE_DUZELTMELERI2 = DATA_PROCESSED / "ukod_bridge_duzeltmeleri2.json"


@dataclass(frozen=True)
class UkodBridgeEntry:
    topic_id: str
    l2_id: int
    belirsiz: bool = False
    duzeltildi: bool = False


@dataclass(frozen=True)
class UkodBridge:
    entries: dict[str, UkodBridgeEntry]
    taxonomy: UkodTaxonomy

    def __len__(self) -> int:
        return len(self.entries)

    def node_for(self, topic_id: str) -> UkodNode | None:
        """Topic'in bağlandığı UKOD L2 düğümü; köprüde yoksa None."""
        entry = self.entries.get(topic_id)
        return self.taxonomy.require(entry.l2_id) if entry else None

    def entry_for(self, topic_id: str) -> UkodBridgeEntry | None:
        return self.entries.get(topic_id)


def load_ukod_bridge(
    path: Path | None = None,
    taxonomy: UkodTaxonomy | None = None,
    duzeltmeler: Path | None = None,
    duzeltmeleri_uygula: bool = True,
) -> UkodBridge:
    """Taban köprüyü okur ve varsa elle düzeltmeleri üzerine uygular."""
    path = path or UKOD_BRIDGE_LEVEL2
    taxonomy = taxonomy or load_taxonomy()
    payload = json.loads(path.read_text(encoding="utf-8"))

    entries: dict[str, UkodBridgeEntry] = {}
    for mapping in payload["mappings"]:
        topic_id = mapping["topic_id"]
        l2_id = int(mapping["l2_id"])
        node = taxonomy.get(l2_id)
        if node is None or node.level != 2:
            raise UkodBridgeError(f"köprüdeki düğüm L2 değil: {l2_id} ({topic_id})")
        entries[topic_id] = UkodBridgeEntry(topic_id=topic_id, l2_id=l2_id)

    if not entries:
        raise UkodBridgeError("köprü boş")

    duzeltmeler = UKOD_BRIDGE_DUZELTMELERI2 if duzeltmeler is None else duzeltmeler
    if duzeltmeleri_uygula and duzeltmeler.exists():
        for kayit in json.loads(duzeltmeler.read_text(encoding="utf-8"))["duzeltmeler"]:
            topic_id = kayit["topic_id"]
            if topic_id not in entries:
                raise UkodBridgeError(f"düzeltme köprüde olmayan topic'e işaret ediyor: {topic_id}")
            hedef_id = int(kayit["yeni_id"])
            node = taxonomy.get(hedef_id)
            if node is None or node.level not in (2, 3):
                raise UkodBridgeError(f"düzeltme geçersiz düğüme işaret ediyor: {hedef_id}")
            entries[topic_id] = UkodBridgeEntry(
                topic_id=topic_id,
                l2_id=hedef_id,
                belirsiz=bool(kayit.get("belirsiz", False)),
                duzeltildi=True,
            )

    return UkodBridge(entries=entries, taxonomy=taxonomy)
