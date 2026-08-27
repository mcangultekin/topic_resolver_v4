"""Doğrulama turu, 16. parti: Mechanics of Materials, Electrical Engineering
(kalan), Radiology, Water Science, Computational Theory, Experimental and
Cognitive Psychology, Ocean Engineering, Archeology.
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
    # ---------- Mechanics of Materials
    "T10377": (1915, "Metal ve ince film mekaniği katı mekanik"),
    "T12362": (1926, "Triboloji ve aşınma analizi"),
    "T13261": (1915, "Elastisite ve dalga yayılımı katı mekanik"),
    "T14204": (1806, "Demiryolu sistemleri ve malzeme bilimi inşaat mühendisliği"),
    "T10399": (2008, "Hidrokarbon arama ve rezervuar analizi petrol mühendisliği"),
    "T10396": (1817, "Yorulma ve kırılma mekaniği"),
    "T11854": (1007, "Lazerle uyarılmış spektroskopi ve plazma"),
    "T12537": (1679, "Akış ölçümü ve analizi temel akışkanlar dinamiği"),
    "T11856": (1942, "Termografi ve fotoakustik teknikler malzeme karakterizasyonu"),
    "T14479": (1867, "Dondurma ve kristalizasyon süreçleri kütle transferi"),
    "T10161": (1897, "Kaya mekaniği ve modelleme maden mühendisliği"),
    "T13891": (1917, "Mühendislik tanılama ve güvenilirlik varlık yönetimi"),
    "T11202": (1908, "Pompalarda kavitasyon akım makinaları"),
    "T12252": (1817, "Mekanik gerilme ve yorulma analizi kırılma mekaniği"),
    "T13619": (1811, "Geoteknik ve jeomekanik mühendisliği"),
    "T13772": (1897, "Jeomekanik ve maden mühendisliği"),
    "T13862": (1812, "Zemin ve sonlu elemanlar yöntemi sayısal modelleme"),
    "T10662": (1909, "Ultrasonik ve akustik dalga yayılımı akustik"),
    "T11565": (1915, "Termoelastik ve manyetoelastik olaylar katı mekanik"),
    "T11201": (1944, "Metalurji ve malzeme şekillendirme üretim teknolojileri"),
    "T10514": (1536, "Mühendislikte sayısal yöntemler sayısal analiz"),
    "T12579": (1033, "Müon ve pozitron etkileşimleri nükleer fizik"),
    "T10806": (1859, "Enerjetik malzemeler ve yanma"),
    "T12118": (2961, "Orman biyokütlesi kullanımı"),
    "T11799": (1926, "Yapışma, sürtünme ve yüzey etkileşimleri triboloji"),
    # ---------- Electrical Engineering (kalan)
    "T11249": (1755, "Kablosuz güç aktarımı mühendislik elektromanyetiği"),
    "T13429": (1750, "Elektrik hırsızlığı tespiti"),
    "T11392": (1791, "Kablosuz ağlarda enerji hasadı yenilenebilir enerji"),
    "T12899": (1959, "Mühendislik ve teknoloji yenilikleri mühendislik uygulaması"),
    "T13440": (1755, "Malzemelere elektromanyetik etkiler"),
    # ---------- Radiology, Nuclear Medicine and Imaging
    "T12422": (1686, "Radiomik ve tıbbi görüntülemede makine öğrenmesi"),
    "T11438": (395, "Retina görüntüleme göz hastalıkları"),
    "T11566": (358, "Diş hekimliğinde lazer uygulamaları diş terapötikleri"),
    "T12994": (1686, "Tıpta kızılötesi termografi biyomedikal görüntüleme"),
    "T11775": (1686, "Yapay zeka ile COVID-19 tanısı"),
    "T11395": (388, "Radyofarmasötik kimya radyofarmasi"),
    "T11304": (1686, "İleri nörogörüntüleme teknikleri"),
    "T10642": (1034, "Plazma uygulamaları ve tanılama plazma fiziği"),
    "T10977": (1686, "Optik görüntüleme ve spektroskopi"),
    "T10727": (1686, "Ultrason görüntüleme ve elastografi"),
    "T10563": (395, "Kornea cerrahisi ve bozuklukları göz hastalıkları"),
    "T11377": (395, "Retina ve makula cerrahisi"),
    "T12296": (448, "Otopsi teknikleri adli tıp"),
    "T11910": (416, "Yabancı cisim olguları acil tıp"),
    "T12272": (412, "Kardiyovasküler durumlar ve tedaviler kardiyoloji"),
    "T10522": (1686, "Tıbbi görüntüleme teknikleri"),
    "T11016": (408, "Monoklonal antikor araştırmaları uygulamalı immünoloji"),
    "T10378": (1686, "İleri MRG teknikleri biyomedikal görüntüleme"),
    "T10372": (412, "Kardiyak görüntüleme ve tanı kardiyoloji"),
    "T10954": (471, "Periferik sinir bozuklukları periferik sinir sistemi"),
    "T11885": (455, "Kanser tanısında MRG kanser tanısı"),
    "T10844": (1035, "Radyasyon dozu ve görüntüleme radyofizik"),
    "T11359": (1035, "Radyasyon maruziyeti etkileri radyofizik"),
    "T11894": (440, "Radyoloji uygulamaları ve eğitimi"),
    "T13123": (461, "Onkoloji ve radyoterapideki gelişmeler"),
    "T14275": (2576, "Tarihsel tıbbi araştırma ve tedaviler tıp tarihi"),
    "T11828": (395, "Kornea cerrahisi ve tedavileri göz hastalıkları"),
    "T12484": (339, "Prematüre retinopatisi çocuk göğüs dışı; çocuk sağlığı"),
    # ---------- Water Science and Technology
    "T10016": (1853, "Adsorpsiyon ve biyosorpsiyonla kirletici giderme atıksu arıtma"),
    "T11401": (1899, "Mineral flotasyonu ve ayırma cevher hazırlama"),
    "T10210": (1872, "İleri oksidasyonla su arıtma"),
    "T11969": (1872, "Florür etkileri ve giderimi su arıtma"),
    "T12780": (1715, "Ağır metal kirliliği arıtımı çevre kirliliği"),
    "T11188": (1853, "Koagülasyon ve flokülasyon atıksu arıtma"),
    "T13793": (1436, "Çevresel ve analitik kimya enstrümantal yöntemler"),
    "T12773": (2857, "Su kalitesi ve kaynakları kirletici hidrolojisi"),
    "T11634": (2857, "Su kalitesi ve kirlilik değerlendirmesi"),
    "T12697": (2857, "Su kalitesi izleme teknolojileri"),
    "T14178": (1822, "Çevre bilimi ve su yönetimi su kaynakları mühendisliği"),
    "T14232": (1822, "Su kaynakları yönetimi ve kalitesi"),
    "T12724": (3012, "Su-enerji-gıda nexusu tarımsal su yönetimi"),
    "T13375": (1822, "Bütünleşik su kaynakları yönetimi"),
    "T14323": (3012, "Tarım, su ve sağlık tarımsal su yönetimi"),
    "T12911": (1822, "Su kaynakları ve sürdürülebilirlik"),
    "T10330": (2859, "Hidroloji ve havza yönetimi yüzey suyu hidrolojisi"),
    "T11331": (2857, "Dışkı kirliliği ve su kalitesi kirletici hidrolojisi"),
    "T12577": (1168, "Coğrafya ve çevre çalışmaları çevresel coğrafya"),
    "T10197": (1855, "Membran ayırma teknolojileri ayırma teknolojileri"),
    "T13804": (2181, "Fiziksel aktivite ve eğitim araştırması"),
    # ---------- Computational Theory and Mathematics
    "T10211": (1495, "Hesaplamalı ilaç keşfi biyomoleküler modelleme"),
    "T10792": (1542, "Matris teorisi ve algoritmaları cebir ve sayı teorisi"),
    "T12100": (1557, "Mühendislikte ileri matematiksel modelleme"),
    "T10545": (1535, "Optimizasyon ve varyasyonel analiz"),
    "T11435": (1537, "Polinom ve cebirsel hesaplama sembolik hesaplama"),
    "T11697": (1536, "Sayısal yöntemler ve algoritmalar sayısal analiz"),
    "T13286": (155, "Modelleme ve simülasyon sistemleri"),
    "T12809": (1546, "Temas mekaniği ve varyasyonel eşitsizlikler kısmi diferansiyel denklemler"),
    "T10374": (1547, "İleri graf teorisi kombinatorik"),
    "T10848": (1535, "Çok amaçlı optimizasyon algoritmaları"),
    "T12162": (159, "Hücresel otomatlar yapay yaşam"),
    "T12536": (1552, "Topolojik ve geometrik veri analizi topoloji"),
    "T12541": (1547, "Graf etiketleme problemleri kombinatorik"),
    "T11727": (1549, "İleri cebir ve mantık matematiksel mantık"),
    "T11567": (1544, "Yarıgruplar ve otomat teorisi grup teorisi"),
    "T13182": (1967, "Kuantum nokta hücresel otomat nanoelektronik"),
    "T12002": (60, "Hesaplanabilirlik ve mantık hesaplama karmaşıklığı"),
    "T11063": (149, "Kaba kümeler ve bulanık mantık bulanık hesaplama"),
    "T11125": (168, "Petri ağları sistem modellemede resmi yöntemler"),
    "T12469": (1558, "Kaos ve karmaşıklık matematikte kompleks sistemler"),
    "T12794": (1880, "Uyarlamalı dinamik programlama kontrol mühendisliği"),
    # ---------- Experimental and Cognitive Psychology
    "T11079": (2087, "Eğitimde ve sinirbilimde yaratıcılık biliş"),
    "T13283": (2119, "Ruh sağlığı araştırma konuları klinik psikoloji"),
    "T11118": (2101, "Evrimsel psikoloji ve insan davranışı"),
    "T10667": (2092, "Duygu ve ruh hâli tanıma"),
    "T10547": (810, "Eğitim, başarı ve üstün yetenek özel yetenekli eğitimi"),
    "T11516": (2089, "Görsel ve bilişsel öğrenme süreçleri görsel algı"),
    "T13211": (2090, "Bellek, travma ve tanıklık hafıza ve dikkat"),
    "T12051": (2326, "Dansın çeşitliliği ve etkisi dans ve koreografi"),
    "T10258": (933, "Felsefe ve teorik bilim bilim felsefesi"),
    "T11592": (973, "Fenomenoloji ve varoluşçu felsefe kıta felsefesi"),
    "T10853": (2151, "Anksiyete ve depresyon psikometrisi klasik test kuramları"),
    "T13380": (25, "Ses çalışmaları ve işitsellik ses işleme"),
    "T10316": (470, "Uyku ve ilgili bozukluklar otonom sinir sistemi"),
    "T11577": (2115, "Bilişsel yetenekler ve test zeka gelişimi"),
    "T11373": (2130, "Uyku ve işe bağlı yorgunluk çalışma psikolojisi"),
    "T13471": (2090, "Bilişsel işlevler ve bellek"),
    "T10403": (575, "Sesbilim ve fonoloji fonetik ve konuşma bilimi"),
    "T11148": (578, "Dil, metafor ve biliş sözlükbilim ve anlambilim"),
    "T12032": (2088, "Çoklu duyusal algı ve bütünleşme duyusal süreçler"),
    "T12694": (2087, "Kategorizasyon, algı ve dil biliş"),
    "T13284": (89, "Psikoloji araştırması ve bibliyometri informetrik"),
    # ---------- Ocean Engineering
    "T11801": (2008, "Rezervuar mühendisliği petrol mühendisliği"),
    "T10892": (2009, "Sondaj ve kuyu mühendisliği"),
    "T10969": (1822, "Su kaynakları yönetimi ve optimizasyonu"),
    "T11609": (2874, "Jeofizik yöntemler ve uygulamaları"),
    "T10491": (2008, "Gelişmiş petrol geri kazanımı"),
    "T14412": (2907 - 1, "Deniz ve kıyı araştırmaları kimyasal oşinografi"),
    "T12983": (1837, "Uydu görüntü işleme ve fotogrametri"),
    "T11622": (1732, "Denizcilik seyrüseferi ve güvenliği deniz mühendisliği"),
    "T11500": (1500 if False else 2719, "Tahliye ve kalabalık dinamiği afet yönetimi"),
    "T13885": (2874, "Jeofizik ve sensör teknolojisi"),
    "T12350": (1674, "Akışkan akışlarında parçacık dinamiği çoklu fizik akışları"),
    "T11250": (1791, "Dalga ve rüzgar enerjisi sistemleri yenilenebilir enerji"),
    "T11284": (1859, "Kömür özellikleri ve kullanımı"),
    "T13578": (277, "Taşsinekleri taksonomisi entomoloji"),
    "T14359": (519, "Sulak alan yönetimi ve korunması yaban hayatı yönetimi"),
    "T12071": (2905, "Deniz biyolojisi ve çevre kimyası kimyasal oşinografi"),
    "T11192": (1740, "Sualtı araçları ve haberleşme deniz mühendisliği"),
    "T13050": (2009, "Petrol ve gaz üretim teknikleri"),
    "T13282": (1836, "Otomatik yol ve bina çıkarımı fotogrametri"),
    # ---------- Archeology
    "T13070": (2469, "Kültürel kimlik ve miras kültürel miras koleksiyonları"),
    "T11846": (2469, "Kültürel miras yönetimi ve korunması"),
    "T13742": (2403, "Metalurji ve kültürel eserler arkeoloji bilimi"),
    "T12307": (2445, "Eski Yakındoğu tarihi eski Önasya tarihi"),
    "T14388": (2480, "Ortaçağ Avrupa tarihi ve mimarisi"),
    "T10992": (1207, "Adli antropoloji ve biyoarkeoloji"),
    "T13409": (2403, "Paleopatoloji ve eski hastalıklar arkeoloji bilimi"),
    "T14197": (2477 + 3, "Ortaçağ İberya tarihsel çalışmaları ortaçağ Avrupa tarihi"),
    "T13599": (2358 + 3, "Mimari ve kültürel etkiler sanat tarihi"),
    "T12555": (2406, "Eski Mısır ve arkeoloji Asya-Afrika arkeolojisi"),
    "T11212": (2403, "Kültürel miras malzeme analizi arkeoloji bilimi"),
    "T13198": (2513, "Tarihsel, dini ve felsefi çalışmalar dinler tarihi"),
    "T13831": (2403, "Arkeolojik ve jeolojik çalışmalar"),
    "T13339": (2422, "Peyzaj ve kültür çalışmaları peyzaj arkeolojisi"),
}

ONAYLAR: list[str] = [
    "T10219", "T10221", "T12971", "T11558", "T13856", "T14276", "T11185",
    "T10424", "T10305", "T10454", "T10573", "T12451", "T14502", "T12277",
    "T10624", "T10175", "T10228", "T12309", "T10603", "T11343", "T11052",
    "T10278", "T10504", "T13093", "T11102", "T12737", "T13183",
    "T13523", "T10142", "T10720", "T11079" if False else "T11577",
    "T11604", "T13925", "T11857", "T13068", "T12624", "T13372", "T13714",
    "T13256", "T13621", "T12345" if False else "T14506",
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
        node = tax.require(yaprak_id)
        if not node.is_leaf:
            raise SystemExit(f"{topic_id}: [{yaprak_id}] yaprak değil -> {node.tr}")
        if node.tr.rstrip().endswith("(Diğer)"):
            raise SystemExit(f"{topic_id} torba yaprağa gidiyor: {node.tr}")
        if yaprak_id == ham[topic_id]["ukod_leaf_id"]:
            bos += 1
            continue
        kayitlar[topic_id] = {
            "topic_id": topic_id, "topic_name": catalog.require(topic_id).display_name,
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
        ", (23) doğrulama turu 16: Mechanics of Materials / Radiology / Water Science / Computational Theory / Cognitive Psychology / Ocean Engineering / Archeology."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    mevcut["onaylananlar"] = sorted(onaylar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} düzeltme ({bos} zaten doğru, {atlanan} atlandı) | {onay_yeni} onay | toplam {len(kayitlar)+len(onaylar)}")


if __name__ == "__main__":
    main()
