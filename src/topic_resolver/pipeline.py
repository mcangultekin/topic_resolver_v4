"""Uçtan uca çözümleme: başlık + özet -> OpenAlex topic'leri -> UKOD yaprakları."""

from __future__ import annotations

from dataclasses import dataclass

from .bridge.lookup import UkodBridge, load_bridge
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
class Resolution:
    topics: tuple[TopicHit, ...]
    ukod: tuple[UkodHit, ...]


@dataclass
class Pipeline:
    """Bir topic bulucuyu köprüyle birleştirir.

    Bulucu takılabilir: aynı arayüzü uygulayan her yöntem buraya verilebilir,
    köprü tarafı değişmez.
    """

    resolver: TopicResolver
    catalog: OpenAlexCatalog | None = None
    bridge: UkodBridge | None = None

    def __post_init__(self) -> None:
        self._catalog = self.catalog or load_catalog()
        self._bridge = self.bridge or load_bridge()

    def resolve(
        self,
        title: str | None,
        abstract: str | None,
        top_k: int = 10,
        ukod_k: int = 5,
    ) -> Resolution:
        predictions = self.resolver.resolve(title, abstract, top_k=top_k)
        topics = tuple(
            TopicHit(
                topic=self._catalog.require(prediction.topic_id),
                score=prediction.score,
                leaf=self._bridge.leaf_for(prediction.topic_id),
            )
            for prediction in predictions
        )
        return Resolution(topics=topics, ukod=self._rank_ukod(predictions, ukod_k))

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
            leaf = self._bridge.leaf_for(prediction.topic_id)
            if leaf is None:
                continue
            support[leaf.node_id] = support.get(leaf.node_id, 0) + 1
            if prediction.score > best.get(leaf.node_id, float("-inf")):
                best[leaf.node_id] = prediction.score

        ranked = sorted(best.items(), key=lambda item: -item[1])[:ukod_k]
        return tuple(
            UkodHit(
                leaf=self._bridge.taxonomy.require(leaf_id),
                score=score,
                support=support[leaf_id],
            )
            for leaf_id, score in ranked
        )
