"""Adım 2'nin tek-L2 kilidini, yanlış kilitlenmiş subfield'lar için gevşetir.

Köprünün 3. adımı, bir topic'in aday yapraklarını Adım 2'nin o subfield için
seçtiği **tek** UKOD L2 düğümünün çocuklarıyla sınırlıyor. Ölçüm, düşük
benzerlikli eşleşmelerin birkaç subfield'da yoğunlaştığını gösterdi: ilk 15
subfield, sim<0.55 olan 475 eşleşmenin yarısını üretiyor. Sebep tek tek topic
hataları değil, subfield başına verilmiş **tek bir yanlış karar** — örneğin
`Rheumatology` "Yardımcı Sağlık ve Rehabilitasyon"a kilitlenmiş, oysa UKOD'da
`Romatoloji ve Artrit` yaprağı `Klinik Tıp Bilimleri` altında duruyor.

Burada bu subfield'lara tek L2 yerine bir **L2 kümesi** veriliyor ve
altlarındaki bütün topic'lerin yaprak seçimi o birleşik havuzda yeniden
yapılıyor.

`TAM_TARAMA` işaretli subfield'lar OpenAlex'te anlamlı bir konu bütünlüğü
taşımıyor (`Safety Research` altında intihal, parmak izi, tarım ekonomisi ve
dövüş sanatları bir arada) — onlara havuz vermek anlamsız, 2856 yaprağın
tamamı taranıyor.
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
TAM_TARAMA = "TAM"

# subfield -> düzeltilmiş UKOD L2 havuzu (id listesi) ya da TAM_TARAMA
HAVUZLAR: dict[str, list[int] | str] = {
    # --- klinik tıp: neredeyse hepsi Klinik Tıp Bilimleri'ne (415) bakmalıydı
    "Pulmonary and Respiratory Medicine": [415, 410],
    "Surgery": [316, 415],
    "Rheumatology": [415, 399, 410],
    "Dermatology": [415],
    "Radiology, Nuclear Medicine and Imaging": [415],
    "Pathology and Forensic Medicine": [415],
    "Hepatology": [415, 316],
    "Neurology": [464, 415],
    "Psychiatry and Mental health": [415, 2117, 2126],
    "Physiology": [490, 415, 410, 464],
    "Infectious Diseases": [496, 415, 2212, 332],
    "Oral Surgery": [353, 316],
    "Pharmacology": [373, 415],
    "Genetics": [258, 415],
    "Nutrition and Dietetics": [306, 473, 2212],
    # --- halk sağlığı / sağlık hizmetleri
    "Public Health, Environmental and Occupational Health": [2212, 2193, 415, 2256],
    "Epidemiology": [2193, 2212, 415],
    "General Health Professions": [2256, 2242, 2222, 415],
    "Health": [2212, 2256, 2193],
    # --- mühendislik
    "Biomedical Engineering": [1682, 1699, 482, 1852, 1907],
    "Electrical and Electronic Engineering": [1745, 1758, 1794, 1963, 1878],
    # --- OpenAlex'te konu bütünlüğü olmayan çöp subfield'lar
    "Safety Research": TAM_TARAMA,
    "Demography": TAM_TARAMA,
    "Management Science and Operations Research": TAM_TARAMA,
    "Computer Science Applications": TAM_TARAMA,
    "Statistics, Probability and Uncertainty": TAM_TARAMA,
}


#: Organ bazlı kanser konuları için açık yönlendirme.
#:
#: UKOD onkolojiyi **yöntemle** ayırıyor (Kanser Tanısı, Kemoterapi,
#: Radyoterapi, Moleküler Hedefler), OpenAlex ise **organla** (akciğer kanseri,
#: prostat kanseri, mide kanseri). Bu yapısal uyuşmazlığı gömlem benzerliği
#: çözemiyor: serbest bırakılınca organ bazlı konuların 77'si birden
#: "Kanser Tedavisi" yaprağına yığıldı; bir sonraki adaya kaydırınca da prostat
#: kanseri "Kanser Genetiği"ne düştü. Bu yüzden organ eşlemesi elle yazıldı —
#: bir organ kanserinin UKOD'daki doğru adresi o organın klinik dalıdır.
ORGAN_YONLENDIRME: list[tuple[tuple[str, ...], int]] = [
    (("prostate", "bladder", "urothelial", "renal cell", "kidney cancer"), 445),   # Üroloji
    (("lung cancer", "mesothelioma", "pulmonary carcinoma"), 425),                 # Göğüs Hastalıkları
    (("gastric", "esophageal", "colorectal", "colon cancer", "hepatocellular",
      "liver cancer", "pancreatic cancer", "pancreatitis", "helicobacter"), 423),   # Gastroenteroloji ve Hepatoloji
    (("lymphoma", "leukemia", "myeloma"), 452),                                    # Hematolojik Tümörler
    (("glioma", "glioblastoma", "brain tumor", "brain metasta"), 318),             # Beyin ve Sinir Cerrahisi
    (("cervical cancer", "ovarian", "endometrial", "gynecolog"), 326),             # Jinekolojik Onkoloji Cerrahisi
    (("melanoma", "skin cancer"), 421),                                            # Dermatoloji
    (("thyroid",), 422),                                                           # Endokrinoloji
    (("head and neck", "oral cancer"), 317),                                       # Ağız, Yüz ve Çene Cerrahisi
    (("breast cancer",), 323),                                                     # Genel Cerrahi
]


#: Aday havuzundan tamamen çıkarılan torba yapraklar.
#:
#: "Kanser Tedavisi (Kemoterapi ve Radyoterapi hariç)" adı kanseri ima etse de
#: gömlem uzayında jenerik bir "tıbbi tedavi" mıknatısı gibi davranıyor: serbest
#: bırakıldığında kistik fibroz, böbrek taşı, verem ve retina cerrahisi de dahil
#: 59 konuyu çekti. "(Diğer)" ile biten yapraklar da tanım gereği torba.
#: Bunlar elenince seçim, özgül yapraklar arasında yapılmak zorunda kalıyor.
TORBA_YAPRAKLAR = frozenset({456})

#: Onkoloji L2'si (451) havuzlara doğrudan konmuyor.
#:
#: 12 onkoloji yaprağı ("Kanser Tanısı", "Katı Tümörler", "Öngörücü ve
#: Prognostik Belirteçler"...) gömlem uzayında her tıbbi konuyu çekiyor:
#: havuza konduğunda verem "Kanser Tanısı"na, böbrek taşı "Katı Tümörler"e,
#: aort anevrizması "Hematolojik Tümörler"e düştü. Bu yüzden onkoloji yaprakları
#: yalnızca adında kanser geçen konulara açılıyor.
ONKOLOJI_L2 = 451

KANSER_KELIMELERI = (
    "cancer", "tumor", "tumour", "carcinoma", "oncolog", "chemotherap",
    "radiotherap", "metasta", "neoplas", "sarcoma", "leukemia", "lymphoma",
    "myeloma", "malignan", "glioma", "melanoma",
)


def kanser_konusu_mu(topic_adi: str) -> bool:
    ad = topic_adi.lower()
    return any(kelime in ad for kelime in KANSER_KELIMELERI)


def torba_mi(node) -> bool:
    return node.node_id in TORBA_YAPRAKLAR or node.tr.rstrip().endswith("(Diğer)")


def organ_yonlendir(topic_adi: str) -> int | None:
    """Organ bazlı kanser konusuysa hedef yaprağı, değilse None döner."""
    ad = topic_adi.lower()
    for anahtarlar, yaprak_id in ORGAN_YONLENDIRME:
        if any(anahtar in ad for anahtar in anahtarlar):
            return yaprak_id
    return None


def gom(metinler: list[str], tok, model, batch: int = 24) -> torch.Tensor:
    parcalar = []
    for i in range(0, len(metinler), batch):
        b = tok(metinler[i : i + batch], padding=True, truncation=True,
                max_length=256, return_tensors="pt")
        with torch.no_grad():
            out = model(**b).last_hidden_state[:, 0]
        parcalar.append(torch.nn.functional.normalize(out, dim=-1))
        print(f"\r  {min(i+batch, len(metinler))}/{len(metinler)}", end="", file=sys.stderr)
    print(file=sys.stderr)
    return torch.cat(parcalar)


def main() -> None:
    catalog, tax = load_catalog(), load_taxonomy()
    leaves = list(tax.leaves())
    leaf_index = {n.node_id: i for i, n in enumerate(leaves)}
    l2_children: dict[int, list[int]] = {}
    for n in leaves:
        l2_children.setdefault(n.parent_id, []).append(n.node_id)

    hedefler = [t for t in catalog if t.subfield.display_name in HAVUZLAR]
    print(f"{len(HAVUZLAR)} subfield, {len(hedefler)} topic yeniden eşlenecek", file=sys.stderr)

    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModel.from_pretrained(MODEL).eval()

    leaf_docs = [
        n.tr + (f" / {n.en}" if n.en else "") + f" ({' > '.join(n.path_tr[:-1])})"
        for n in leaves
    ]
    topic_docs = [f"{t.display_name}. {'; '.join(t.keywords)}" for t in hedefler]
    print("yapraklar gömülüyor", file=sys.stderr)
    leaf_vecs = gom(leaf_docs, tok, model)
    print("topic'ler gömülüyor", file=sys.stderr)
    topic_vecs = gom(topic_docs, tok, model)

    sonuc = []
    for i, topic in enumerate(hedefler):
        havuz = HAVUZLAR[topic.subfield.display_name]
        if havuz == TAM_TARAMA:
            aday_ids = [n.node_id for n in leaves]
        else:
            aday_ids = [lid for l2 in havuz for lid in l2_children.get(l2, ())]
        if not aday_ids:
            raise SystemExit(f"boş havuz: {topic.subfield.display_name}")

        if kanser_konusu_mu(topic.display_name):
            aday_ids = aday_ids + l2_children.get(ONKOLOJI_L2, [])
        aday_ids = [lid for lid in dict.fromkeys(aday_ids) if not torba_mi(tax.require(lid))]
        idx = torch.tensor([leaf_index[lid] for lid in aday_ids])
        skor = topic_vecs[i] @ leaf_vecs[idx].T
        sira = skor.topk(min(10, len(aday_ids)))
        siralı = [(aday_ids[j], float(s)) for s, j in zip(sira.values.tolist(), sira.indices.tolist())]

        yonlendirme = organ_yonlendir(topic.display_name)
        if yonlendirme is not None:
            secilen_id, secilen_skor, kural = yonlendirme, float("nan"), True
        else:
            secilen_id, secilen_skor, kural = siralı[0][0], siralı[0][1], False
        node = tax.require(secilen_id)
        sonuc.append({
            "topic_id": topic.topic_id,
            "topic_name": topic.display_name,
            "subfield": topic.subfield.display_name,
            "havuz": "TAM" if havuz == TAM_TARAMA else havuz,
            "havuz_buyuklugu": len(aday_ids),
            "secilen": {
                "leaf_id": secilen_id,
                "leaf_tr": node.tr,
                "yol": " > ".join(node.path_tr[:-1]),
                "skor": None if kural else round(secilen_skor, 4),
                "organ_kurali": kural,
            },
            "adaylar": [
                {
                    "leaf_id": lid,
                    "leaf_tr": tax.require(lid).tr,
                    "yol": " > ".join(tax.require(lid).path_tr[:-1]),
                    "skor": round(s, 4),
                }
                for lid, s in siralı
            ],
        })

    hedef = ROOT / "data/processed/subfield_yeniden_esleme.json"
    hedef.write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"yazıldı: {hedef} ({len(sonuc)} topic)", file=sys.stderr)


if __name__ == "__main__":
    main()
