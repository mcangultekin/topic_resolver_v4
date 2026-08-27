"""UKOD taksonomisi (23 L1 / 230 L2 / 2856 L3-yaprak) — okuma ve doğrulama."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

from ..paths import UKOD_NODES

EXPECTED_LEVEL_COUNTS = {1: 23, 2: 230, 3: 2856}


class UkodError(ValueError):
    """UKOD verisi beklenen sözleşmeyi ihlal ettiğinde yükseltilir."""


@dataclass(frozen=True)
class UkodNode:
    """Taksonomideki tek bir düğüm. Seviye 3 yapraktır."""

    node_id: int
    level: int
    tr: str
    en: str | None
    parent_id: int | None
    path_tr: tuple[str, ...]
    path_en: tuple[str, ...]

    @property
    def is_leaf(self) -> bool:
        return self.level == 3


@dataclass(frozen=True)
class UkodTaxonomy:
    nodes: tuple[UkodNode, ...]
    _by_id: dict[int, UkodNode]

    def __len__(self) -> int:
        return len(self.nodes)

    def __iter__(self) -> Iterator[UkodNode]:
        return iter(self.nodes)

    def get(self, node_id: int) -> UkodNode | None:
        return self._by_id.get(node_id)

    def require(self, node_id: int) -> UkodNode:
        node = self._by_id.get(node_id)
        if node is None:
            raise UkodError(f"UKOD düğümü yok: {node_id}")
        return node

    def leaves(self) -> tuple[UkodNode, ...]:
        return tuple(node for node in self.nodes if node.is_leaf)


def load_taxonomy(path: Path | None = None) -> UkodTaxonomy:
    """Düğümleri okur; seviye dağılımını ve id tekilliğini doğrular."""
    path = path or UKOD_NODES
    records = json.loads(path.read_text(encoding="utf-8"))

    nodes = tuple(
        UkodNode(
            node_id=int(record["id"]),
            level=int(record["level"]),
            tr=record["tr"],
            en=record.get("en"),
            parent_id=record.get("parent_id"),
            path_tr=tuple(record.get("path_tr") or ()),
            path_en=tuple(record.get("path_en") or ()),
        )
        for record in records
    )

    by_id = {node.node_id: node for node in nodes}
    if len(by_id) != len(nodes):
        raise UkodError("UKOD id'leri tekil değil")

    counts: dict[int, int] = {}
    for node in nodes:
        counts[node.level] = counts.get(node.level, 0) + 1
    if counts != EXPECTED_LEVEL_COUNTS:
        raise UkodError(f"seviye dağılımı beklenenden farklı: {counts}")

    return UkodTaxonomy(nodes=nodes, _by_id=by_id)
