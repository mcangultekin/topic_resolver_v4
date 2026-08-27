"""Doğrulama turu, 14. parti: Civil and Structural Engineering,
Strategy and Management, Law, Pharmacology, Food Science,
Management Science and Operations Research.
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
    # ---------- Civil and Structural Engineering
    "T13511": (1843, "Jeodezik ölçümler ve mühendislik yapıları yer ölçümü"),
    "T13941": (1897, "Geoteknik ve maden mühendisliği"),
    "T10716": (3056, "Toprak ve doymamış akış toprak fiziği"),
    "T11978": (1921, "Zemin mekaniği ve araç dinamiği makine teorisi"),
    "T10690": (1912, "Titreşim kontrolü ve reolojik akışkanlar"),
    "T12435": (1912, "Kanatçık disk titreşim dinamiği"),
    "T14156": (1959, "Mühendislikte uygulamalı araştırma mühendislik uygulaması"),
    "T12482": (1897, "Tünel açma ve kaya mekaniği maden mühendisliği"),
    "T11870": (1812, "Yapısal analiz ve optimizasyon sayısal modelleme"),
    "T12865": (1899, "Atık barajı yönetimi cevher hazırlama"),
    "T11220": (1822, "Su sistemleri ve optimizasyonu su kaynakları mühendisliği"),
    "T12022": (1810, "Hidrolik akış ve yapılar hidromekanik"),
    "T13601": (1600, "Kentsel ulaşım sistemleri ulaşım planlaması"),
    "T13527": (2770, "Ulaştırma sistemleri ve lojistik"),
    "T14146": (1808, "Deprem ve tsunami etkileri deprem mühendisliği"),
    "T11115": (1535, "Topoloji optimizasyonu matematikte optimizasyon"),
    "T12442": (1669, "Isıl ışınım ve soğutma teknolojileri ısı transferi"),
    "T10264": (1825, "Asfalt kaplama performansı ulaştırma mühendisliği"),
    # ---------- Strategy and Management
    "T14362": (1090, "Hukuki ve tıbbi çalışmalar hukuk teorisi"),
    "T12675": (2679, "Finansal raporlama ve değerleme iç kontrol"),
    "T13901": (894, "Devlet kapitalizmi ve finansal yönetişim politik ekonomi"),
    "T12185": (1110, "Düzenleme ve uyum çalışmaları idare hukuku"),
    "T13810": (1151, "Hukuki sistemler ve kurumlar yasal kurumlar"),
    "T13703": (2739, "Eğitim ve işletmede dikkat ekonomisi strateji"),
    "T11437": (2692, "Dijital platformlar ve ekonomi dijital pazarlama"),
    "T13384": (880, "Bölgesel ekonomik kalkınma ve yenilik"),
    "T12958": (896, "Dijital ekonomi ve dönüşüm sanayi ekonomisi"),
    "T12779": (913, "Kamu ihaleleri ve politikası kamu ekonomisi"),
    "T12662": (923, "Tarımda dijitalleşme ve ekonomik kalkınma tarım ekonomisi"),
    "T14102": (1128, "Kurumsal yönetişim ve hukuk şirketler hukuku"),
    "T12040": (1140, "Uluslararası tahkim ve yatırım hukuku"),
    "T12225": (894, "Siyasi etki ve kurumsal stratejiler politik ekonomi"),
    "T13191": (1104, "Uyuşmazlık çözümü ve toplu davalar medeni usul"),
    "T13439": (926, "Ulaştırma ve ekonomi politikaları ulaşım ekonomisi"),
    "T12121": (2728, "Kooperatif çalışmaları küçük işletme yönetimi"),
    # ---------- Law
    "T12148": (1134, "Brezilya hukuk sorunları karşılaştırmalı hukuk"),
    "T14012": (1134, "Karşılaştırmalı ve uluslararası hukuk çalışmaları"),
    "T12374": (1122, "Avrupa ve uluslararası sözleşme hukuku"),
    "T12775": (1134, "Güney Afrika hukuk sorunları karşılaştırmalı hukuk"),
    "T14493": (1087, "Ceza hukuku ve delil"),
    "T10802": (1107, "Yargısal ve anayasal çalışmalar anayasa hukuku"),
    "T14448": (1133, "AB hukuku ve politika analizi Avrupa Birliği hukuku"),
    "T14397": (1134, "Endonezya hukuk ve düzenleme analizi"),
    "T13357": (1121, "Mülkiyet hakları ve hukuki doktrin mülkiyet hukuku"),
    "T13583": (1104, "Jüri karar süreçleri medeni usul"),
    "T14013": (1090, "Hukuk dili ve yorumu hukuk teorisi"),
    "T14259": (1114, "Yasal haklar ve insan hakları"),
    "T12895": (1078, "Çevre hukuku ve politikası"),
    "T13170": (1114, "Ayrımcılık ve eşitlik hukuku insan hakları hukuku"),
    "T14206": (1078, "Hayvan hukuku ve refahı çevre ve kaynaklar hukuku"),
    "T13528": (1078, "Su kaynakları ve yönetişimi çevre hukuku"),
    "T12736": (1087, "Ceza adaleti ve penoloji ceza hukuku"),
    "T13101": (1094, "Hukuk ve sosyal adalet sosyo-yasal araştırma"),
    "T14497": (1318, "Latin Amerika'da toplumsal sorunlar sosyal politika"),
    "T13021": (2893, "Jeoloji ve çevresel etki çalışmaları"),
    "T14017": (1088, "Eğitimde hukuki sorunlar hukuk eğitimi"),
    "T13364": (1086, "Dijitalleşme, hukuk ve düzenleme bilişim hukuku"),
    "T14258": (1090, "Hukuki ve politika sorunları hukuk teorisi"),
    "T14255": (1109, "Avrupa hukuku ve göç göç hukuku"),
    "T13139": (1134, "Polonya hukuki ve toplumsal sorunları"),
    "T14234": (1111, "Veri mahremiyeti ve siber güvenlik kişisel veriler"),
    "T13573": (1110, "Devlet, hukuk ve bilgi yönetimi idare hukuku"),
    "T14196": (2562, "Warburg merkezli disiplinlerarası çalışmalar beşeri bilimler tarihi"),
    # ---------- Pharmacology
    "T13130": (379, "Bitkilerin biyolojik ve farmakolojik çalışmaları farmakognozi"),
    "T12347": (3046, "Zencefil ve Zingiberaceae tıbbi ve aromatik bitkiler"),
    "T13335": (379, "Tıbbi bitkilerin farmakolojik etkileri farmakognozi"),
    "T14360": (3046, "Psidium guajava ekstraktları"),
    "T13798": (3046, "Şerbetçiotu kimyası"),
    "T13921": (1436, "Biyolojik boyalar ve fitokimyasallar enstrümantal yöntemler"),
    "T13719": (379, "Fitokimya ve biyoaktivite farmakognozi"),
    "T13322": (3046, "Hibiscus bitkisi araştırmaları"),
    "T10414": (391, "Kannabis ve kannabinoid araştırmaları toksikoloji"),
    "T11465": (391, "İlaca bağlı hepatotoksisite toksikoloji"),
    "T11264": (2911, "Kahve araştırmaları ve etkileri meyve yetiştirme"),
    "T12059": (1479, "Berberin ve alkaloidler doğal ürün kimyası"),
    "T12582": (1479, "Tıpta flavonoidler doğal ürün kimyası"),
    "T14331": (379, "Tıbbi bitki farmakodinamiği farmakognozi"),
    "T13505": (390, "Apelin ile ilgili biyomedikal araştırma tıbbi farmakoloji"),
    "T10678": (390, "İnflamatuvar aracılar ve NSAİİ etkileri tıbbi farmakoloji"),
    "T14028": (391, "Sağlık ve zehir araştırmaları toksikoloji"),
    "T13095": (379, "Bitki temelli tıbbi araştırma farmakognozi"),
    "T12649": (1479, "Alkaloidlerin sentezi ve farmakolojisi"),
    "T13037": (379, "Piperaceae kimyasal ve biyolojik çalışmaları"),
    "T14108": (386, "Tıbbi ve farmasötik çalışmalar klinik eczacılık"),
    "T10252": (1479, "Mikrobiyal doğal ürünler ve biyosentez"),
    "T11085": (299, "Mantar biyolojisi ve uygulamaları mikoloji"),
    "T11036": (387, "Antibiyotik farmakokinetiği klinik farmakoloji"),
    "T13767": (293, "Sülük biyolojisi omurgasız biyolojisi"),
    "T13809": (989, "Felsefe, sağlık ve toplum tıp etiği"),
    "T12817": (379, "Doğal bileşiklerin farmakolojik etkileri farmakognozi"),
    "T11071": (2119, "Majör depresyon tedavisi klinik psikoloji"),
    "T11117": (387, "İlaca bağlı advers reaksiyonlar klinik farmakoloji"),
    "T12023": (469, "Kolinesteraz ve nörodejeneratif hastalıklar nöroloji"),
    "T11649": (376, "İlaç endüstrisi ve sağlık eczacılık işletmeciliği"),
    "T13023": (1481, "Organik bileşiklerin sentezi organik kimyasal sentez"),
    "T13365": (390, "Tıbbi ozon araştırmaları tıbbi farmakoloji"),
    # ---------- Food Science
    "T12468": (1035, "Radyasyon etkileri ve dozimetri radyofizik"),
    "T13857": (1897, "Madencilik ve endüstriyel süreçler maden mühendisliği"),
    "T13871": (2930, "Melamin tespiti gıda kimyası"),
    "T11925": (2754, "Mutfak kültürü ve turizm gastronomi"),
    "T14010": (2989, "Gıda endüstrisi ve sucul biyoloji su ürünleri teknolojileri"),
    "T12403": (177, "Tohum ve bitki biyokimyası"),
    "T14242": (311, "Beslenme, sağlık ve toplum halk sağlığı beslenmesi"),
    "T14124": (2754, "Gıda, beslenme ve kültürel pratikler gastronomi"),
    "T11745": (3041, "Patates bitkisi araştırmaları tahıllar ve baklagiller"),
    "T12048": (2936, "Mikrokapsülleme ve kurutma kurutma teknolojileri"),
    "T12330": (182, "Botanik araştırma ve uygulamalar bitki morfolojisi"),
    "T13670": (2911, "Ziziphus jujuba çalışmaları meyve yetiştirme"),
    "T14438": (1436, "İleri bilimsel araştırma yöntemleri enstrümantal yöntemler"),
    "T12192": (1871, "Polisakkarit bileşimi polimer bilimi"),
    "T13540": (292, "Hayvan çeşitliliği ve sağlığı omurgalı biyolojisi"),
    "T12181": (3034, "Tarımsal ve biyolojik araştırma agronomi"),
    # ---------- Management Science and Operations Research
    "T10050": (2027, "Çok ölçütlü karar verme"),
    "T10357": (1521, "Veri zarflama analiziyle etkinlik yöneylem"),
    "T11918": (1522, "Tahmin teknikleri zaman serileri"),
    "T11798": (1509, "Optimal deney tasarımı istatistiksel deney tasarımı"),
    "T11413": (2635, "Risk ve portföy optimizasyonu yatırım yönetimi"),
    "T14222": (3, "Bilgi yönetimi ve teknolojisi bilgi modelleme"),
    "T11810": (1558, "Karmaşık sistemler ve karar verme matematikte kompleks sistemler"),
    "T13886": (2742, "Operasyon yönetimi teknikleri üretim ve operasyon yönetimi"),
    "T14260": (135, "Yapay zeka ve büyük verinin işletmeye etkisi büyük veri"),
    "T14221": (1876, "Aktif karbon ve odun kömürü toz ve parçacık teknolojisi"),
    "T12010": (2155, "Değerlendirme ve performans ölçümü örgütsel değişim"),
    "T14509": (1383, "Demografik modelleme ve iklim uyumu sosyal demografi"),
    "T13609": (902, "Rusya'da ekonomik ve sosyal sorunlar bölgesel iktisat"),
    "T10395": (1815, "İnşaat proje yönetimi yapım mühendisliği"),
    "T12177": (1521, "Kaynak kısıtlı proje çizelgeleme yöneylem"),
    "T11719": (139, "Veri kalitesi ve yönetimi"),
    "T13587": (1388, "Q metodolojisi uygulamaları niteliksel yöntemler"),
    "T11182": (893, "Açık artırma teorisi oyun teorisi"),
    "T11671": (149, "Bulanık ve esnek küme teorisi bulanık hesaplama"),
    "T12659": (2723, "Yenilik yayılımı ve öngörüsü inovasyon yönetimi"),
    "T11195": (155, "Simülasyon teknikleri modelleme ve simülasyon"),
    "T10467": (2153, "Psikometrik metodolojiler modelleme"),
    "T11031": (893, "Oyun teorisi ve uygulamaları"),
    "T11720": (1516, "Olasılık ve risk modelleri olasılıksal analiz"),
    "T12401": (1521, "Çizelgeleme çözümleri yöneylem"),
    "T12101": (100, "Bandit algoritmaları takviyeli öğrenme"),
}

ONAYLAR: list[str] = [
    # Civil — geoteknik/yapı/beton yaprakları doğru
    "T12233", "T13236", "T11375", "T10233", "T13596", "T12487", "T10534",
    "T11874", "T13852", "T11850", "T10687", "T11352", "T12940", "T12152",
    "T12293", "T14445", "T13031", "T13808", "T10160", "T10713", "T11606",
    "T12102", "T11807", "T10033",
    # Strategy — yönetim yaprakları doğru
    "T10910", "T13957", "T11849", "T10003", "T13402", "T10539", "T11552",
    "T11864", "T10415", "T12428", "T10115", "T12738", "T13616", "T12815",
    "T13204", "T13137", "T11939", "T14058", "T13151", "T12933", "T12751",
    "T14356", "T13164", "T12905", "T13706",
    # Law
    "T12954", "T12982", "T11876", "T14115", "T13877", "T14268", "T12755",
    "T13842", "T14432", "T13096", "T13336", "T13879",
    # Pharmacology
    "T10375", "T12539", "T13970",
    # Food Science
    "T12385", "T14127", "T11957", "T11423", "T12486", "T13165", "T10141",
    "T10486", "T10225", "T10650", "T10411", "T12114", "T12349", "T10750",
    "T14272", "T12583",
    # MSOR — adı konu bütünlüğü taşımayanlar
    "T13480", "T14328", "T13612", "T14369", "T12926", "T14465", "T12659",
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
        leaf_id = ham[topic_id]["ukod_leaf_id"]
        onaylar[topic_id] = {
            "topic_id": topic_id, "topic_name": catalog.require(topic_id).display_name,
            "leaf_id": leaf_id, "leaf_tr": tax.require(leaf_id).tr,
        }
        onay_yeni += 1

    mevcut["_aciklama"] = mevcut["_aciklama"].rstrip(".") + \
        ", (21) doğrulama turu 14: Civil Engineering / Strategy / Law / Pharmacology / Food Science / MSOR."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    mevcut["onaylananlar"] = sorted(onaylar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} düzeltme ({bos} zaten doğru, {atlanan} atlandı) | {onay_yeni} onay | toplam {len(kayitlar)+len(onaylar)}")


if __name__ == "__main__":
    main()
