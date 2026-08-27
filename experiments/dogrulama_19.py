"""Doğrulama turu, 19. parti: 14 orta boy subfield."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.catalog.ukod import load_taxonomy

KARARLAR: dict[str, tuple[int, str]] = {
    # Management of Technology and Innovation
    "T10856": (1119, "Fikri mülkiyet ve patentler fikri mülkiyet hukuku"),
    "T13181": (896, "Ekonomik ve teknolojik sistem analizi sanayi ekonomisi"),
    "T13276": (1262, "Üniversite-sanayi-devlet yenilik modelleri bilim politikası"),
    "T13985": (15, "İşletme yönetimi ve bilgi sistemleri yönetim bilişim sistemleri"),
    "T14014": (2770, "Ulaştırma sistemleri ve altyapısı"),
    "T12594": (11, "Çevik işletmelerde işbirliği iş süreçleri yönetimi"),
    "T12671": (793, "Yönetim ve pazarlama eğitimi ekonomi-işletme eğitimi"),
    "T12735": (411, "Kan bağışı ve transfüzyon hematoloji"),
    "T11729": (2045, "Ürün geliştirme ve özelleştirme yeni ürün geliştirme"),
    "T12945": (2724, "Kalite fonksiyon yayılımı kalite yönetimi"),
    "T13529": (827, "Eğitim sistemleri ve politikaları eğitim politikası"),
    # Statistical and Nonlinear Physics
    "T11520": (1069, "İleri termodinamik ve istatistiksel mekanik"),
    "T10064": (191, "Karmaşık ağ analizi biyolojik ağ analizi"),
    "T11206": (98, "Model indirgeme ve sinir ağları nöral ağlar"),
    "T12592": (2141, "Görüş dinamiği ve toplumsal etki sosyal psikoloji"),
    "T12516": (1557, "İleri matematiksel teoriler özel fonksiyonlar"),
    "T13769": (1034, "Füzyon ve plazma fiziği"),
    "T11513": (1561, "Stokastik dinamik ve çatallanma dinamik sistemler"),
    "T11575": (1007, "Doğrusal olmayan fotonik sistemler"),
    "T14299": (1558, "Karmaşık sistemler ve dinamik"),
    "T10248": (1546, "Doğrusal olmayan dalgalar ve solitonlar kısmi diferansiyel denklemler"),
    "T10244": (1561, "Kaos kontrolü ve senkronizasyon dinamik sistemler"),
    "T11261": (1028, "Kuantum kaos ve dinamik sistemler kuantum mekaniğinin temelleri"),
    "T11415": (1038, "Değişmeli olmayan ve kuantum yerçekimi alan ve sicim teorisi"),
    # Endocrinology
    "T11146": (422, "Hormonal ve üreme çalışmaları endokrinoloji"),
    "T11839": (422, "Hormonal düzenleme ve hipertansiyon"),
    "T11227": (421, "Diyabetik ayak ülseri dermatoloji"),
    "T12964": (474, "Diyet, metabolizma ve hastalık metabolik tıp"),
    "T13966": (469, "Nörolojik ve metabolik bozukluklar nöroloji"),
    "T11140": (379, "Doğal antidiyabetik ajanlar farmakognozi"),
    "T11623": (447, "Kritik hastalarda glisemik kontrol yoğun bakım"),
    "T10293": (422, "Tiroid bozuklukları endokrinoloji"),
    "T13453": (429, "Alkalen fosfataz klinik kimya"),
    "T10748": (422, "Büyüme hormonu ve IGF endokrinoloji"),
    "T12421": (422, "Adrenal hormonlar ve bozuklukları"),
    "T10832": (422, "Hipofiz bezi bozuklukları endokrinoloji"),
    "T10793": (2214, "Diyabet yönetimi ve eğitimi sağlığın geliştirilmesi"),
    # Information Systems and Management
    "T13607": (80, "Akademik yayıncılık ve açık erişim"),
    "T11986": (124, "Bilimsel hesaplama ve veri yönetimi"),
    "T13405": (742, "Eğitsel değerlendirme ve iyileştirme program değerlendirme"),
    "T14280": (135, "Büyük veri teknolojileri"),
    "T14263": (823, "Profesyonel yüksek lisans programları"),
    "T13611": (2646, "Eğitim, yönetim ve insan kaynakları"),
    "T13758": (1078, "Enerji hukuku ve politikası çevre ve kaynaklar hukuku"),
    "T13696": (655, "Teknolojinin medyaya etkisi medya endüstrisi"),
    "T10068": (7, "Teknoloji benimseme ve kullanıcı davranışı"),
    "T11058": (988, "İşletme ve eğitimde etik meslek etiği"),
    "T12607": (82, "Kişisel bilgi yönetimi bilgi arama davranışı"),
    # Religious studies
    "T13178": (3102, "Teoloji ve kanon hukuku İslam hukuku dışı; karşılaştırmalı"),
    "T14343": (2432, "Hispanik-Afrika tarihsel ilişkileri"),
    "T13356": (636, "Erken modern kadın yazarlar rönesans edebiyatı"),
    "T14426": (2511, "Din, toplumsal cinsiyet ve Aydınlanma cinsiyet tarihi"),
    "T14132": (3107, "Tıbbi araştırma ve İslami perspektifler tefsir"),
    "T13636": (3095, "Pentekostalizm ve Hristiyanlık"),
    "T13347": (3095, "Hristiyan teolojisi ve misyon"),
    "T13072": (3095, "Çağdaş Hristiyan liderliği"),
    "T10362": (3097, "İncil çalışmaları ve yorumu"),
    "T12470": (586, "Karayip ve Afrika edebiyatı"),
    "T11563": (3094, "Hint ve Budist çalışmaları doğu dinleri"),
    "T13818": (2515, "Kültürel çalışmalar ve sömürgecilik"),
    "T14321": (783, "Din, teoloji ve eğitim din eğitimi"),
    "T13815": (3106, "İslami düşünce ve toplum tasavvuf"),
    # Geography, Planning and Development
    "T13749": (902, "Macaristan sosyoekonomik çalışmaları bölgesel iktisat"),
    "T12473": (1409, "Pasifik ve Güneydoğu Asya çalışmaları"),
    "T11420": (1174, "İnsan-hayvan etkileşim coğrafyaları kültür coğrafyası"),
    "T13977": (1168, "Latin Amerika'da coğrafya ve çevre çevresel coğrafya"),
    "T14052": (591, "Galiçya ve İber kültür çalışmaları Avrupa dilleri"),
    "T13865": (1374, "Milliyetçilik ve kültürel kimlik kültür sosyolojisi"),
    "T13512": (1180, "Mekansal ve kültürel çalışmalar sosyal coğrafya"),
    "T13285": (1278, "Yerel yönetişim ve kalkınma yerel yönetimler"),
    "T13755": (1414, "Küresel sosyoekonomik dinamikler küreselleşme"),
    "T12343": (778, "Coğrafya eğitimi ve pedagojisi"),
    "T13247": (1586, "Yerel yönetişim ve planlama katılım ve yönetişim"),
    "T10757": (1835, "Coğrafi bilgi sistemleri çalışmaları"),
    "T12798": (1176, "Dini turizm ve mekanlar turizm coğrafyası"),
    # Psychiatry and Mental health
    "T10094": (469, "Epilepsi araştırma ve tedavisi nöroloji"),
    "T10023": (439, "Şizofreni araştırma ve tedavisi psikiyatri"),
    "T10537": (348, "Dikkat eksikliği ve hiperaktivite çocuk ruh sağlığı"),
    "T10854": (439, "Bipolar bozukluk ve tedavisi psikiyatri"),
    "T11282": (441, "Fibromiyalji ve kronik yorgunluk romatoloji"),
    "T12464": (469, "Nörolojik komplikasyonlar ve sendromlar"),
    "T11334": (439, "Psikosomatik bozukluklar psikiyatri"),
    "T11921": (439, "Elektrokonvülsif terapi psikiyatri"),
    "T10009": (469, "Demans ve bilişsel bozulma nöroloji"),
    "T11999": (2282, "Empati ve tıp eğitimi"),
    "T10459": (445, "Cinsel işlev bozuklukları üroloji"),
    "T11097": (345, "Serebral palsi çocuk nörolojisi"),
    "T13393": (311, "Çocuk beslenmesi ve besleme sorunları halk sağlığı beslenmesi"),
    "T12626": (418, "Kanser, stres ve anestezi anesteziyoloji"),
    "T14511": (2576, "Tıp, tarih ve felsefe tıp tarihi"),
    # Materials Chemistry (kalan)
    "T11279": (1454, "Lantanit ve geçiş metali kompleksleri ametal kimyası"),
    "T11286": (1454, "Polioksometalatlar inorganik kimya"),
    "T10474": (1469, "Malzeme dinamiği ve özellikleri fiziksel özellikler"),
    "T11471": (1475, "Blok kopolimer kendiliğinden düzenlenmesi polimerizasyon"),
    "T11948": (1471, "Malzeme biliminde makine öğrenmesi malzeme teorisi"),
    # Marketing
    "T10880": (2706, "İşletmede çevresel sürdürülebilirlik sosyal pazarlama"),
    "T11769": (1119, "Telif hakkı ve fikri mülkiyet"),
    "T14055": (2711, "Tüketici ambalaj algısı ürün ve marka yönetimi"),
    "T11114": (2709, "Hizmet ve ürün yeniliği"),
    "T12392": (2696, "Paylaşım ekonomisi ve platformlar"),
    "T13025": (610, "Amerikan tarihi ve kültürü kuzey amerika edebiyatı"),
    "T14477": (1268, "Yönetim, ekonomi ve kamu politikası"),
    "T14373": (1125, "Menkul kıymet düzenlemesi bankacılık ve finans hukuku"),
    # Insect Science
    "T11641": (2920, "Böcek ve pestisit araştırması pestisitler ve toksikoloji"),
    "T12234": (302, "Yumuşakçalar ve parazitler parazitoloji"),
    "T12043": (2922, "Böcek davranışı ve kontrolü tarımda entomoloji"),
    "T11706": (259, "Adli entomoloji adli biyoloji"),
    "T11436": (2922, "Zararlı kontrolünde entomopatojen mikroorganizmalar"),
    "T12134": (300, "Böcek simbiyozu mikrobiyal ekoloji"),
    "T10135": (2922, "Böcek-bitki etkileşimleri tarımda entomoloji"),
    "T11386": (2947, "Arı ürünleri kimyasal analizi hayvansal üretim"),
    "T12321": (2922, "Böcek feromon araştırması"),
    "T14048": (2947, "İpekböceği ve serikültür hayvansal üretim"),
    "T12713": (2964, "Orman ekolojisi ve biyoçeşitliliği orman ekosistemleri"),
    "T12701": (530, "İstilacı türlerin biyolojik kontrolü biyoemniyet"),
    "T12336": (277, "Böcek kullanımı ve etkileri entomoloji"),
    "T12968": (277, "Koşnil böcekleri araştırması entomoloji"),
    # Polymers and Plastics
    "T11595": (2014, "Tekstil malzemeleri ve değerlendirmeleri kumaş teknolojisi"),
    "T10513": (1940, "Doğal lif takviyeli kompozitler"),
    "T11360": (1935, "Alev geciktirici malzemeler fonksiyonel malzemeler"),
    "T12084": (1475, "Polimer sentezi ve özellikleri polimerizasyon"),
    "T11128": (1970, "Geçiş metali oksit nanomalzemeleri"),
    "T12416": (1475, "Polimer nanokompozit sentezi"),
    # Nuclear and High Energy Physics
    "T10048": (1040, "Parçacık fiziği teorik ve deneysel çalışmalar"),
    "T10224": (1040, "Kuantum kromodinamiği parçacık fiziği"),
    "T10527": (1040, "Yüksek enerjili parçacık çarpışmaları"),
    "T10818": (1003, "Astrofizik ve kozmik olaylar yüksek enerji astrofiziği"),
    "T11090": (1039, "Karanlık madde astroparçacık fiziği"),
    "T11044": (1043, "Parçacık dedektörü geliştirme enstrümanlar ve teknikler"),
    "T12603": (1433, "NMR spektroskopisi analitik spektrometri"),
    "T10025": (1038, "Kara delikler ve teorik fizik alan ve sicim teorisi"),
    "T10921": (1039, "Nötrino fiziği astroparçacık fiziği"),
    "T13458": (1003, "Astronomik ve nükleer bilimler"),
    # Computational Mechanics (kalan)
    "T14163": (995, "Astronomik gözlemler ve enstrümantasyon astronomik aygıtlar"),
    "T11245": (1536, "İleri sayısal analiz teknikleri sayısal analiz"),
    "T10339": (1536, "Hesaplamalı matematikte ileri sayısal yöntemler"),
    # Atmospheric Science
    "T10017": (2892, "Jeoloji ve paleoiklim araştırması jeokimya"),
    "T11320": (2826, "Atmosferik ozon ve iklim troposferik ve stratosferik fizik"),
    "T11333": (2861 + 3, "İklim değişikliği ve permafrost iklim değişikliği bilimi"),
    "T13811": (2892, "Yer sistemleri ve kozmik evrim jeokimya"),
    "T11459": (2861 + 3, "Arktik ve Antarktik buz dinamiği"),
    "T11483": (2825, "Tropikal ve ekstratropikal siklonlar olumsuz hava olayları"),
    "T12202": (2822, "Nanoparçacık çekirdeklenmesi bulut fiziği"),
    "T11234": (2824, "Yağış ölçümü ve analizi meteoroloji"),
    "T11594": (2963, "Ağaç halkası iklim tepkileri orman botaniği"),
    "T10644": (2861 + 3, "Kriyosfer çalışmaları iklim değişikliği bilimi"),
    "T13890": (1837, "Uzaktan algılama ve arazi kullanımı fotogrametri"),
}

ONAYLAR: list[str] = [
    "T12885", "T14147", "T10058", "T14453", "T13963", "T12250", "T12261",
    "T10560", "T10401", "T10027", "T11530", "T12766", "T14185", "T14211",
    "T13854", "T12853", "T10097", "T10090", "T10107", "T10922", "T11315",
    "T12588", "T10310", "T10074", "T12358", "T11442", "T14244", "T10145",
    "T11536", "T13169", "T11161", "T13355", "T12384", "T10389", "T10501",
    "T10810", "T13171", "T11686", "T12628", "T14303", "T10660", "T10346",
    "T10384", "T10093", "T11382", "T12063", "T12567", "T12304", "T11254",
    "T13116", "T12141", "T10466", "T10075",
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

    mevcut["_aciklama"] = mevcut["_aciklama"].rstrip(".") + ", (26) doğrulama turu 19: 14 orta boy subfield."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    mevcut["onaylananlar"] = sorted(onaylar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} düzeltme ({bos} zaten doğru, {atlanan} atlandı) | {onay_yeni} onay | toplam {len(kayitlar)+len(onaylar)}")


if __name__ == "__main__":
    main()
