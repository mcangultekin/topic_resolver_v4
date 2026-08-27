"""DergiPark trafiğinde hangi topic'ler gerçekten çıkıyor?

Köprüdeki 4516 satırın hepsi eşit önemde değil: bazı topic'ler gerçek
makalelerde hiç görünmezken, birkaç düzine topic trafiğin büyük kısmını
taşıyor. Denetimi bu ağırlığa göre sıralayabilmek için modeli geniş bir
örneklem üzerinde toplu (batch) çalıştırıp top-1 dağılımını çıkarır.

Çıktı: data/processed/topic_frekans.json
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from topic_resolver.topics.openalex_model import (
    MAX_TOKENS,
    MODEL_NAME,
    SUPPRESSED_TOPIC_IDS,
    label_to_topic_id,
)
from topic_resolver.topics.text import build_model_input

KAYNAK = ROOT / "data/eval/dergipark_all_papers.jsonl"
HEDEF = ROOT / "data/processed/topic_frekans.json"


def ornekle(n: int, seed: int) -> list[dict]:
    kayitlar = []
    with KAYNAK.open(encoding="utf-8") as f:
        for satir in f:
            d = json.loads(satir)
            if d.get("title") and d.get("abstract") and len(d["abstract"]) >= 200:
                kayitlar.append({"title": d["title"], "abstract": d["abstract"]})
    rnd = random.Random(seed)
    rnd.shuffle(kayitlar)
    return kayitlar[:n]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("-n", type=int, default=4000)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--batch", type=int, default=32)
    args = ap.parse_args()

    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
    model.eval()
    aygit = "mps" if torch.backends.mps.is_available() else "cpu"
    model.to(aygit)
    id2label = model.config.id2label
    topic_ids = [label_to_topic_id(id2label[i]) for i in range(len(id2label))]

    makaleler = ornekle(args.n, args.seed)
    metinler = [build_model_input(m["title"], m["abstract"]) for m in makaleler]
    metinler = [t for t in metinler if t]
    print(f"{len(metinler)} makale, aygıt={aygit}", flush=True)

    sayac: Counter[str] = Counter()
    for i in range(0, len(metinler), args.batch):
        parca = metinler[i : i + args.batch]
        enc = tokenizer(parca, max_length=MAX_TOKENS, truncation=True,
                        padding=True, return_tensors="pt").to(aygit)
        with torch.no_grad():
            skor = torch.softmax(model(**enc).logits, dim=-1)
        # Bastırılan sınıflar elensin diye ilk 6'yı alıp ilk geçerliyi seçiyoruz.
        _, idx = skor.topk(6, dim=-1)
        for satir in idx.tolist():
            for j in satir:
                tid = topic_ids[j]
                if tid not in SUPPRESSED_TOPIC_IDS:
                    sayac[tid] += 1
                    break
        if (i // args.batch) % 10 == 0:
            print(f"  {i + len(parca)}/{len(metinler)}", flush=True)

    HEDEF.write_text(
        json.dumps({"n": len(metinler), "seed": args.seed,
                    "sayim": dict(sayac.most_common())},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"\nfarklı topic: {len(sayac)} / 4516")
    print(f"ilk 50 topic trafiğin %{sum(v for _, v in sayac.most_common(50))/len(metinler)*100:.0f}'ini taşıyor")
    print(f"yazıldı: {HEDEF}")


if __name__ == "__main__":
    main()
