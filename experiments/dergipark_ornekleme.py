"""DergiPark derleminden örneklem alıp sistemde çalıştırır.

`data/eval/dergipark_all_papers.jsonl` 130.615 gerçek DergiPark makalesi
içeriyor ve UKOD etiketi YOK. Bu yüzden burada doğruluk ölçülemez; amaç
sistemin gerçek girdide ne ürettiğini görmek ve devralınan ham köprü ile
elle düzeltilmiş köprüyü yan yana koymaktır.

`load_bridge()` artık varsayılan olarak düzeltmeleri uyguluyor; ham tablo
açıkça `duzeltmeleri_uygula=False` ile istenir.

Örneklem dergiye göre çeşitlendirilir (aynı dergiden en fazla bir makale),
böylece tek bir alanın baskın olması engellenir.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.environ.setdefault("HF_HUB_OFFLINE", "1")

from topic_resolver.bridge.lookup import load_bridge
from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.topics.openalex_model import OpenAlexModelResolver

KAYNAK = ROOT / "data/eval/dergipark_all_papers.jsonl"


def ornekle(n: int, seed: int) -> list[dict]:
    """Dergi başına en fazla bir makale alarak rastgele örneklem üretir."""
    havuz: dict[str, list[dict]] = {}
    for satir in KAYNAK.open(encoding="utf-8"):
        d = json.loads(satir)
        if not d.get("abstract") or len(d["abstract"]) < 200:
            continue
        if not d.get("title"):
            continue
        dergi = (d.get("journal_source") or "?").split(",")[0]
        havuz.setdefault(dergi, []).append(d)
    rnd = random.Random(seed)
    dergiler = sorted(havuz)
    rnd.shuffle(dergiler)
    return [rnd.choice(havuz[dergi]) for dergi in dergiler[:n]]


def main() -> None:
    ayristirici = argparse.ArgumentParser()
    ayristirici.add_argument("-n", type=int, default=25)
    ayristirici.add_argument("--seed", type=int, default=0)
    args = ayristirici.parse_args()

    catalog = load_catalog()
    ham = load_bridge(duzeltmeleri_uygula=False)
    duzeltilmis = load_bridge()
    resolver = OpenAlexModelResolver(catalog=catalog)

    makaleler = ornekle(args.n, args.seed)
    print(f"{len(makaleler)} makale, {len({m.get('journal_source','') for m in makaleler})} farklı dergi\n")

    fark = bos = 0
    for m in makaleler:
        tahminler = resolver.resolve(m["title"], m["abstract"], top_k=3)
        if not tahminler:
            bos += 1
            print(f"* {m['title'][:78]}\n    (modele verilebilecek metin yok)\n")
            continue
        en_iyi = tahminler[0]
        topic = catalog.require(en_iyi.topic_id)
        h = ham.leaf_for(en_iyi.topic_id)
        d = duzeltilmis.leaf_for(en_iyi.topic_id)
        degisti = h.node_id != d.node_id
        fark += degisti

        dil = ",".join(m.get("languages") or ["?"])
        print(f"* [{dil}] {m['title'][:76]}")
        print(f"    {(m.get('journal_source') or '').split(',')[0][:60]}")
        print(f"    topic  {en_iyi.score:.3f}  {topic.display_name[:56]}")
        print(f"    ham    {h.tr[:56]}")
        if degisti:
            print(f"    DÜZELT {d.tr[:56]}")
        print()

    print(f"özet: {len(makaleler)} makale | modelden çıktı alınamayan {bos} | "
          f"düzeltmenin sonucu değiştirdiği {fark}")


if __name__ == "__main__":
    main()
