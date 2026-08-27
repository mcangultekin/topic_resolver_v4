"""Doğrulama turu, 11. parti: Hematology, Immunology (kalan), Anthropology,
Condensed Matter Physics, Obstetrics and Gynecology,
General Economics/Econometrics and Finance.

`Anthropology` altındaki 10 konu "Toplumsal Cinsiyet ve Cinsellik
Antropolojisi" yaprağına düşmüştü — Pleistosen homininleri, klasik antikite,
Avustralya yerli kültürü ve cenaze pratikleri dahil. Hiçbiri toplumsal
cinsiyet antropolojisi değil.

`Hematology` ve `Immunology`de mevcut eşleşmeler büyük ölçüde doğruydu;
yalnızca daha özgül bir yaprağın bulunduğu konular taşındı.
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
    # ---------- Hematology (yalnızca daha özgül yaprağı olanlar)
    "T10309": (452, "Akut miyeloid lösemi hematolojik tümörler"),
    "T10649": (452, "Multipl miyelom hematolojik tümörler"),
    "T11215": (452, "Kronik miyeloid lösemi hematolojik tümörler"),
    "T10345": (487, "Hematopoetik kök hücre nakli rejeneratif tıp"),
    "T12548": (323, "Hemostaz ve unutulan cerrahi malzeme genel cerrahi"),
    # ---------- Immunology (kalan)
    "T10580": (408, "İmmünoterapi ve bağışıklık yanıtları uygulamalı immünoloji"),
    "T10031": (402, "T ve B hücre immünolojisi hücresel immünoloji"),
    "T11313": (407, "Kanserde bağışıklık hücreleri tümör immünolojisi"),
    "T13254": (403, "Makrofaj göç inhibitör faktörü humoural immünoloji"),
    "T14165": (429, "İnflamasyon biyobelirteçleri klinik kimya"),
    "T10993": (401, "Kompleman sistemi doğuştan bağışıklık"),
    "T11597": (401, "Nötrofil ve miyeloperoksidaz doğuştan bağışıklık"),
    "T12672": (401, "Fagositoz ve bağışıklık düzenlemesi doğuştan bağışıklık"),
    "T13410": (408, "Bağışıklık yanıtları ve aşılama uygulamalı immünoloji"),
    "T11020": (402, "Bağışıklık hücre işlevi hücresel immünoloji"),
    # ---------- Anthropology
    "T10165": (2446, "Klasik antikite çalışmaları eski Yunan ve Roma tarihi"),
    "T12532": (2424, "Tarihsel ve kültürel arkeoloji çalışmaları"),
    "T14395": (2432, "Afrika tarihi ve kültürü çağdaş Afrika tarihi"),
    "T10421": (2421, "Pleistosen homininleri paleolitik çağ arkeolojisi"),
    "T14208": (1328, "Ölüm ve cenaze pratikleri din antropolojisi"),
    "T13705": (1329, "Avustralya yerli kültürü ve tarihi etnoloji"),
    "T10149": (1329, "Antropolojik çalışmalar etnoloji"),
    "T13864": (1329, "Yerli kültürler ve tarih etnoloji"),
    "T14123": (1338, "Dekolonyal düşünce siyasal antropoloji"),
    "T13741": (1329, "Kültürlerarası ve toplumsal analiz etnoloji"),
    "T14162": (630, "Tarihsel ve edebi çalışmalar karşılaştırmalı edebiyat"),
    "T13215": (2515, "Küresel denizcilik ve sömürge tarihleri emperyalizm tarihi"),
    "T12144": (2515, "Sömürgecilik, kölelik ve ticaret"),
    "T13019": (2432, "Afrika çalışmaları ve jeopolitik çağdaş Afrika tarihi"),
    "T13669": (1426, "Çin'in küresel etkisi ve göç Uzakdoğu çalışmaları"),
    "T12890": (2518, "Avrasya değişim ağları küresel ve dünya tarihi"),
    "T12512": (2434, "Sömürge Brezilya tarihi çağdaş Amerika tarihi"),
    "T12498": (1374, "Latin Amerika kültürel siyaseti kültür sosyolojisi"),
    "T14031": (2741, "Küresel ve kültürlerarası yönetim uluslararası işletme"),
    "T13665": (1367, "Hukuki ve kültürel çalışmalar hukuk sosyolojisi"),
    "T12872": (2436, "Filipinler tarihi ve kültürü çağdaş Asya tarihi"),
    "T14289": (1339, "Antropoloji: etik, tarih, kültür"),
    "T14332": (579, "Avrupa dilbilimi ve antropolojisi tarihsel dilbilim"),
    "T14041": (591, "Orta Avrupa edebiyat çalışmaları Avrupa dilleri"),
    "T13939": (2403, "Arkeoloji ve doğa tarihi arkeoloji bilimi"),
    # ---------- Condensed Matter Physics
    "T10591": (1062, "Teorik ve hesaplamalı fizik yoğun madde modellemesi"),
    "T10037": (1063, "Süperiletkenlik ve manyetizma fiziği"),
    "T12762": (1061, "Kristalografi ve radyasyon olayları yoğun madde karakterizasyonu"),
    "T11486": (1885, "Mikro ve nano robotik mikro-manipülasyon"),
    "T11682": (1062, "İleri yoğun madde fiziği"),
    "T10099": (1779, "GaN esaslı yarı iletken cihazlar"),
    "T10681": (1064, "Nadir toprak ve aktinit bileşikleri yapısal özellikler"),
    "T12491": (1063, "MgB2'de süperiletkenlik"),
    # ---------- Obstetrics and Gynecology
    "T10453": (2172, "Maternal ve perinatal sağlık müdahaleleri ebelik"),
    "T10668": (326, "Endometriyum ve serviks kanseri jinekolojik onkoloji"),
    "T10989": (509, "Uterin miyomlar kadın hastalıkları ve doğum"),
    "T12634": (445, "Üreteral girişimler üroloji"),
    "T10290": (509, "Gebelik ve preeklampsi kadın hastalıkları ve doğum"),
    "T10673": (422, "Gestasyonel diyabet endokrinoloji"),
    "T11987": (510, "COVID-19'un üremeye etkisi üreme tıbbı"),
    # ---------- General Economics, Econometrics and Finance
    "T10128": (904, "Küresel ticaret ve ekonomi dış ticaret"),
    "T10007": (868, "Para politikası ve ekonomik etki"),
    "T13172": (902, "Ukrayna'da ekonomik sorunlar bölgesel iktisat"),
    "T13473": (880, "Ekonomik bölgeler ve bölgesel kalkınma bölgesel ekonomi"),
    "T13498": (896, "Ekonomik kalkınma ve dijital dönüşüm sanayi ekonomisi"),
    "T11823": (885, "Doğal kaynaklar ve ekonomik kalkınma"),
    "T14112": (889, "Ekonomik, finansal ve politika analizi iktisat teorisi"),
    "T13475": (1086, "Hukukta dijital dönüşüm bilişim ve teknoloji hukuku"),
    "T13346": (2627, "Finansal hizmetlerde dijital dönüşüm finansal piyasalar ve kurumlar"),
    "T11599": (2770, "Havacılık sektörü analizi ulaşım ve lojistik"),
    "T13499": (2770, "Ekonomik sistemler ve lojistik yönetimi"),
    "T11742": (889, "Ekonomi teorisi ve politikası iktisat teorisi"),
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
        ", (18) doğrulama turu 11: Hematology / Immunology / Anthropology / Condensed Matter Physics / Obstetrics / General Economics."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} yeni düzeltme ({bos} zaten doğruymuş, {atlanan} atlandı), toplam {len(kayitlar)}")


if __name__ == "__main__":
    main()
