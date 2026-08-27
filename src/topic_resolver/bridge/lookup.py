"""OpenAlex topic'inden UKOD yaprağına deterministik çeviri.

Köprü `topic_resolver_v2`'de üç aşamalı, üstten alta ve elle kuruldu:
field (26) -> UKOD L1 (23), subfield (252) -> UKOD L2 (230), topic (4516) ->
UKOD yaprağı. Her aşama bir öncekinin kararıyla aday havuzunu daralttı.
Sonuç 4516/4516 kapsama; istatistiksel oylama ya da komşuluk fallback'i yok,
bu yüzden çalışma anında iş bir sözlük aramasından ibaret.

**Devralınan sınırlamalar** (v2'de kaydedilmiş, burada yeniden doğrulanmadı):

- 4516 topic yalnızca 905 farklı UKOD yaprağına düşüyor; yaprakların %68'i
  bu köprüyle hiç üretilemez.
- Bir topic OpenAlex'te beklenmedik bir subfield altındaysa doğru yaprak
  ikinci adımda havuzdan tamamen düşüyor (ör. "Archaeological Research and
  Protection" topic'i "Space and Planetary Science" subfield'i altında).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from ..catalog.ukod import UkodNode, UkodTaxonomy, load_taxonomy
from ..paths import UKOD_BRIDGE_DUZELTMELERI, UKOD_BRIDGE_LEVEL3


class BridgeError(ValueError):
    """Köprü verisi beklenen sözleşmeyi ihlal ettiğinde yükseltilir."""


@dataclass(frozen=True)
class BridgeEntry:
    """Tek bir topic -> yaprak bağı.

    `similarity`, köprü kurulurken adayları sıralayan gömlem benzerliğidir —
    eşleşmenin doğruluğunun ölçüsü değil, yalnızca ne kadar zayıf zeminde
    seçildiğinin göstergesi. Elle düzeltilmiş kayıtlarda anlamını yitirir,
    bu yüzden `duzeltildi` ayrıca taşınır.
    """

    topic_id: str
    leaf_id: int
    similarity: float
    duzeltildi: bool = False


@dataclass(frozen=True)
class UkodBridge:
    entries: dict[str, BridgeEntry]
    taxonomy: UkodTaxonomy

    def __len__(self) -> int:
        return len(self.entries)

    def leaf_for(self, topic_id: str) -> UkodNode | None:
        """Topic'in bağlandığı UKOD yaprağı; köprüde yoksa None."""
        entry = self.entries.get(topic_id)
        return self.taxonomy.require(entry.leaf_id) if entry else None

    def entry_for(self, topic_id: str) -> BridgeEntry | None:
        return self.entries.get(topic_id)

    def reachable_leaf_ids(self) -> frozenset[int]:
        """Bu köprüyle üretilebilen yaprakların kümesi."""
        return frozenset(entry.leaf_id for entry in self.entries.values())


def _short_id(url: str) -> str:
    return url.rsplit("/", 1)[-1]


def load_bridge(
    path: Path | None = None,
    taxonomy: UkodTaxonomy | None = None,
    duzeltmeler: Path | None = None,
    duzeltmeleri_uygula: bool = True,
) -> UkodBridge:
    """Köprü tablosunu okur ve elle düzeltmeleri üzerine uygular.

    Elle denetim 4516/4516 topic için tamamlandı (bkz.
    `experiments/dogrulama_*.py`): 3560 eşleşme düzeltildi, 956'sı denetlenip
    doğru bulundu. Çalışan sistem artık düzeltilmiş köprüyü kullanır.

    `duzeltmeleri_uygula=False` ile devralınan ham tablo yüklenir —
    karşılaştırma ve gerileme kontrolü amaçlıdır.

    Ham tablo (`data/raw/`) hiçbir durumda değiştirilmez; düzeltmeler ayrı bir
    dosyada (`data/processed/`) durur ve yalnızca yükleme sırasında bindirilir.
    """
    path = path or UKOD_BRIDGE_LEVEL3
    taxonomy = taxonomy or load_taxonomy()
    payload = json.loads(path.read_text(encoding="utf-8"))

    entries: dict[str, BridgeEntry] = {}
    for mapping in payload["mappings"]:
        topic_id = _short_id(mapping["topic_id"])
        leaf_id = int(mapping["ukod_leaf_id"])
        node = taxonomy.get(leaf_id)
        if node is None:
            raise BridgeError(f"köprüdeki yaprak taksonomide yok: {leaf_id} ({topic_id})")
        if not node.is_leaf:
            raise BridgeError(f"köprü yaprak olmayan düğüme işaret ediyor: {leaf_id}")
        entries[topic_id] = BridgeEntry(
            topic_id=topic_id, leaf_id=leaf_id, similarity=float(mapping["sim"])
        )

    if not entries:
        raise BridgeError("köprü boş")

    duzeltmeler = UKOD_BRIDGE_DUZELTMELERI if duzeltmeler is None else duzeltmeler
    if duzeltmeleri_uygula and duzeltmeler.exists():
        for kayit in json.loads(duzeltmeler.read_text(encoding="utf-8"))["duzeltmeler"]:
            topic_id = kayit["topic_id"]
            if topic_id not in entries:
                raise BridgeError(f"düzeltme köprüde olmayan topic'e işaret ediyor: {topic_id}")
            leaf_id = int(kayit["yeni_leaf_id"])
            node = taxonomy.get(leaf_id)
            if node is None or not node.is_leaf:
                raise BridgeError(f"düzeltme geçersiz yaprağa işaret ediyor: {leaf_id}")
            entries[topic_id] = BridgeEntry(
                topic_id=topic_id, leaf_id=leaf_id, similarity=float("nan"), duzeltildi=True
            )

    return UkodBridge(entries=entries, taxonomy=taxonomy)
