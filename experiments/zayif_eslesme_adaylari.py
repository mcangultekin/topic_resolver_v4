"""sim < 0.50 olan köprü eşleşmeleri için tüm UKOD yaprakları üzerinde yeniden arama.

Mevcut köprünün 3. adımı adayları subfield'in kilitlendiği L2'nin çocuklarıyla
sınırlıyor. Düşük benzerlik, doğru yaprağın o havuzda hiç bulunmadığının
göstergesi olabilir — bu yüzden burada kısıt kaldırılıp 2856 yaprağın tamamı
aday havuzu yapılıyor.

Çıktı: her topic için mevcut eşleşme + kısıtsız arama sonucu ilk 8 aday.
Karar verilmez; yalnızca inceleme malzemesi üretilir.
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

MODEL = "BAAI/bge-m3"
ESIK = 0.50
ADAY = 8


def gom(metinler: list[str], tok, model, batch: int = 16) -> torch.Tensor:
    """BGE-M3 için CLS pooling + L2 normalize."""
    parcalar = []
    for i in range(0, len(metinler), batch):
        b = tok(metinler[i : i + batch], padding=True, truncation=True,
                max_length=256, return_tensors="pt")
        with torch.no_grad():
            out = model(**b).last_hidden_state[:, 0]
        parcalar.append(torch.nn.functional.normalize(out, dim=-1))
        print(f"\r  gömülüyor {min(i+batch, len(metinler))}/{len(metinler)}", end="", file=sys.stderr)
    print(file=sys.stderr)
    return torch.cat(parcalar)


def main() -> None:
    catalog, tax = load_catalog(), load_taxonomy()
    mappings = json.loads((ROOT / "data/raw/ukod_bridge_level3.json").read_text("utf-8"))["mappings"]
    by_topic = {m["topic_id"].rsplit("/", 1)[-1]: m for m in mappings}
    leaves = tax.leaves()

    zayif = sorted((m for m in mappings if m["sim"] < ESIK), key=lambda m: m["sim"])
    print(f"{len(zayif)} zayıf eşleşme, {len(leaves)} yaprak üzerinde aranacak", file=sys.stderr)

    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModel.from_pretrained(MODEL).eval()

    # Yaprak belgesi: TR + EN ad, üstündeki dalla birlikte (bağlam ayırt ediyor).
    leaf_docs = [
        f"{n.tr}" + (f" / {n.en}" if n.en else "") + f" ({' > '.join(n.path_tr[:-1])})"
        for n in leaves
    ]
    # Topic belgesi: v2'de kazanan 'terms' profili — ad + keyword, açıklama yok.
    topic_docs = []
    for m in zayif:
        t = catalog.require(m["topic_id"].rsplit("/", 1)[-1])
        topic_docs.append(f"{t.display_name}. {'; '.join(t.keywords)}")

    leaf_vecs = gom(leaf_docs, tok, model)
    topic_vecs = gom(topic_docs, tok, model)
    skorlar = topic_vecs @ leaf_vecs.T

    cikti = []
    for i, m in enumerate(zayif):
        tid = m["topic_id"].rsplit("/", 1)[-1]
        t = catalog.require(tid)
        top = skorlar[i].topk(ADAY)
        cikti.append({
            "topic_id": tid,
            "topic_name": t.display_name,
            "keywords": list(t.keywords),
            "subfield": t.subfield.display_name,
            "field": t.field.display_name,
            "mevcut": {
                "leaf_id": m["ukod_leaf_id"],
                "leaf_tr": m["ukod_leaf_tr"],
                "yol": " > ".join(tax.require(m["ukod_leaf_id"]).path_tr[:-1]),
                "sim": m["sim"],
            },
            "adaylar": [
                {
                    "leaf_id": leaves[j].node_id,
                    "leaf_tr": leaves[j].tr,
                    "leaf_en": leaves[j].en,
                    "yol": " > ".join(leaves[j].path_tr[:-1]),
                    "skor": round(float(s), 4),
                }
                for s, j in zip(top.values.tolist(), top.indices.tolist())
            ],
        })

    hedef = ROOT / "data/processed/zayif_eslesme_adaylari.json"
    hedef.write_text(json.dumps(cikti, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"yazıldı: {hedef}", file=sys.stderr)


if __name__ == "__main__":
    main()
