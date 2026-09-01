"""OpenAlex topic'inden UKOD L3 yaprağına çeviri (sıfırdan kurulan köprü).

Önceki UKOD köprüsünden (`lookup.py`, `data/raw/ukod_bridge_level3.json`)
tamamen bağımsız. WoS/Scopus/YÖK köprülerindeki kalıbın aynısı: taban katman
subfield->L2 (245 subfield, `ukod_koprusu/subfield_l2_reviewed.json`) her
topic'e yayılır; büyük/karışık subfield'lerin topic seviyesinde elle
doğrulanmış düzeltmesi (henüz üretilmedi) yükleme sırasında üzerine binecek.

Nihai L3 inceleme köprüsü mevcutsa onu kullanır; yoksa geriye uyumluluk için
mevcut L2 taban+düzeltme köprüsünü yükler.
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
UKOD_BRIDGE_LEVEL3_REVIEWED = DATA_PROCESSED / "ukod_bridge_level3_reviewed.json"


@dataclass(frozen=True)
class UkodBridgeEntry:
    topic_id: str
    l2_id: int
    l3_id: int | None = None
    belirsiz: bool = False
    duzeltildi: bool = False


@dataclass(frozen=True)
class UkodBridge:
    entries: dict[str, UkodBridgeEntry]
    taxonomy: UkodTaxonomy

    def __len__(self) -> int:
        return len(self.entries)

    def node_for(self, topic_id: str) -> UkodNode | None:
        """Topic'in bağlandığı en spesifik UKOD düğümü; köprüde yoksa None."""
        entry = self.entries.get(topic_id)
        if entry is None:
            return None
        return self.taxonomy.require(entry.l3_id if entry.l3_id is not None else entry.l2_id)

    def entry_for(self, topic_id: str) -> UkodBridgeEntry | None:
        return self.entries.get(topic_id)


def load_ukod_bridge(
    path: Path | None = None,
    taxonomy: UkodTaxonomy | None = None,
    duzeltmeler: Path | None = None,
    duzeltmeleri_uygula: bool = True,
) -> UkodBridge:
    """Taban köprüyü okur ve varsa elle düzeltmeleri üzerine uygular."""
    taxonomy = taxonomy or load_taxonomy()
    # Varsayılan çağrıda, tamamlanmış L3 köprüsünü L2 fallback'inin önüne al.
    if path is None and duzeltmeleri_uygula and UKOD_BRIDGE_LEVEL3_REVIEWED.exists():
        payload = json.loads(UKOD_BRIDGE_LEVEL3_REVIEWED.read_text(encoding="utf-8"))
        entries: dict[str, UkodBridgeEntry] = {}
        for mapping in payload["mappings"]:
            topic_id = mapping["topic_id"]
            l2_id = int(mapping["l2_id"])
            l3_id = int(mapping["l3_id"])
            l2 = taxonomy.get(l2_id)
            l3 = taxonomy.get(l3_id)
            if l2 is None or l2.level != 2 or l3 is None or not l3.is_leaf or l3.parent_id != l2_id:
                raise UkodBridgeError(f"nihai L3 köprü kaydı geçersiz: {topic_id}")
            entries[topic_id] = UkodBridgeEntry(topic_id=topic_id, l2_id=l2_id, l3_id=l3_id)
        if not entries:
            raise UkodBridgeError("nihai L3 köprü boş")
        return UkodBridge(entries=entries, taxonomy=taxonomy)

    path = path or UKOD_BRIDGE_LEVEL2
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
