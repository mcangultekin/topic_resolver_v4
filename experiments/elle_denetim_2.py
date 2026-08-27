"""Elle denetim, 2. parti: hata oranı en yüksek beş klinik subfield.

`subfield_havuzlari.py` bu subfield'ların aday havuzunu düzeltti (doğru yaprak
artık havuzda), ama otomatik top-1 seçimi güvenilir çıkmadı — BGE-M3 kısa
Türkçe klinik uzmanlık adları arasında ayrım yapamıyor (ölçüldü: doğru cevap
listede ama skor farkı 0.53'e karşı 0.51, yani gürültü). Bu yüzden seçim elle
yapıldı; aday listeleri yalnızca inceleme malzemesi olarak kullanıldı.

Bazı kararlar havuzun dışına çıkıyor (ör. Dupuytren kontraktürü -> El Cerrahisi):
elle seçimde havuz bir kısıt değil, yalnızca öneri kaynağı.

Kapsam: Rheumatology (24), Dermatology (13), Nutrition and Dietetics (17),
Hepatology (6), Oral Surgery (5). 1. partide (sim<0.50) zaten karara bağlanmış
topic'ler burada tekrar ele alınmadı.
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
    # --- Rheumatology
    "T10418": (445, "Pelvik taban bozuklukları ürojinekoloji alanı"),
    "T10105": (441, "Osteoartrit doğrudan romatoloji ve artrit"),
    "T10200": (441, "Romatoid artrit doğrudan romatoloji ve artrit"),
    "T10499": (411, "Folat ve B12 eksikliği anemileri hematoloji"),
    "T10975": (436, "Kemik tümörleri ortopedik onkoloji; ortopedi"),
    "T12438": (400, "Ürtiker alerjik bir tablo"),
    "T11092": (441, "Spondiloartrit romatoloji"),
    "T12110": (360, "Kemik ve diş proteinleri kraniyofasiyal biyoloji"),
    "T12866": (445, "Ürolojik ve üreme sağlığı üroloji"),
    "T12604": (444, "Glikojen depo hastalıkları kalıtsal metabolik hastalık"),
    "T12800": (441, "Sinovyal patolojiler romatoloji"),
    "T13313": (321, "Dupuytren kontraktürü el cerrahisi"),
    "T13328": (436, "Osteomiyelit ve kemik hastalıkları ortopedi"),
    "T13452": (474, "GDF15 metabolik/kardiyak biyobelirteç"),
    "T14015": (433, "Otitis media kulak burun boğaz"),
    "T13543": (433, "Orofaringeal anatomi ve patolojiler kulak burun boğaz"),
    "T12960": (436, "Heterotopik ossifikasyon ortopedi"),
    "T14057": (441, "Hipertrofik osteoartropati romatoloji"),
    # --- Dermatology
    "T13597": (421, "Dermatoloji tarihi yine dermatoloji"),
    "T10837": (421, "Deri hastalıkları dermatoloji"),
    "T11013": (421, "Deri korunması ve yaşlanması dermatoloji"),
    "T11033": (421, "Kontakt dermatit dermatoloji"),
    "T11868": (421, "Deri kanseri ve lezyonları dermatoloji"),
    "T11172": (421, "Dermatolojik tedaviler dermatoloji"),
    "T11553": (421, "Akne ve rozasea dermatoloji"),
    "T11322": (328, "Yüz gençleştirme ve cerrahisi plastik ve estetik cerrahi"),
    "T12433": (421, "Diyabetin deri bulguları dermatoloji"),
    "T12796": (421, "COVID-19'un deri bulguları dermatoloji"),
    "T12731": (421, "Hidradenitis suppurativa dermatoloji"),
    # --- Hepatology
    "T10337": (329, "Karaciğer nakli organ nakli"),
    "T10966": (423, "Karaciğer fizyolojisi ve patolojisi hepatoloji"),
    "T11834": (423, "Karaciğer hastalıkları ve bağışıklık hepatoloji"),
    "T12025": (423, "Hepatit virüsleri ve epidemiyolojisi hepatoloji"),
    # --- Oral Surgery
    "T10359": (361, "Dental implant teknikleri oral implantoloji"),
    "T10536": (359, "Kök kanal tedavisi endodonti"),
    "T11787": (362, "Oral ve maksillofasiyal patoloji oral tıp ve patoloji"),
    "T11363": (355, "Dental radyografi ağız, diş ve çene radyolojisi"),
    "T12145": (358, "Dental anksiyete ve anestezi diş terapötikleri ve farmakoloji"),
    # --- Nutrition and Dietetics
    "T10596": (311, "Çocuk beslenmesi ve suya erişim halk sağlığı beslenmesi"),
    "T10140": (309, "Gıda bileşimi ve özellikleri doğrudan bu yaprak"),
    "T10858": (312, "Klinik beslenme ve gastroenteroloji klinik beslenme"),
    "T10915": (476, "Eser elementler tıbbi biyokimya - inorganik"),
    "T10387": (478, "Yağ asitleri tıbbi biyokimya - lipidler"),
    "T11294": (311, "Bebek beslenmesi halk sağlığı beslenmesi"),
    "T11584": (429, "Biyokimyasal analiz ve algılama klinik kimya"),
    "T11107": (476, "Selenyum tıbbi biyokimya - inorganik"),
    "T12554": (307, "C vitamini ve antioksidanlar beslenme bilimi"),
    "T12314": (309, "Kuruyemiş bileşimi gıda özellikleri"),
    "T12873": (314, "Beslenme ve gıda davranışı yeme davranışları"),
    "T12075": (311, "Sodyum alımı halk sağlığı beslenmesi"),
    "T12280": (476, "Magnezyum tıbbi biyokimya - inorganik"),
    "T13004": (307, "K vitamini beslenme bilimi"),
    "T13479": (307, "Gıda bilimi ve beslenme çalışmaları beslenme bilimi"),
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

    yeni = 0
    for topic_id, (yaprak_id, gerekce) in KARARLAR.items():
        if topic_id in kayitlar:
            raise SystemExit(f"{topic_id} 1. partide zaten karara bağlanmış")
        topic = catalog.require(topic_id)
        node = tax.require(yaprak_id)
        if not node.is_leaf:
            raise SystemExit(f"{yaprak_id} yaprak değil")
        kayitlar[topic_id] = {
            "topic_id": topic_id,
            "topic_name": topic.display_name,
            "eski_leaf_id": ham[topic_id]["ukod_leaf_id"],
            "eski_leaf_tr": ham[topic_id]["ukod_leaf_tr"],
            "yeni_leaf_id": yaprak_id,
            "yeni_leaf_tr": node.tr,
            "yeni_yol": " > ".join(node.path_tr[:-1]),
            "gerekce": gerekce,
        }
        yeni += 1

    mevcut["_aciklama"] = (
        "OpenAlex topic -> UKOD yaprak köprüsündeki elle düzeltmeler. "
        "data/raw/ukod_bridge_level3.json'un üzerine uygulanır; ham dosya "
        "değiştirilmez. 1. parti: sim < 0.50 olan 75 eşleşme. "
        "2. parti: hata oranı en yüksek beş klinik subfield "
        "(Rheumatology, Dermatology, Nutrition and Dietetics, Hepatology, Oral Surgery)."
    )
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} yeni düzeltme eklendi, toplam {len(kayitlar)}")


if __name__ == "__main__":
    main()
