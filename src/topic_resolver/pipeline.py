"""Uçtan uca çözümleme: başlık + özet -> OpenAlex topic'leri -> UKOD yaprakları."""

from __future__ import annotations

from dataclasses import dataclass

from .bridge.scopus_lookup import ScopusBridge, load_scopus_bridge
from .bridge.ukod_lookup import UkodBridge, load_ukod_bridge
from .bridge.wos_lookup import WosBridge, load_wos_bridge
from .bridge.yok_lookup import YokBridge, load_yok_bridge
from .catalog.openalex import OpenAlexCatalog, Topic, load_catalog
from .catalog.ukod import UkodNode
from .topics.base import TopicPrediction, TopicResolver


@dataclass(frozen=True)
class TopicHit:
    """Bir OpenAlex tahmini ve karşılık gelen UKOD yaprağı."""

    topic: Topic
    score: float
    leaf: UkodNode | None


@dataclass(frozen=True)
class UkodHit:
    """Sıralanmış bir UKOD yaprağı önerisi."""

    leaf: UkodNode
    score: float
    support: int  # kaç OpenAlex tahmininin bu yaprağa düştüğü


@dataclass(frozen=True)
class WosHit:
    """Sıralanmış bir WoS Subject Category önerisi."""

    category: str
    score: float
    support: int  # kaç OpenAlex tahmininin bu kategoriye düştüğü
    belirsiz: bool


@dataclass(frozen=True)
class ScopusHit:
    """Sıralanmış bir Scopus ASJC konu önerisi."""

    category: str
    asjc_code: int
    score: float
    support: int  # kaç OpenAlex tahmininin bu kategoriye düştüğü
    belirsiz: bool


@dataclass(frozen=True)
class YokHit:
    """Sıralanmış bir YÖK konu tasnifi önerisi."""

    tr: str
    en: str
    kod: int
    score: float
    support: int  # kaç OpenAlex tahmininin bu kategoriye düştüğü
    belirsiz: bool


@dataclass(frozen=True)
class Resolution:
    topics: tuple[TopicHit, ...]
    ukod: tuple[UkodHit, ...]
    wos: tuple[WosHit, ...]
    scopus: tuple[ScopusHit, ...]
    yok: tuple[YokHit, ...]


