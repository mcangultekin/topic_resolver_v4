"""Aynı makalenin Türkçe ve İngilizce hâlini sisteme verip sonuçları karşılaştırır.

DergiPark derlemindeki 61.785 makalede hem Türkçe hem İngilizce başlık ve özet
var. Bu, altın etiket olmadan ölçüm yapmanın bir yolunu veriyor: aynı makale
iki dilde de aynı konuya düşmeli. Uyuşma oranı doğruluk değil **kararlılık**
ölçer — sistem dile göre fikir değiştiriyorsa, en az bir dilde yanılıyordur.

Dil tespiti `languages` alanına güvenmez (o alan derlemde güvenilmez çıktı:
Türkçe makaleler `[it]`, İngilizce başlıklar `[tr]` etiketli); metnin kendisine
bakılır.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.environ.setdefault("HF_HUB_OFFLINE", "1")

from topic_resolver.bridge.lookup import load_bridge
from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.topics.openalex_model import OpenAlexModelResolver

KAYNAK = ROOT / "data/eval/dergipark_all_papers.jsonl"

_TR_ISARET = re.compile(r"[çğışöüÇĞİŞÖÜ]")
_TR_KELIME = re.compile(r"\b(ve|bu|bir|için|ile|olarak|çalışma|araştırma|amaç)\b", re.I)
_EN_KELIME = re.compile(r"\b(the|and|of|this|study|research|results|were)\b", re.I)


def dil_tahmini(metin: str | None) -> str | None:
    """Metni Türkçe/İngilizce olarak sınıflar; kararsızsa None döner."""
    if not metin:
        return None
    tr, en = len(_TR_KELIME.findall(metin)), len(_EN_KELIME.findall(metin))
    if tr > en and (_TR_ISARET.search(metin) or tr >= 3):
        return "tr"
    if en > tr:
        return "en"
    return None


def cift_dilli_ornekle(n: int, seed: int) -> list[dict]:
    """Hem TR hem EN özeti ve iki başlığı olan makalelerden örneklem alır."""
    havuz: dict[str, list[dict]] = {}
    for satir in KAYNAK.open(encoding="utf-8"):
        d = json.loads(satir)
        ozetler = [a for a in (d.get("abstracts") or []) if a and len(a) > 200]
        basliklar = [t for t in (d.get("titles") or []) if t]
        if len(ozetler) < 2 or len(basliklar) < 2:
            continue
        diller = {dil_tahmini(a): a for a in ozetler}
        if "tr" not in diller or "en" not in diller:
            continue
        baslik_dilleri = {dil_tahmini(t): t for t in basliklar}
        if "tr" not in baslik_dilleri or "en" not in baslik_dilleri:
            continue
        d["_tr"] = (baslik_dilleri["tr"], diller["tr"])
        d["_en"] = (baslik_dilleri["en"], diller["en"])
        havuz.setdefault((d.get("journal_source") or "?").split(",")[0], []).append(d)

    rnd = random.Random(seed)
    dergiler = sorted(havuz)
    rnd.shuffle(dergiler)
    secilen = []
    for dergi in dergiler:
        secilen.append(rnd.choice(havuz[dergi]))
        if len(secilen) == n:
            break
    return secilen


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("-n", type=int, default=200)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--goster", type=int, default=12, help="kaç uyuşmazlık örneği basılsın")
    args = ap.parse_args()

    catalog = load_catalog()
    ham = load_bridge()
    duzeltilmis = load_bridge(duzeltmeleri_uygula=True)
    resolver = OpenAlexModelResolver(catalog=catalog)

    makaleler = cift_dilli_ornekle(args.n, args.seed)
    print(f"{len(makaleler)} çift dilli makale, {len({m.get('journal_source') for m in makaleler})} dergi\n")

    ayni_topic = ayni_ham = ayni_duz = 0
    tr_skor: list[float] = []
    en_skor: list[float] = []
    uyusmazlik: list[tuple] = []

    for m in makaleler:
        tr = resolver.resolve(*m["_tr"], top_k=3)
        en = resolver.resolve(*m["_en"], top_k=3)
        if not tr or not en:
            continue
        tr_skor.append(tr[0].score)
        en_skor.append(en[0].score)

        esit = tr[0].topic_id == en[0].topic_id
        ayni_topic += esit
        ayni_ham += ham.leaf_for(tr[0].topic_id).node_id == ham.leaf_for(en[0].topic_id).node_id
        ayni_duz += (
            duzeltilmis.leaf_for(tr[0].topic_id).node_id
            == duzeltilmis.leaf_for(en[0].topic_id).node_id
        )
        if not esit:
            uyusmazlik.append((m, tr[0], en[0]))

    n = len(tr_skor)
    tr_skor.sort()
    en_skor.sort()
    print(f"n={n}")
    print(f"  aynı OpenAlex topic'i           : {ayni_topic}/{n}  (%{100*ayni_topic/n:.0f})")
    print(f"  aynı UKOD yaprağı (ham köprü)   : {ayni_ham}/{n}  (%{100*ayni_ham/n:.0f})")
    print(f"  aynı UKOD yaprağı (düzeltilmiş) : {ayni_duz}/{n}  (%{100*ayni_duz/n:.0f})")
    print(f"\n  güven medyanı  TR {tr_skor[n//2]:.3f}   EN {en_skor[n//2]:.3f}")
    print(f"  güven<0.10     TR {sum(1 for s in tr_skor if s<0.10)}   EN {sum(1 for s in en_skor if s<0.10)}")

    if uyusmazlik:
        print(f"\nuyuşmazlık örnekleri (ilk {min(args.goster, len(uyusmazlik))}):")
        for m, t, e in uyusmazlik[: args.goster]:
            print(f"\n  {m['_tr'][0][:74]}")
            print(f"    TR {t.score:.3f} {catalog.require(t.topic_id).display_name[:52]}")
            print(f"       -> {duzeltilmis.leaf_for(t.topic_id).tr[:52]}")
            print(f"    EN {e.score:.3f} {catalog.require(e.topic_id).display_name[:52]}")
            print(f"       -> {duzeltilmis.leaf_for(e.topic_id).tr[:52]}")


if __name__ == "__main__":
    main()
