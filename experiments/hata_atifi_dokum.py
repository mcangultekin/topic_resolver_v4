"""Hata atıfı için ham döküm.

Her makale için: metin, modelin top-3 topic'i, top-1'in köprü hedefi.
Karar burada verilmez; bu dosya sadece elle yargılanacak malzemeyi basar.
Yargılar `hata_atifi_kararlar.py` içinde tutulur.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from topic_resolver.bridge.lookup import load_bridge
from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.catalog.ukod import load_taxonomy
from topic_resolver.topics.openalex_model import OpenAlexModelResolver

KAYNAK = ROOT / "data/eval/dergipark_all_papers.jsonl"


def ornekle(n: int, seed: int) -> list[dict]:
    """Dergi başına en fazla bir makale alarak rastgele örneklem üretir."""
    havuz: dict[str, list[dict]] = {}
    with KAYNAK.open(encoding="utf-8") as f:
        for satir in f:
            d = json.loads(satir)
            if not d.get("title") or not d.get("abstract"):
                continue
            if len(d["abstract"]) < 200:
                continue
            dergi = (d.get("journal_source") or "?").split(",")[0]
            havuz.setdefault(dergi, []).append(d)
    rnd = random.Random(seed)
    dergiler = sorted(havuz)
    rnd.shuffle(dergiler)
    return [rnd.choice(havuz[dergi]) for dergi in dergiler[:n]]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("-n", type=int, default=60)
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()

    catalog = load_catalog()
    tax = load_taxonomy()
    dugum = {n.node_id: n for n in tax.nodes}
    ham = load_bridge(duzeltmeleri_uygula=False)
    yeni = load_bridge()
    resolver = OpenAlexModelResolver(catalog=catalog)

    for i, m in enumerate(ornekle(args.n, args.seed), 1):
        print(f"\n===== {i:02d} =====")
        print("BAŞLIK :", m["title"][:200])
        print("ÖZET   :", " ".join(m["abstract"].split())[:500])
        tahminler = resolver.resolve(m["title"], m["abstract"], top_k=3)
        if not tahminler:
            print("  (modele verilebilecek metin yok)")
            continue
        for j, p in enumerate(tahminler):
            t = catalog.require(p.topic_id)
            im = ">" if j == 0 else " "
            print(f"  {im} {p.score:.3f} {p.topic_id} {t.display_name}"
                  f"  [{t.subfield.display_name} / {t.field.display_name}]")
        ust = tahminler[0].topic_id
        hl, yl = ham.entries[ust].leaf_id, yeni.entries[ust].leaf_id
        print(f"  HAM    [{hl}] {' > '.join(dugum[hl].path_tr)}")
        print(f"  KÖPRÜ  [{yl}] {' > '.join(dugum[yl].path_tr)}")


if __name__ == "__main__":
    main()
