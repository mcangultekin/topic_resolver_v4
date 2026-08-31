"""YÖK Ulusal Tez Merkezi konu tasnifi (194) — okuma ve doğrulama."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

from ..paths import YOK_CATEGORIES_CSV

EXPECTED_CATEGORY_COUNT = 194


class YokError(ValueError):
    """YÖK verisi beklenen sözleşmeyi ihlal ettiğinde yükseltilir."""


@dataclass(frozen=True)
class YokCategory:
    kod: int
    tr: str
    en: str


@dataclass(frozen=True)
class YokCatalog:
    categories: tuple[YokCategory, ...]
    _by_kod: dict[int, YokCategory]

    def __len__(self) -> int:
        return len(self.categories)

    def __iter__(self) -> Iterator[YokCategory]:
        return iter(self.categories)

    def by_kod(self, kod: int) -> YokCategory | None:
        return self._by_kod.get(kod)


def load_categories(path: Path | None = None) -> YokCatalog:
    """YÖK konu tasnifini okur; satır sayısını ve kod tekilliğini doğrular."""
    path = path or YOK_CATEGORIES_CSV
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        categories = tuple(
            YokCategory(kod=int(row["kod"]), tr=row["tr"].strip(), en=row["en"].strip())
            for row in reader
        )

    if len(categories) != EXPECTED_CATEGORY_COUNT:
        raise YokError(f"kategori sayısı beklenenden farklı: {len(categories)}")

    by_kod = {c.kod: c for c in categories}
    if len(by_kod) != len(categories):
        raise YokError("YÖK kodları tekil değil")

    return YokCatalog(categories=categories, _by_kod=by_kod)
