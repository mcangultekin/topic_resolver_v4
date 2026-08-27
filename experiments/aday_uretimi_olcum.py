"""Aday üretme yöntemlerini, elle verilmiş 495 karara karşı ölçer.

Şimdiye kadar hiçbir otomatik eşleme yöntemini ölçemiyorduk çünkü doğru
cevabı bilmiyorduk. Elle denetim 495 karar üretti; bu kararlar (kusurlu ama)
bir referans seti oluşturuyor. Ölçüm, "otomatik seçim ne kadar güvenilir"
sorusunu somutlaştırıyor: top-1 doğruluk, otomatik kabul edilebilecek oranı;
top-10 doğruluk ise elle denetimde doğru cevabın listede bulunma oranını verir.

Ölçülen değişkenler:
  * topic metni: ad+keyword (mevcut) / ad+keyword+açıklama (kullanılmayan sinyal)
  * gömlem modeli: BGE-M3 / multilingual-e5-large / turkish-e5-large
  * aday havuzu: tüm yapraklar (kısıtsız)
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.environ.setdefault("HF_HUB_OFFLINE", "1")

import torch
from transformers import AutoModel, AutoTokenizer

from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.catalog.ukod import load_taxonomy


def gom(metinler, tok, model, cls: bool, batch=24):
    parcalar = []
    for i in range(0, len(metinler), batch):
        b = tok(metinler[i:i+batch], padding=True, truncation=True, max_length=384, return_tensors="pt")
        with torch.no_grad():
            out = model(**b)
        h = out.last_hidden_state
        if cls:
            v = h[:, 0]
        else:  # e5 ailesi: maskeli ortalama
            m = b["attention_mask"].unsqueeze(-1).float()
            v = (h * m).sum(1) / m.sum(1)
        parcalar.append(torch.nn.functional.normalize(v, dim=-1))
    return torch.cat(parcalar)


def main() -> None:
    cat, tax = load_catalog(), load_taxonomy()
    leaves = list(tax.leaves())
    D = json.loads((ROOT / "data/processed/ukod_bridge_duzeltmeleri.json").read_text("utf-8"))["duzeltmeler"]
    dogru = [d["yeni_leaf_id"] for d in D]
    topics = [cat.require(d["topic_id"]) for d in D]
    leaf_pos = {n.node_id: i for i, n in enumerate(leaves)}
    hedef_idx = torch.tensor([leaf_pos[x] for x in dogru])

    yaprak_metni = [
        n.tr + (f" / {n.en}" if n.en else "") + f" ({' > '.join(n.path_tr[:-1])})"
        for n in leaves
    ]
    topic_metinleri = {
        "ad+keyword": [f"{t.display_name}. {'; '.join(t.keywords)}" for t in topics],
        "ad+keyword+açıklama": [
            f"{t.display_name}. {'; '.join(t.keywords)}. {t.description}" for t in topics
        ],
    }

    modeller = [
        ("BAAI/bge-m3", True, "", ""),
        ("intfloat/multilingual-e5-large", False, "query: ", "passage: "),
        ("ytu-ce-cosmos/turkish-e5-large", False, "query: ", "passage: "),
    ]

    print(f"referans: {len(D)} elle karar | aday havuzu: {len(leaves)} yaprak\n")
    print(f"{'model':<34}{'topic metni':<22}{'top-1':>7}{'top-5':>7}{'top-10':>7}")
    print("-" * 77)
    saklanan = {}
    for ad, cls, qp, dp in modeller:
        tok = AutoTokenizer.from_pretrained(ad)
        mdl = AutoModel.from_pretrained(ad).eval()
        yv = gom([dp + x for x in yaprak_metni], tok, mdl, cls)
        for etiket, metinler in topic_metinleri.items():
            tv = gom([qp + x for x in metinler], tok, mdl, cls)
            skor = tv @ yv.T
            sira = skor.topk(10, dim=-1).indices
            esit = sira == hedef_idx.unsqueeze(1)
            t1 = esit[:, 0].float().mean().item()
            t5 = esit[:, :5].any(1).float().mean().item()
            t10 = esit.any(1).float().mean().item()
            print(f"{ad.split('/')[-1][:33]:<34}{etiket:<22}{t1:>7.3f}{t5:>7.3f}{t10:>7.3f}")
            saklanan[(ad, etiket)] = sira[:, 0]
        del mdl

    # üç modelin ad+keyword+açıklama ile uzlaşması
    anahtar = [(a, "ad+keyword+açıklama") for a, *_ in modeller]
    ilk = torch.stack([saklanan[k] for k in anahtar])
    uzlasan = (ilk[0] == ilk[1]) & (ilk[1] == ilk[2])
    if uzlasan.any():
        dogruluk = (ilk[0][uzlasan] == hedef_idx[uzlasan]).float().mean().item()
        print(f"\nÜÇ MODEL UZLAŞMASI: {uzlasan.sum().item()}/{len(D)} konuda aynı yaprak "
              f"(%{100*uzlasan.float().mean().item():.0f}) — bu alt kümede top-1 doğruluk {dogruluk:.3f}")


if __name__ == "__main__":
    main()