@dataclass
class Pipeline:
    """Bir topic bulucuyu köprüyle birleştirir.

    Bulucu takılabilir: aynı arayüzü uygulayan her yöntem buraya verilebilir,
    köprü tarafı değişmez.
    """

    resolver: TopicResolver
    catalog: OpenAlexCatalog | None = None
    bridge: UkodBridge | None = None
    wos_bridge: WosBridge | None = None
    scopus_bridge: ScopusBridge | None = None
    yok_bridge: YokBridge | None = None

    def __post_init__(self) -> None:
        self._catalog = self.catalog or load_catalog()
        self._bridge = self.bridge or load_ukod_bridge()
        self._wos_bridge = self.wos_bridge or load_wos_bridge()
        self._scopus_bridge = self.scopus_bridge or load_scopus_bridge()
        self._yok_bridge = self.yok_bridge or load_yok_bridge()

    def resolve(
        self,
        title: str | None,
        abstract: str | None,
        top_k: int = 10,
        ukod_k: int = 5,
        wos_k: int = 5,
        scopus_k: int = 5,
        yok_k: int = 5,
    ) -> Resolution:
        predictions = self.resolver.resolve(title, abstract, top_k=top_k)
        topics = tuple(
            TopicHit(
                topic=self._catalog.require(prediction.topic_id),
                score=prediction.score,
                leaf=self._bridge.node_for(prediction.topic_id),
            )
            for prediction in predictions
        )
        return Resolution(
            topics=topics,
            ukod=self._rank_ukod(predictions, ukod_k),
            wos=self._rank_wos(predictions, wos_k),
            scopus=self._rank_scopus(predictions, scopus_k),
            yok=self._rank_yok(predictions, yok_k),
        )

    def _rank_ukod(self, predictions: tuple[TopicPrediction, ...], ukod_k: int) -> tuple[UkodHit, ...]:
        """Yaprakları, o yaprağa düşen EN YÜKSEK topic skoruna göre sıralar.

        Skorlar toplanmaz. Toplamak, aynı yaprağa düşen çok sayıda zayıf
        tahminin tek bir güçlü tahmini geçmesine yol açıyor ve bulucunun kendi
        güven sırasını bozuyor. Kaç tahminin aynı yaprağa düştüğü `support`
        alanında ayrıca taşınır ama sıralamayı etkilemez.
        """
        best: dict[int, float] = {}
        support: dict[int, int] = {}
        for prediction in predictions:
            node = self._bridge.node_for(prediction.topic_id)
            if node is None:
                continue
            support[node.node_id] = support.get(node.node_id, 0) + 1
            if prediction.score > best.get(node.node_id, float("-inf")):
                best[node.node_id] = prediction.score

        ranked = sorted(best.items(), key=lambda item: -item[1])[:ukod_k]
        return tuple(
            UkodHit(
                leaf=self._bridge.taxonomy.require(node_id),
                score=score,
                support=support[node_id],
            )
            for node_id, score in ranked
        )

    def _rank_wos(self, predictions: tuple[TopicPrediction, ...], wos_k: int) -> tuple[WosHit, ...]:
        """WoS kategorilerini, o kategoriye düşen EN YÜKSEK topic skoruna göre sıralar.

        `_rank_ukod` ile aynı mantık: skorlar toplanmaz, `support` ayrıca taşınır.
        """
        best: dict[str, float] = {}
        support: dict[str, int] = {}
        belirsiz: dict[str, bool] = {}
        for prediction in predictions:
            entry = self._wos_bridge.entry_for(prediction.topic_id)
            if entry is None:
                continue
            category = entry.wos_category
            support[category] = support.get(category, 0) + 1
            belirsiz[category] = belirsiz.get(category, False) or entry.belirsiz
            if prediction.score > best.get(category, float("-inf")):
                best[category] = prediction.score

        ranked = sorted(best.items(), key=lambda item: -item[1])[:wos_k]
        return tuple(
            WosHit(category=category, score=score, support=support[category], belirsiz=belirsiz[category])
            for category, score in ranked
        )

    def _rank_scopus(self, predictions: tuple[TopicPrediction, ...], scopus_k: int) -> tuple[ScopusHit, ...]:
        """Scopus ASJC konularını, o konuya düşen EN YÜKSEK topic skoruna göre sıralar.

        `_rank_wos` ile aynı mantık: skorlar toplanmaz, `support` ayrıca taşınır.
        """
        best: dict[int, float] = {}
        support: dict[int, int] = {}
        belirsiz: dict[int, bool] = {}
        for prediction in predictions:
            entry = self._scopus_bridge.entry_for(prediction.topic_id)
            if entry is None:
                continue
            code = entry.asjc_code
            support[code] = support.get(code, 0) + 1
            belirsiz[code] = belirsiz.get(code, False) or entry.belirsiz
            if prediction.score > best.get(code, float("-inf")):
                best[code] = prediction.score

        ranked = sorted(best.items(), key=lambda item: -item[1])[:scopus_k]
        return tuple(
            ScopusHit(
                category=self._scopus_bridge.categories.by_code(code).name,
                asjc_code=code,
                score=score,
                support=support[code],
                belirsiz=belirsiz[code],
            )
            for code, score in ranked
        )

    def _rank_yok(self, predictions: tuple[TopicPrediction, ...], yok_k: int) -> tuple[YokHit, ...]:
        """YÖK konularını, o konuya düşen EN YÜKSEK topic skoruna göre sıralar.

        `_rank_wos`/`_rank_scopus` ile aynı mantık: skorlar toplanmaz, `support` ayrıca taşınır.
        """
        best: dict[int, float] = {}
        support: dict[int, int] = {}
        belirsiz: dict[int, bool] = {}
        for prediction in predictions:
            entry = self._yok_bridge.entry_for(prediction.topic_id)
            if entry is None:
                continue
            kod = entry.kod
            support[kod] = support.get(kod, 0) + 1
            belirsiz[kod] = belirsiz.get(kod, False) or entry.belirsiz
            if prediction.score > best.get(kod, float("-inf")):
                best[kod] = prediction.score

        ranked = sorted(best.items(), key=lambda item: -item[1])[:yok_k]
        return tuple(
            YokHit(
                tr=self._yok_bridge.categories.by_kod(kod).tr,
                en=self._yok_bridge.categories.by_kod(kod).en,
                kod=kod,
                score=score,
                support=support[kod],
                belirsiz=belirsiz[kod],
            )
            for kod, score in ranked
        )
