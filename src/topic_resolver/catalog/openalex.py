"""OpenAlex topic kataloğu (4516 topic) — okuma ve doğrulama."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

from ..paths import OPENALEX_TOPICS

EXPECTED_TOPIC_COUNT = 4516


class CatalogError(ValueError):
    """Katalog beklenen sözleşmeyi ihlal ettiğinde yükseltilir."""


@dataclass(frozen=True)
class TaxonomyNode:
    """Bir domain, field veya subfield kaydı."""

    node_id: str
    display_name: str


@dataclass(frozen=True)
class Topic:
    """Tek bir OpenAlex topic'i.

    `topic_id` kısa biçimdedir ("T10001"), tam URL değil — köprü tabloları ve
    model etiketleriyle karşılaştırma hep bu biçim üzerinden yapılır.
    """

    topic_id: str
    display_name: str
    description: str
    keywords: tuple[str, ...]
    domain: TaxonomyNode
    field: TaxonomyNode
    subfield: TaxonomyNode
    works_count: int
    wikipedia_url: str | None


@dataclass(frozen=True)
class OpenAlexCatalog:
    """Tüm topic'ler; id ile erişim için sözlük tutar."""

    topics: tuple[Topic, ...]
    _by_id: dict[str, Topic]

    def __len__(self) -> int:
        return len(self.topics)

    def __iter__(self) -> Iterator[Topic]:
        return iter(self.topics)

    def __contains__(self, topic_id: str) -> bool:
        return topic_id in self._by_id

    def get(self, topic_id: str) -> Topic | None:
        return self._by_id.get(topic_id)

    def require(self, topic_id: str) -> Topic:
        topic = self._by_id.get(topic_id)
        if topic is None:
            raise CatalogError(f"katalogda yok: {topic_id}")
        return topic


def _short_id(url: str) -> str:
    """'https://openalex.org/T10001' -> 'T10001'."""
    return url.rsplit("/", 1)[-1]


def _node(payload: dict) -> TaxonomyNode:
    return TaxonomyNode(node_id=_short_id(payload["id"]), display_name=payload["display_name"])


def load_catalog(path: Path | None = None) -> OpenAlexCatalog:
    """Ham snapshot'ı okur; topic sayısını ve id tekilliğini doğrular."""
    path = path or OPENALEX_TOPICS
    records = json.loads(path.read_text(encoding="utf-8"))

    topics = tuple(
        Topic(
            topic_id=_short_id(record["id"]),
            display_name=record["display_name"],
            description=record.get("description") or "",
            keywords=tuple(record.get("keywords") or ()),
            domain=_node(record["domain"]),
            field=_node(record["field"]),
            subfield=_node(record["subfield"]),
            works_count=int(record.get("works_count") or 0),
            wikipedia_url=(record.get("ids") or {}).get("wikipedia"),
        )
        for record in records
    )

    by_id = {topic.topic_id: topic for topic in topics}
    if len(by_id) != len(topics):
        raise CatalogError("topic id'leri tekil değil")
    if len(topics) != EXPECTED_TOPIC_COUNT:
        raise CatalogError(f"{EXPECTED_TOPIC_COUNT} topic bekleniyordu, {len(topics)} bulundu")

    return OpenAlexCatalog(topics=topics, _by_id=by_id)
