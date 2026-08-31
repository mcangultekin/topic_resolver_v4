"""Scopus ASJC (All Science Journal Classification) konu listesi (334) — okuma ve doğrulama."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

from ..paths import SCOPUS_CATEGORIES_CSV

EXPECTED_CATEGORY_COUNT = 334


class ScopusError(ValueError):
    """Scopus verisi beklenen sözleşmeyi ihlal ettiğinde yükseltilir."""


@dataclass(frozen=True)
class ScopusCategory:
    asjc_code: int
    name: str
    broad_area: str


@dataclass(frozen=True)
class ScopusCatalog:
    categories: tuple[ScopusCategory, ...]
    _by_code: dict[int, ScopusCategory]
    _by_name: dict[str, ScopusCategory]

    def __len__(self) -> int:
        return len(self.categories)

    def __iter__(self) -> Iterator[ScopusCategory]:
        return iter(self.categories)

    def __contains__(self, name: str) -> bool:
        return name in self._by_name

    def by_code(self, asjc_code: int) -> ScopusCategory | None:
        return self._by_code.get(asjc_code)

    def by_name(self, name: str) -> ScopusCategory | None:
        return self._by_name.get(name)


def load_categories(path: Path | None = None) -> ScopusCatalog:
    """Scopus ASJC listesini okur; satır sayısını ve kod tekilliğini doğrular."""
    path = path or SCOPUS_CATEGORIES_CSV
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        categories = tuple(
            ScopusCategory(
                asjc_code=int(row["ASJC Code"]),
                name=row["Subject Area Classification"].strip(),
                broad_area=row["Scopus Broad Subject Area"].strip(),
            )
            for row in reader
        )

    if len(categories) != EXPECTED_CATEGORY_COUNT:
        raise ScopusError(f"kategori sayısı beklenenden farklı: {len(categories)}")

    by_code = {c.asjc_code: c for c in categories}
    if len(by_code) != len(categories):
        raise ScopusError("ASJC kodları tekil değil")

    return ScopusCatalog(categories=categories, _by_code=by_code, _by_name={c.name: c for c in categories})
