"""Doğrulama turu, 12. parti: Cardiology, Neurology, Hematology, Molecular
Biology (kalan), Education (kalan), Complementary medicine, Economics (kalan).

Bu parti öncekilerden farklı: konuların çoğunun mevcut eşleşmesi **zaten
doğru**. Kardiyoloji konuları Kardiyoloji'ye, nörolojik hastalıklar Nöroloji'ye,
hematoloji konuları Hematoloji'ye gitmiş. Bunlar `onaylananlar` listesine
yazılıyor — köprüde bir şey değiştirmezler, yalnızca denetlendiklerini kaydeder
ve sonraki partilerde tekrar ele alınmalarını engeller.

Adı bir konu bütünlüğü taşımayan topic'ler ("Diverse Academic Research Areas",
"Research in Social Sciences") de onaylananlara yazılıyor: hiçbir UKOD yaprağı
doğru değil, mevcut hâlleri en azından doğru dalda.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.catalog.ukod import load_taxonomy

KARARLAR: dict[str, tuple[int, str]] = {
    # ---------- Molecular Biology (kalan)
    "T10422": (216, "Anjiyogenez ve VEGF kanser biyolojisi"),
    "T10952": (216, "PI3K/AKT/mTOR sinyali kanser biyolojisi"),
    "T13437": (216, "Kanser metastazı mekanizmaları kanser biyolojisi"),
    "T11765": (264, "Dairesel RNA'lar gen ifadesi"),
    "T11308": (205, "Sfingolipid metabolizması hücre metabolizması"),
    "T11848": (205, "Hem oksijenaz-1 hücre metabolizması"),
    "T11786": (2874, "Jeomanyetizma ve paleomanyetizma jeofizik"),
    "T11075": (2922, "Böcek direnci ve genetiği tarımda entomoloji"),
    "T12388": (2930, "Gıdada tanımlama ve niceleme gıda kimyası"),
    "T12029": (159, "DNA ve biyolojik hesaplama yapay yaşam"),
    "T13187": (1062, "Difüzyon ve arama dinamiği yoğun madde modellemesi"),
    "T13047": (389, "Farmakolojik reseptör mekanizmaları temel farmakoloji"),
    "T12434": (202, "Fosfodiesteraz işlevi enzimler"),
    "T12561": (1434, "Biyolüminesans ve kemilüminesans biyoanaliz"),
    "T11480": (207, "Konneksinler ve lens biyolojisi hücresel etkileşimler"),
    # ---------- Education (kalan)
    "T14471": (755, "Eğitim, edebiyat ve felsefe eğitimin felsefi temelleri"),
    "T14122": (756, "Eğitim ortamlarının etkisi eğitimin psikolojik temelleri"),
    "T13958": (791, "Eğitim, yenilik ve dil çalışmaları sosyal bilimler eğitimi"),
    "T13532": (827, "Eğitim sistemleri ve politikası"),
    "T12217": (823, "Yükseköğretimde öğretim ve değerlendirme"),
    "T10561": (831, "Eğitim araştırması ve yöntemleri öğrenme bilimleri"),
    "T13395": (795, "Eğitim, liderlik ve sağlık sağlık bilimleri eğitimi"),
    "T13830": (741, "Eğitim programı ve öğrenme yöntemleri program geliştirme"),
    # ---------- Complementary and alternative medicine (kalan)
    "T10902": (2210, "Tamamlayıcı ve alternatif tıp çalışmaları tıbbi bitkiler"),
    "T13444": (2206, "Tıbbi araştırma ve tedaviler geleneksel Çin tıbbı"),
    # ---------- Economics (kalan)
    "T14143": (896, "Ekonomik ve teknolojik yenilik sanayi ekonomisi"),
    "T14113": (1297, "Küresel sosyoekonomik ve siyasi dinamikler uluslararası siyaset"),
    "T14501": (922, "Küresel ekonomik ve sosyal kalkınma sürdürülebilir kalkınma"),
    "T14261": (3046, "Bitkisel ilaç ve ticaret işbirliği tıbbi ve aromatik bitkiler"),
    "T11911": (840, "Mekansal ve panel veri analizi"),
}

# Mevcut eşleşmesi denetlenip doğru bulunanlar.
ONAYLAR: list[str] = [
    # Cardiology — hepsi doğru şekilde Kardiyoloji'ye gidiyor
    "T10217", "T10144", "T10821", "T10745", "T11217", "T10198", "T10292",
    "T12291", "T11962", "T12082", "T13381",
    # Neurology — nörolojik hastalıklar doğru yaprakta
    "T10085", "T13796", "T10919", "T11266", "T11274", "T11271", "T10855",
    "T14144", "T11929", "T11627", "T13481", "T14286", "T13648", "T12580",
    # Hematology
    "T10452", "T11660", "T10746", "T10881", "T11280", "T11534",
    # Molecular Biology — hücre/sinyal/reseptör/enzim yaprakları doğru
    "T10268", "T10505", "T10294", "T11501", "T12287", "T10929", "T13223",
    "T11041", "T10934", "T12030", "T11908", "T13526",
    "T10407", "T11178", "T11072", "T11818",
    "T10493", "T10169", "T10724", "T12620",
    "T10885", "T11482", "T11533", "T14135", "T12009",
    "T10404", "T12412", "T12683", "T10932",
    # Complementary medicine
    "T13919", "T13090", "T13483", "T14461", "T12647", "T11709", "T11327",
    # Education — jenerik eğitim konuları için mevcut yapraklar savunulabilir
    "T12826", "T10162", "T13412", "T14462", "T14182", "T11526", "T11101",
    "T13084", "T12354", "T14267", "T13903", "T14240",
    "T13184", "T12021", "T12925", "T14061", "T13652", "T12928", "T13780",
    "T14480", "T10437", "T13570", "T14425", "T13737", "T13627", "T14153",
    "T10457", "T10008", "T14483", "T12931", "T12500", "T13305", "T14290", "T13658",
    "T13085", "T12950", "T13929", "T14271", "T13349",
    "T12556", "T11039", "T12884", "T14482",
    "T14449", "T12531", "T13348", "T11715", "T14227", "T13056",
    "T12363", "T13930", "T14283", "T11299", "T13709", "T12545",
    # Economics — adı konu bütünlüğü taşımayan kümeler
    "T14491", "T13713", "T14129", "T14325", "T14370", "T13227", "T13370",
]

HEDEF = ROOT / "data/processed/ukod_bridge_duzeltmeleri.json"


def main() -> None:
    catalog, tax = load_catalog(), load_taxonomy()
    ham = {
        m["topic_id"].rsplit("/", 1)[-1]: m
        for m in json.loads((ROOT / "data/raw/ukod_bridge_level3.json").read_text("utf-8"))["mappings"]
    }
    mevcut = json.loads(HEDEF.read_text("utf-8"))
    kayitlar = {k["topic_id"]: k for k in mevcut["duzeltmeler"]}
    onaylar = {k["topic_id"]: k for k in mevcut.get("onaylananlar", ())}

    yeni = bos = atlanan = 0
    for topic_id, (yaprak_id, gerekce) in KARARLAR.items():
        if topic_id in kayitlar or topic_id in onaylar:
            atlanan += 1
            continue
        topic = catalog.require(topic_id)
        node = tax.require(yaprak_id)
        if not node.is_leaf:
            raise SystemExit(f"{topic_id}: [{yaprak_id}] yaprak değil -> {node.tr}")
        if node.tr.rstrip().endswith("(Diğer)"):
            raise SystemExit(f"{topic_id} torba yaprağa gidiyor: {node.tr}")
        if yaprak_id == ham[topic_id]["ukod_leaf_id"]:
            bos += 1
            continue
        kayitlar[topic_id] = {
            "topic_id": topic_id, "topic_name": topic.display_name,
            "eski_leaf_id": ham[topic_id]["ukod_leaf_id"],
            "eski_leaf_tr": ham[topic_id]["ukod_leaf_tr"],
            "yeni_leaf_id": yaprak_id, "yeni_leaf_tr": node.tr,
            "yeni_yol": " > ".join(node.path_tr[:-1]), "gerekce": gerekce,
        }
        yeni += 1

    onay_yeni = 0
    for topic_id in ONAYLAR:
        if topic_id in kayitlar or topic_id in onaylar:
            continue
        topic = catalog.require(topic_id)
        leaf_id = ham[topic_id]["ukod_leaf_id"]
        onaylar[topic_id] = {
            "topic_id": topic_id, "topic_name": topic.display_name,
            "leaf_id": leaf_id, "leaf_tr": tax.require(leaf_id).tr,
        }
        onay_yeni += 1

    mevcut["_aciklama"] = mevcut["_aciklama"].rstrip(".") + \
        ", (19) doğrulama turu 12: Cardiology / Neurology / Hematology / Molecular Biology / Education kalanı."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    mevcut["onaylananlar"] = sorted(onaylar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} düzeltme ({bos} zaten doğruymuş, {atlanan} atlandı) | {onay_yeni} onay")
    print(f"toplam: {len(kayitlar)} düzeltme + {len(onaylar)} onay = {len(kayitlar)+len(onaylar)} denetlenmiş")


if __name__ == "__main__":
    main()
