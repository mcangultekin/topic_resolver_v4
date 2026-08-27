"""Doğrulama turu, 20. parti: 20 orta boy subfield."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.catalog.ukod import load_taxonomy

KARARLAR: dict[str, tuple[int, str]] = {
    # Cellular and Molecular Neuroscience
    "T10077": (389, "Sinirbilim ve nörofarmakoloji temel farmakoloji"),
    "T10949": (270, "Genetik nörodejeneratif hastalıklar nörogenetik"),
    "T11601": (1696, "Sinirbilim ve sinir mühendisliği"),
    "T10483": (471, "Sinir hasarı ve rejenerasyonu periferik sinir sistemi"),
    "T12331": (270, "Kalıtsal nörolojik bozukluklar nörogenetik"),
    "T13446": (379, "Antioksidanlar ve Portulaca oleracea farmakognozi"),
    "T13991": (211, "Nükleer reseptörler ve sinyal reseptörler ve membran biyolojisi"),
    "T10423": (288, "Nörobiyoloji ve böcek fizyolojisi hayvan nörobiyolojisi"),
    "T10814": (288, "Nöropeptitler ve hayvan fizyolojisi"),
    "T12236": (271, "Fotoreseptör ve optogenetik"),
    "T12061": (467, "Akson yönlendirme hücresel sinir sistemi"),
    "T10056": (2100, "Nörotransmiter reseptörlerinin davranışa etkisi davranışsal sinirbilim"),
    "T11406": (318, "Beyin omurilik sıvısı ve hidrosefali beyin ve sinir cerrahisi"),
    # Cancer Research
    "T10433": (391, "Karsinojenler ve genotoksisite toksikoloji"),
    "T11547": (1479, "Seskiterpenler ve Asteraceae doğal ürün kimyası"),
    "T13971": (1494, "Sentez ve biyolojik aktivite aktif moleküller"),
    "T13943": (277, "Böcek biyolojisi ve toksikolojisi entomoloji"),
    "T10062": (264, "Hastalık düzenlenmesinde mikroRNA gen ifadesi"),
    "T11591": (213, "NF-κB sinyal yolakları sinyal iletimi"),
    "T13350": (2984, "Miksozoan parazitler balık hastalıkları"),
    "T10631": (205, "Kanser, hipoksi ve metabolizma hücre metabolizması"),
    "T10183": (458, "Meme kanseri tedavi çalışmaları kemoterapi"),
    "T11287": (453, "Kanser genomiği ve tanısı kanser genetiği"),
    "T10515": (216, "Kanserle ilişkili moleküler mekanizmalar kanser biyolojisi"),
    "T10620": (202, "Proteaz ve inhibitör mekanizmaları enzimler"),
    "T12465": (205, "Kanser, lipidler ve metabolizma"),
    # Spectroscopy
    "T11111": (1009, "Spektroskopi ve lazer uygulamaları"),
    "T12748": (1433, "Moleküler spektroskopi ve kiralite analitik spektrometri"),
    "T11809": (1433, "İleri NMR teknikleri"),
    "T12967": (1433, "Moleküler spektroskopi ve yapı"),
    "T10908": (1440, "Analitik kimya ve kromatografi separasyon bilimi"),
    "T13675": (1444, "Sıvılarda difüzyon katsayıları fiziksel kimya"),
    "T10683": (1433, "Kütle spektrometrisi teknikleri"),
    "T10519": (195, "İleri proteomik teknikleri proteomik ve metabolomik"),
    "T10532": (1439, "Moleküler sensörler ve iyon tespiti sensör teknolojisi"),
    "T12195": (1935, "Aerojeller ve ısı yalıtımı fonksiyonel malzemeler"),
    "T13604": (1444, "Adsorpsiyon ve termodinamik özellikler fiziksel kimya"),
    "T14068": (1444, "Organik ve inorganik kimyasal reaksiyonlar"),
    # Nature and Landscape Conservation
    "T10302": (2985, "Balık ekolojisi ve yönetimi balıkçılık amenajmanı"),
    "T11387": (2980, "İhtiyoloji ve deniz biyolojisi balık biyolojisi"),
    "T12014": (2980, "Balık biyolojisi ve davranışı"),
    "T10005": (224, "Ekoloji ve bitki örtüsü dinamiği karasal ekoloji"),
    "T11955": (1596, "Kentsel ve mekansal planlama"),
    "T11656": (292, "Kaplumbağa biyolojisi ve korunması omurgalı biyolojisi"),
    "T12870": (2970, "Fidan büyümesi ve hayatta kalması orman yetiştirme"),
    "T12819": (935, "Çevre felsefesi ve etiği"),
    "T11880": (2964, "Orman ekolojisi ve yönetimi orman ekosistemleri"),
    "T12965": (519, "Yaban hayatı koruma ve kriminoloji"),
    # Safety, Risk, Reliability and Quality
    "T10370": (1824, "Trafik ve yol güvenliği ulaşım ve trafik"),
    "T14392": (1897, "Jeobilim ve madencilik teknolojisi"),
    "T13295": (1888, "Otonomide güvenlik sistemleri mühendisliği"),
    "T14091": (1897, "Endüstriyel ve madencilik güvenliği"),
    "T10780": (1917, "Güvenilirlik ve bakım optimizasyonu varlık yönetimi"),
    "T12597": (1826, "Yangın algılama ve güvenlik sistemleri"),
    "T11941": (1750, "Güç sistemi güvenilirliği ve bakımı"),
    "T13923": (1979, "Nükleer ve radyoaktivite çalışmaları"),
    "T11317": (1826, "Yangın dinamiği ve güvenlik araştırması"),
    "T11046": (1811, "Geoteknik mühendislik ve analiz"),
    # Media Technology
    "T11499": (1267, "BİT etkisi ve politikaları iletişim ve medya politikası"),
    "T11283": (792, "Mühendislikte deneyimsel öğrenme"),
    "T11479": (39, "Akıllı şehirler ve teknolojiler siberfizik sistemler"),
    "T11659": (20, "İleri görüntü füzyonu teknikleri görüntü işleme"),
    "T12707": (23, "Araç plaka tanıma örüntü tanıma"),
    "T14145": (674, "Kültürel medya analizi kültürel çalışmalar"),
    "T11408": (1686, "İleri optik görüntüleme biyomedikal görüntüleme"),
    "T13114": (20, "Görüntü işleme teknikleri"),
    "T12124": (792, "Mühendislik eğitimi ve program geliştirme"),
    "T10689": (1837, "Uzaktan algılama görüntü sınıflandırma fotogrametri"),
    "T10986": (1763, "RFID teknolojisi elektronik algılayıcılar"),
    "T13905": (661, "Telekomünikasyon ve yayıncılık radyo-televizyon"),
    # Ophthalmology
    "T11194": (395, "Göz hastalıkları ve Behçet sendromu"),
    "T11867": (395, "Travmatik göz yaralanmaları"),
    "T11328": (395, "Oküler onkoloji ve tedavileri"),
    "T13467": (395, "İlaca bağlı oküler toksisite"),
    "T12523": (395, "Nazolakrimal kanal tıkanıklığı"),
    "T10170": (395, "Retina hastalıkları ve tedavileri"),
    "T11291": (395, "İntraoküler cerrahi ve lensler"),
    "T13869": (394, "Oküler ve lazer bilimi görme bilimi"),
    # Inorganic Chemistry
    "T10353": (1862, "Zeolit katalizi katalitik aktivite"),
    "T12557": (1467, "İnorganik kimya ve malzemeler inorganik malzemeler"),
    "T13217": (1467, "Pigment sentezi ve özellikleri"),
    "T11747": (1862, "Metal katalizli oksijenasyon mekanizmaları"),
    "T10973": (1474, "Radyoaktif element kimyası nükleer kimya"),
    "T13361": (2911, "Hindistan cevizi araştırmaları meyve yetiştirme"),
    "T11281": (1862, "Asimetrik hidrojenasyon ve kataliz"),
    "T12646": (1454, "İnorganik florürler ametal kimyası"),
    "T10464": (1472, "Kimyasal bileşiklerin kristal yapıları malzemelerin yapısı"),
    # Soil Science
    "T10004": (3057, "Toprak karbon ve azot dinamiği toprak kimyası"),
    "T10889": (3060, "Toprak erozyonu ve sediment taşınımı"),
    "T12792": (3051, "Toprak yönetimi ve ürün verimi"),
    "T11789": (3003, "Arazi hakları ve reformları arazi toplulaştırma"),
    "T11886": (3006, "Tarımsal risk ve dayanıklılık çiftlik yönetimi"),
    "T11275": (3040, "Kompost ve vermikompost organik tarım"),
    "T13740": (3052, "Toprak bilimi ve çevre yönetimi"),
    "T12754": (3043, "Bitki büyümesi ve tarım teknikleri"),
    "T12294": (3038, "Tarım bilimi ve gübreleme"),
    "T11404": (3012, "Sulama uygulamaları ve su yönetimi"),
    "T13102": (3054, "Toprak ve çevre çalışmaları toprak ekolojisi"),
    "T14054": (3057, "Hümik maddeler toprak kimyası"),
    # Automotive Engineering
    "T10663": (1857, "İleri batarya teknolojileri elektrokimyasal enerji depolama"),
    "T11942": (2770, "Ulaştırma ve hareketlilik yenilikleri"),
    "T11904": (2087, "Mekansal biliş ve navigasyon biliş"),
    "T10783": (2035, "Eklemeli imalat ve 3B baskı katmanlı üretim"),
    # Mathematical Physics
    "T10588": (1558, "Matematiksel dinamik ve fraktallar kompleks sistemler"),
    "T11152": (1515, "Stokastik süreçler ve istatistiksel mekanik olasılık teorisi"),
    "T11205": (1536, "Ters problemlerde sayısal yöntemler sayısal analiz"),
    "T14500": (1557, "İleri matematiksel teoriler özel fonksiyonlar"),
    "T10896": (1545, "Homotopi ve kohomoloji kategori teorisi"),
    "T13234": (1557, "İleri matematiksel teoriler"),
    "T10899": (1550, "İleri operatör cebiri operatör cebirleri"),
    "T11545": (1550, "İleri Banach uzayı teorisi"),
    "T13400": (1551, "Matematiksel ve teorik analiz reel ve kompleks fonksiyonlar"),
    "T11022": (1550, "Matematiksel fizikte spektral teori"),
    "T11680": (1543, "İleri cebir ve geometri cebirsel ve diferansiyel geometri"),
    "T11654": (1524 + 4, "İleri matematiksel fizik problemleri"),
    # Health Information Management
    "T11396": (126, "Sağlıkta yapay zeka sağlıkta bilgi işleme"),
    "T13243": (2262, "Dijital sağlık sistemlerinde yenilik"),
    "T14416": (2262, "Sağlık, teknoloji ve tüketici davranışı"),
    "T14396": (1102, "Sağlık düzenlemesi tıbbi ve sağlık hukuku"),
    "T14447": (1119, "Ticari sır koruma yöntemleri fikri mülkiyet"),
    "T11555": (2200, "Sağlık araştırmalarında metodoloji epidemiyolojik yöntemler"),
    "T13960": (312, "Diyetetik, beslenme ve eğitim klinik beslenme"),
    "T14400": (2272, "Tıbbi kodlama ve sağlık bilgisi sağlık bilişimi"),
    "T12871": (2279, "Sağlık kalitesi ve yönetimi sağlık yönetimi"),
    "T13319": (2373 + 5, "Eğitimde ve terapide film sinema kuramları"),
    "T14093": (2195, "Küresel sağlık ve epidemiyoloji"),
    # Environmental Chemistry
    "T13180": (1863, "Kimya ve kimya mühendisliği tasarımı"),
    "T11311": (3057, "Toprak ve su besin dinamiği toprak kimyası"),
    "T10710": (1723, "Arsenik kirliliği toprak kirliliği ve kontrolü"),
    "T11923": (1899, "Maden drenajı ve arıtımı cevher hazırlama"),
    "T13092": (1436, "Çevre kimyası ve analizi enstrümantal yöntemler"),
    "T11985": (391, "Deniz toksinleri ve tespiti toksikoloji"),
    "T12822": (3036, "Çim adaptasyonu ve yönetimi çayır-mera"),
    "T11869": (1715, "PFAS araştırması çevre kirliliği ve önlenmesi"),
    "T12896": (3040, "Sürdürülebilir tarım sistemleri organik tarım"),
    "T10995": (2892 - 7, "Metan hidratları organik jeokimya"),
    "T10236": (229, "Sucul ekosistemler ve fitoplankton tatlı su ekolojisi"),
    # Geometry and Topology
    "T12417": (1207, "Morfolojik varyasyon ve asimetri fiziki antropoloji"),
    "T10304": (1552, "Geometrik ve cebirsel topoloji"),
    "T11151": (1552, "İleri topoloji ve küme teorisi"),
    "T11476": (1547, "Graf teorisi ve uygulamaları kombinatorik"),
    "T12504": (1557, "Matematik ve uygulamaları özel fonksiyonlar"),
    "T12351": (1543, "Geometri ve kompleks manifoldlar"),
    "T10061": (1542, "Cebirsel geometri ve sayı teorisi"),
    "T10287": (1542, "Cebirsel yapılar ve kombinatorik modeller"),
    "T12396": (1541, "İleri diferansiyel denklemler ve dinamik sistemler"),
    "T11822": (1551, "Analitik ve geometrik fonksiyon teorisi"),
    "T11777": (1550, "Sabit nokta teoremleri operatör cebirleri"),
    # Agronomy and Crop Science
    "T12310": (3051, "Ürün verimi ve toprak verimliliği"),
    "T12003": (3044, "Biyoenerji bitkileri üretimi tarımda biyokütle"),
    "T13628": (3045, "Tarımsal verimlilik ve bitki ıslahı"),
    "T13378": (2996, "Tarımsal kalkınma ve politikaları tarım politikaları"),
    "T10584": (2948, "Çiftlik hayvanlarında üreme fizyolojisi hayvansal üretim"),
    "T11226": (2938, "Süt kalitesi ve mastitis süt teknolojisi"),
    "T13358": (2948, "Hayvan yönetimi ve performans iyileştirme"),
    "T10098": (2947, "Ruminant beslenmesi hayvansal üretim"),
    "T11560": (3071, "Hayvan hastalık yönetimi veteriner epidemiyoloji"),
    "T12436": (3034, "Agronomik uygulamalar ve ara ekim agronomi"),
    "T14499": (2948, "Hayvancılık işletmeciliği ve yönetimi"),
    # Pollution
    "T10139": (1715, "Çevrede ağır metaller çevre kirliliği ve önlenmesi"),
    "T10753": (1715, "Mikroplastikler ve plastik kirliliği"),
    "T10419": (1715, "İlaç ve antibiyotik çevresel etkisi"),
    "T11180": (2920, "Pestisit ve herbisit çevresel çalışmaları"),
    "T10324": (521 + 2, "Mikrobiyal biyoremediasyon çevresel biyoteknoloji"),
    "T14120": (2883, "Talyum ve germanyum çalışmaları inorganik jeokimya"),
    "T10564": (1853, "Atıksu arıtma ve azot giderimi"),
    "T12682": (1868, "İnşaat için akıllı malzemeler malzeme bilimi"),
    "T12316": (1715, "Petrol sızıntısı tespiti ve azaltımı"),
    "T13916": (1263, "Çevre politikaları ve emisyonlar çevre politikası"),
    "T11336": (1783, "Enerji ve çevre etkileri enerji"),
    # Emergency Medicine
    "T10645": (416, "Kardiyak arrest ve resüsitasyon acil tıp"),
    "T11467": (416, "Travma ve acil bakım çalışmaları"),
    "T11095": (416, "Acil ve akut bakım çalışmaları"),
    "T13001": (448, "Kısıtlamaya bağlı ölümler adli tıp"),
    "T12174": (2279, "Hastane yatışları ve sonuçları sağlık yönetimi"),
    "T14126": (2233 if False else 386, "Kas içi enjeksiyon klinik eczacılık"),
    "T13374": (411, "Hematolojik bozukluklar ve tanı hematoloji"),
    "T11655": (446, "HIV ilişkili sağlık komplikasyonları venereoloji"),
    "T11635": (391, "Zehirlenme ve doz aşımı tedavisi toksikoloji"),
    "T11473": (322, "Apandisit tanı ve yönetimi gastroenteroloji cerrahisi"),
    "T14354": (2282, "Acil tıp eğitimi ve araştırması tıp eğitimi"),
}

ONAYLAR: list[str] = [
    "T10250", "T12599", "T11826", "T14384", "T10096", "T10807", "T12136",
    "T11104" if False else "T10805", "T11099", "T13990", "T13858", "T12759",
    "T12197", "T10808", "T12095", "T10350", "T11019", "T11105", "T12549",
    "T12923", "T10331", "T13579", "T10444", "T11605", "T10901", "T11165",
    "T10888", "T11714", "T14423", "T12449", "T11701", "T14214", "T13200",
    "T12513", "T12719", "T12696", "T12125", "T11082", "T11050", "T10988",
    "T10666", "T10490", "T13493", "T10002", "T10523", "T11175", "T11484",
    "T10566", "T14306", "T14368",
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

    mevcut["_aciklama"] = mevcut["_aciklama"].rstrip(".") + ", (27) doğrulama turu 20: 20 orta boy subfield."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    mevcut["onaylananlar"] = sorted(onaylar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} düzeltme ({bos} zaten doğru, {atlanan} atlandı) | {onay_yeni} onay | toplam {len(kayitlar)+len(onaylar)}")


if __name__ == "__main__":
    main()
