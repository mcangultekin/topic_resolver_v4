#!/usr/bin/env python3
"""Komut satırından tek bir makaleyi çözümler.

Kullanım:
    .venv/bin/python scripts/resolve.py --baslik "..." --ozet "..."
    .venv/bin/python scripts/resolve.py --ozet-dosya makale.txt
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

# Her şey çevrimdışı çalışır; modeller HF önbelleğinden gelir.
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

from topic_resolver.pipeline import Pipeline  # noqa: E402
from topic_resolver.topics.openalex_model import OpenAlexModelResolver  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Makale -> OpenAlex topic + UKOD yaprağı")
    parser.add_argument("--baslik", default=None, help="Makale başlığı")
    parser.add_argument("--ozet", default=None, help="Makale özeti")
    parser.add_argument("--ozet-dosya", type=Path, default=None, help="Özeti bir dosyadan oku")
    parser.add_argument("--topic-k", type=int, default=10, help="Gösterilecek OpenAlex tahmini")
    parser.add_argument("--ukod-k", type=int, default=5, help="Gösterilecek UKOD yaprağı")
    args = parser.parse_args()

    abstract = args.ozet
    if args.ozet_dosya is not None:
        abstract = args.ozet_dosya.read_text(encoding="utf-8")
    if not args.baslik and not abstract:
        parser.error("en az --baslik ya da --ozet/--ozet-dosya gerekli")

    pipeline = Pipeline(resolver=OpenAlexModelResolver())
    result = pipeline.resolve(args.baslik, abstract, top_k=args.topic_k, ukod_k=args.ukod_k)

    if not result.topics:
        print("Girdi modele verilebilecek bir metin taşımıyor.")
        return 1

    print(f"\nOpenAlex topic (ilk {len(result.topics)})")
    print("-" * 78)
    for hit in result.topics:
        print(f"  {hit.score:6.3f}  {hit.topic.topic_id:<8} {hit.topic.display_name}")
        print(f"          {hit.topic.subfield.display_name} / {hit.topic.field.display_name}")

    print(f"\nUKOD yaprağı (ilk {len(result.ukod)})")
    print("-" * 78)
    for hit in result.ukod:
        destek = f"  [{hit.support} tahmin]" if hit.support > 1 else ""
        print(f"  {hit.score:6.3f}  {hit.leaf.tr}{destek}")
        print(f"          {' > '.join(hit.leaf.path_tr[:-1])}")
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
