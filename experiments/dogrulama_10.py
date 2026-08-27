"""Doğrulama turu, 10. parti: Demography, Safety Research,
Ecology/Evolution/Behavior and Systematics, Immunology,
Electronic/Optical and Magnetic Materials, Hematology.

`Electronic, Optical and Magnetic Materials` altındaki 13 konu "Kontrol Teorisi
ve Uygulamaları" yaprağına düşmüştü — süperkapasitörden sıvı kristale, manyetik
malzemeden metamalzemeye. `Demography`de 22 konu "Nüfus Eğilimleri ve
Politikaları"nda toplanmıştı ve çoğu demografi bile değildi.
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
    # ---------- Demography
    "T13053": (2692, "KOBİ gelişimi ve dijital pazarlama"),
    "T13460": (2434, "Latin Amerika'da tarihsel çalışmalar çağdaş Amerika tarihi"),
    "T12629": (1185, "Ada çalışmaları ve Pasifik meseleleri ülkeler coğrafyası"),
    "T13618": (880, "Bölgesel sosyoekonomik eğilimler bölgesel ekonomi"),
    "T11631": (863, "Emeklilik, engellilik ve istihdam"),
    "T12011": (921, "Sigorta, mortalite ve risk yönetimi sigorta ekonomisi"),
    "T12563": (2434, "Latin Amerika'da tarih ve siyaset"),
    "T13784": (3097, "Yahudi kimliği ve toplumu Yahudilik araştırmaları"),
    "T11977": (2166, "Yaşlıların teknoloji kullanımı yaşlanma psikolojisi"),
    "T14458": (881, "Eğitim ve çalışma dinamikleri çalışma ekonomisi"),
    "T13956": (1409, "Nepal'de sosyopolitik dinamikler Asya toplumu çalışmaları"),
    "T13839": (2758, "Turizm, gönüllülük ve kalkınma"),
    "T13566": (827, "Küresel eğitim reformları ve eşitsizlikler eğitim politikası"),
    "T12462": (2284, "Yaşlı istismarı ve ihmali yaşlı bakımı"),
    "T14241": (830, "Devamsızlık ve akademik başarı öğrenme analitiği"),
    "T12312": (1374, "Kültür, ekonomi ve kalkınma kültür sosyolojisi"),
    "T14292": (1365, "Göç, politika ve Dickens çalışmaları göç sosyolojisi"),
    "T14119": (3007, "Tarımsal ve çevresel yönetim tarım arazisi yönetimi"),
    "T14466": (1177, "Göç, sağlık ve tarihi coğrafya sağlık coğrafyası"),
    "T14070": (1349, "21. yüzyılda bilgi toplumları bilgi ve bilim sosyolojisi"),
    "T12783": (1176, "Göç, yaşlanma ve turizm çalışmaları turizm coğrafyası"),
    "T11648": (1366, "Diaspora ve ulusötesi kimlik göç ve çokkültürlülük"),
    "T12842": (1364, "Gençlik, uyuşturucu ve şiddet gençlik sosyolojisi"),
    # ---------- Safety Research
    "T11556": (1321, "Yoksulluk, eğitim ve çocuk refahı yoksulluk çalışmaları"),
    "T11380": (1311, "Çocuk refahı ve evlat edinme dezavantajlı gruplar"),
    "T10726": (735, "Kariyer gelişimi ve çeşitlilik kariyer danışmanlığı"),
    "T14203": (2032, "Eğitim, güvenlik ve bilim çalışmaları imalat güvenliği"),
    "T14236": (749, "Eğitim araçları ve yöntemleri öğretim teknolojileri"),
    "T13973": (983, "Katoliklik, biyoetik ve medya"),
    "T10646": (884, "Deneysel davranışsal iktisat"),
    "T11998": (1364, "Gençlik gelişimi ve sosyal destek gençlik sosyolojisi"),
    "T11003": (2263, "Engelli hakları ve temsili engelli bireyler"),
    "T14248": (1382, "COVID-19'un toplumsal etkileri sosyal değişim"),
    "T13911": (881, "İstihdam, emek ve toplumsal cinsiyet çalışma ekonomisi"),
    "T11514": (829, "Engelli eğitimi ve istihdamı kapsayıcı eğitim"),
    "T13906": (1322, "Toplumsal sorunlar ve politikalar sosyal refah politikaları"),
    "T13406": (2646, "İnsan kaynakları ve işgücü"),
    # ---------- Ecology, Evolution, Behavior and Systematics
    "T13396": (1173, "Tarım ve kırsal kalkınma araştırması kırsal coğrafya"),
    "T10385": (245, "Bitki çeşitliliği ve evrimi bitki sistematiği"),
    "T11494": (277, "Coleoptera taksonomisi entomoloji"),
    "T11228": (292, "Yarasa biyolojisi ve ekolojisi omurgalı biyolojisi"),
    "T11836": (186, "Briyofit çalışmaları"),
    "T12359": (182, "Eğrelti ve epifit biyolojisi bitki morfolojisi"),
    "T12329": (277, "Hemiptera böcek çalışmaları entomoloji"),
    "T14378": (277, "Entomolojik çalışmalar ve ekoloji"),
    "T12361": (276, "Akar türleri çalışması akaroloji"),
    "T13781": (277, "Coleoptera: Cerambycidae çalışmaları entomoloji"),
    "T10439": (538, "İklim değişikliğinin tarıma etkisi"),
    "T12733": (3071, "Vektör kaynaklı hayvan hastalıkları veteriner epidemiyoloji"),
    "T14310": (182, "Latin Amerika'da botanik ve jeoloji bitki morfolojisi"),
    "T12832": (300, "Biyokabuklar ve mikrobiyal ekoloji"),
    "T12568": (182, "Bitki taksonomisi ve filogenetiği bitki morfolojisi"),
    "T13168": (224, "Bitki ekolojisi ve taksonomisi karasal ekoloji"),
    "T14399": (293, "Omurgasız taksonomisi ve ekolojisi omurgasız biyolojisi"),
    "T13506": (177, "Botanik araştırma ve kimya bitki biyokimyası"),
    "T11528": (299, "Liken ve mantar ekolojisi mikoloji"),
    "T12132": (277, "Hymenoptera taksonomisi entomoloji"),
    "T14137": (3052, "Tarım, toprak ve bitki bilimi toprak bilimi ve ekolojisi"),
    "T13950": (277, "Collembola taksonomisi entomoloji"),
    "T12934": (183, "Bitki ve mantar etkileşimleri bitki patolojisi"),
    "T11900": (2917, "Fungal bitki patojeni kontrolü fitopatoloji"),
    "T13679": (293, "Tardigrad biyolojisi omurgasız biyolojisi"),
    "T13269": (277, "Orthoptera taksonomisi entomoloji"),
    "T12606": (277, "Diptera taksonomisi ve davranışı entomoloji"),
    "T12596": (293, "Kafadanbacaklılar ve deniz biyolojisi omurgasız biyolojisi"),
    "T14160": (3012, "Su yönetimi ve teknolojileri tarımsal su yönetimi"),
    "T13899": (3034, "Tarım sistemleri ve uygulamaları agronomi"),
    # ---------- Immunology
    "T10506": (2984, "Su ürünlerinde hastalık yönetimi balık hastalıkları"),
    "T12477": (391, "Toksin mekanizmaları toksikoloji"),
    "T11403": (293, "Omurgasız bağışıklık yanıtı omurgasız biyolojisi"),
    "T12255": (380, "Biyobenzerler ve biyoanalitik yöntemler farmasötik biyoteknoloji"),
    "T14072": (391, "İmmünotoksikoloji toksikoloji"),
    "T14245": (429, "Hastalık mekanizmalarında biyobelirteçler klinik kimya"),
    "T10469": (421, "Psoriazis dermatoloji"),
    "T12159": (504, "T hücresi ve retrovirüs çalışmaları tıbbi viroloji"),
    "T12387": (216, "Galektinler ve kanser biyolojisi"),
    "T11510": (507, "Üreme sistemi ve gebelik fetal gelişim ve tıp"),
    "T12955": (412, "Ateroskleroz ve kardiyovasküler hastalıklar kardiyoloji"),
    "T11725": (406, "İmmün yetmezlik ve otoimmün bozukluklar otoimmünite"),
    # ---------- Electronic, Optical and Magnetic Materials
    "T10179": (1857, "Süperkapasitör malzemeleri elektrokimyasal enerji depolama"),
    "T10306": (1066, "Sıvı kristal araştırmaları yumuşak yoğun madde"),
    "T10612": (1456, "Koordinasyon komplekslerinde manyetizma biyoinorganik kimya"),
    "T10607": (1063, "Perovskitlerin manyetik ve taşınım özellikleri"),
    "T11222": (1933, "Manyetik özellikler ve uygulamaları optik ve manyetik malzemeler"),
    "T10245": (1935, "Metamalzemeler ve metayüzeyler fonksiyonel malzemeler"),
    "T10939": (1064, "Kristal yapılar ve özellikleri yoğun maddenin yapısal özellikleri"),
    "T11782": (1945, "Alaşımların manyetik özellikleri metaller ve alaşımlar"),
    "T10886": (1933, "Multiferroik malzemeler"),
    "T11758": (1965, "Organik ve moleküler iletkenler moleküler ve organik elektronik"),
    "T11025": (1007, "Doğrusal olmayan optik malzemeler"),
    "T11766": (1063, "Demir esaslı süperiletkenler yoğun maddenin elektronik özellikleri"),
    "T11224": (1935, "Elektromanyetik dalga soğurucu malzemeler"),
    "T10131": (1970, "Altın ve gümüş nanoparçacık sentezi nanomalzemeler"),
    "T12200": (1063, "Heusler alaşımları elektronik ve manyetik özellikler"),
    # ---------- Hematology
    "T11616": (406, "Otoimmün ve inflamatuvar bozukluklar otoimmünite"),
}

HEDEF = ROOT / "data/processed/ukod_bridge_duzeltmeleri.json"


def main() -> None:
    catalog, tax = load_catalog(), load_taxonomy()
    ham = {
        m["topic_id"].rsplit("/", 1)[-1]: m
        for m in json.loads((ROOT / "data/raw/ukod_bridge_level3.json").read_text("utf-8"))["mappings"]
    }
    mevcut = json.loads(HEDEF.read_text("utf-8"))
    kayitlar = {k["topic_id"]: k for k in mevcut["duzeltmeler"]}
    onaylanan = {k["topic_id"] for k in mevcut.get("onaylananlar", ())}

    yeni = bos = atlanan = 0
    for topic_id, (yaprak_id, gerekce) in KARARLAR.items():
        if topic_id in kayitlar or topic_id in onaylanan:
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

    mevcut["_aciklama"] = mevcut["_aciklama"].rstrip(".") + \
        ", (17) doğrulama turu 10: Demography / Safety Research / Ecology-Evolution / Immunology / Electronic-Optical-Magnetic Materials."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} yeni düzeltme ({bos} zaten doğruymuş, {atlanan} önceki partide karara bağlanmış), toplam {len(kayitlar)}")


if __name__ == "__main__":
    main()
