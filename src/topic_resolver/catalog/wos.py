"""Web of Science Core Collection Subject Category listesi (254) — okuma ve doğrulama."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

from ..paths import WOS_CATEGORIES_CSV

EXPECTED_CATEGORY_COUNT = 254


class WosError(ValueError):
    """WoS verisi beklenen sözleşmeyi ihlal ettiğinde yükseltilir."""


@dataclass(frozen=True)
class WosCatalog:
    categories: tuple[str, ...]
    _set: frozenset[str]

    def __len__(self) -> int:
        return len(self.categories)

    def __iter__(self) -> Iterator[str]:
        return iter(self.categories)

    def __contains__(self, category: str) -> bool:
        return category in self._set


def load_categories(path: Path | None = None) -> WosCatalog:
    """WoS kategori listesini okur; satır sayısını ve tekilliği doğrular."""
    path = path or WOS_CATEGORIES_CSV
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        if header[0].strip() != "WoS Subject Category":
            raise WosError(f"beklenmeyen başlık: {header[0]!r}")
        categories = tuple(row[0].strip() for row in reader if row and row[0].strip())

    if len(categories) != EXPECTED_CATEGORY_COUNT:
        raise WosError(f"kategori sayısı beklenenden farklı: {len(categories)}")
    unique = frozenset(categories)
    if len(unique) != len(categories):
        raise WosError("WoS kategorileri tekil değil")

    return WosCatalog(categories=categories, _set=unique)
