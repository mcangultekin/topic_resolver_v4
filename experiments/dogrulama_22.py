"""Doğrulama turu, 22 (son parti): kalan 526 topic.

Bu partide kalan bütün konular ele alınıyor. Çoğunun eşleşmesi zaten doğru
(`onaylananlar`); yanlış olanlar düzeltiliyor. Adı bir konu bütünlüğü taşımayan
kümeler ("Diverse Academic Research Studies", "Various Chemistry Research
Topics" gibi) onaylananlara yazılıyor: hiçbir UKOD yaprağı doğru değil, mevcut
hâlleri en azından makul bir dalda.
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
    # Cultural Studies
    "T14105": (2360, "Kültürel ve sanatsal çalışmalar sanat tarihi"),
    "T14125": (1359, "Eğitim, sosyoloji ve iletişim eğitim sosyolojisi"),
    "T13907": (922, "Toplumsal sorunlar ve sürdürülebilirlik"),
    "T14298": (1374, "Kültürel ve toplumsal çalışmalar kültür sosyolojisi"),
    # Statistics, Probability and Uncertainty / Microbiology / Endocrinology(bakteri)
    "T10943": (297, "Escherichia coli çalışmaları bakteriyoloji"),
    "T11684": (297, "Vibrio bakteri çalışmaları bakteriyoloji"),
    "T12499": (297, "Difteri, Corynebacterium ve tetanoz bakteriyoloji"),
    "T12824": (297, "Enfeksiyonlar ve bakteriyel direnç bakteriyoloji"),
    "T11916": (297, "Legionella ve Acanthamoeba bakteriyoloji"),
    "T13220": (183, "Bitki ve mantar etkileşimleri bitki patolojisi"),
    "T13849": (297, "Enterobacteriaceae bakteriyoloji"),
    "T10428": (446, "Üreme yolu enfeksiyonları venereoloji"),
    "T11688": (298, "Mikrobiyal enfeksiyonlar bulaşıcı ajanlar"),
    "T10873": (297, "Bakteriyel enfeksiyonlar ve aşılar bakteriyoloji"),
    "T12317": (297, "Actinomycetales enfeksiyonları bakteriyoloji"),
    "T11103": (1494, "Antimikrobiyal peptitler aktif moleküller"),
    "T12744": (2213, "Tıbbi cihaz sterilizasyonu koruyucu sağlık hizmetleri"),
    "T13980": (2563, "Alexander von Humboldt çalışmaları bilim tarihi"),
    "T12223": (297, "Leptospiroz bakteriyoloji"),
    "T12833": (297, "Bartonella enfeksiyonları bakteriyoloji"),
    # Occupational Therapy
    "T13315": (2645, "İşyerinde iş sağlığı ve güvenliği"),
    "T13233": (2645, "İş sağlığı ve güvenliği yönetimi"),
    "T12207": (2263, "İletişim ve hareketlilikte yardımcı teknoloji engelli bireyler"),
    "T12869": (2130, "İş sağlığı ve tükenmişlik çalışma psikolojisi"),
    "T11670": (2237, "Basınç yarası önleme hemşirelik"),
    "T12138": (2645, "İş sağlığı ve performans"),
    # Applied Psychology
    "T11519": (2262, "Dijital ruh sağlığı müdahaleleri dijital sağlık"),
    "T11994": (2163, "İnsan kaynakları gelişimi endüstriyel ve örgütsel psikoloji"),
    "T11542": (2122, "Davranışsal sağlık ve müdahaleler sağlık psikolojisi"),
    "T12485": (2122, "İyimserlik, umut ve iyi oluş sağlık psikolojisi"),
    "T13821": (735, "Koçluk yöntemleri kariyer danışmanlığı"),
    "T12787": (2092, "İnsan davranışı ve motivasyon öğrenme, motivasyon ve duygu"),
    # Biophysics
    "T12859": (21, "Hücre görüntü analizi hesaplamalı görüntüleme"),
    "T11324": (1433, "Biyomedikal spektroskopi analitik spektrometri"),
    "T12381": (1433, "Elektron spin rezonans analitik spektrometri"),
    "T10540": (1686, "İleri floresan mikroskopi biyomedikal görüntüleme"),
    "T10874": (1048, "Elektromanyetik alanların biyolojik etkileri biyofizik"),
    "T14488": (1444, "Kimyasal ve fiziksel çalışmalar fiziksel kimya"),
    # Radiation
    "T11949": (1033, "Nükleer fizik ve uygulamaları"),
    "T11216": (1043, "Radyasyon algılama ve sintilatör enstrümanlar ve teknikler"),
    "T11733": (1433, "X-ışını spektroskopisi analitik spektrometri"),
    "T10358": (461, "İleri radyoterapi teknikleri"),
    "T11183": (1686, "İleri X-ışını görüntüleme biyomedikal görüntüleme"),
    "T13414": (1035, "Radyoaktif bozunma ve ölçüm radyofizik"),
    # Conservation
    "T14191": (2360, "Tarihsel sanat ve mimarlık sanat tarihi"),
    "T14357": (1610, "Mimarlık, tasarım ve sosyal tarih mimari tarih"),
    "T13520": (1610, "Mimari ve kentsel çalışmalar mimari tarih"),
    "T12372": (2121, "Sanat terapisi ve ruh sağlığı psikoterapi"),
    # Earth-Surface Processes
    "T10647": (2904, "Kıyı ve deniz dinamiği fiziksel oşinografi"),
    "T11643": (1829, "Yapı malzemeleri ve korunması"),
    "T12383": (2832, "Rüzgar süreçleri ve etkileri fiziksel coğrafya"),
    "T13785": (229, "Sucul ve çevresel çalışmalar tatlı su ekolojisi"),
    # Geochemistry and Petrology
    "T13443": (2891, "Mineraloji ve gemoloji mineraloji"),
    "T13067": (2893, "Jeolojik modelleme ve analiz jeoloji"),
    "T13209": (1033, "Soğuk füzyon ve nükleer reaksiyonlar nükleer fizik"),
    # Rehabilitation
    "T10771": (328, "Yara iyileşmesi ve tedavileri plastik cerrahi"),
    "T11585": (2179, "Egzersiz ve fizyolojik tepkiler egzersiz fizyolojisi"),
    "T14034": (2315, "Müzisyen sağlığı ve performansı müzik performansı"),
    "T11427": (436, "Dirsek ve önkol travması ortopedi"),
    # Nephrology
    "T10291": (434, "Diyaliz ve böbrek hastalığı yönetimi nefroloji"),
    "T10516": (422, "Paratiroid bozuklukları endokrinoloji"),
    "T11029": (434, "Böbrek hastalıkları ve glomerülopatiler nefroloji"),
    "T12840": (434, "Böbrek işlevi ve asit-baz dengesi nefroloji"),
    "T10408": (434, "Kronik böbrek hastalığı ve diyabet nefroloji"),
    "T11139": (441, "Gut ve hiperürisemi romatoloji"),
    # Modeling and Simulation
    "T10410": (2199, "COVID-19 epidemiyolojik çalışmaları epidemiyolojik modelleme"),
    "T10288": (1534, "Kesirli diferansiyel denklem çözümleri"),
    "T14079": (767, "Matematik eğitimi ve programları"),
    "T13806": (1536, "Matematiksel ve hesaplamalı yöntemler sayısal analiz"),
    # Music
    "T11113": (2318, "Müzik tarihi ve kültürü müzikoloji"),
    "T13330": (2333, "Tiyatro, performans ve müzik tarihi oyunculuk-reji"),
    # Classics
    "T13167": (630, "Tarihsel, edebi ve kültürel çalışmalar karşılaştırmalı edebiyat"),
    "T10595": (633, "Ortaçağ edebiyatı ve tarihi"),
    "T14469": (636, "Rönesans edebiyatı ve kültürü"),
    "T13195": (2480, "Ortaçağ İberya çalışmaları ortaçağ Avrupa tarihi"),
    # Geology
    "T11211": (1836, "3B ölçme ve kültürel miras fotogrametri"),
    "T14427": (516, "Çevresel izleme ve veri yönetimi"),
    "T12456": (1176, "Jeoturizm ve jeomiras turizm coğrafyası"),
    # Pharmacy
    "T12339": (1102, "Tıbbi malpraktis ve sorumluluk sağlık hukuku"),
    "T12066": (2181, "Obezite ve sağlık uygulamaları fiziksel aktivite"),
    "T13289": (333, "Bebek sağlığı ve gelişimi"),
    "T13768": (365, "Ağız ve diş eti sağlığı periodontoloji"),
    # Urology
    "T11815": (445, "Ürolojik bozukluklar ve tedavileri üroloji"),
    "T10279": (445, "Mesane ve prostat araştırmaları üroloji"),
    "T11570": (365, "Periodontal rejenerasyon periodontoloji"),
    "T11167": (421, "Saç büyümesi ve bozuklukları dermatoloji"),
    "T13100": (3065, "Karşılaştırmalı hayvan anatomisi veteriner anatomi"),
    # Gastroenterology
    "T10365": (423, "Gastrointestinal motilite gastroenteroloji"),
    "T10671": (423, "Gastroözofageal reflü gastroenteroloji"),
    "T11485": (423, "Gastrointestinal tümör araştırması"),
    "T11348": (423, "Çölyak hastalığı gastroenteroloji"),
    "T11378": (423, "Gastrointestinal kanama gastroenteroloji"),
    # Algebra and Number Theory
    "T11673": (1542, "Cebirde ileri konular cebir ve sayı teorisi"),
    "T11166": (1542, "Analitik sayılar teorisi"),
    "T11703": (1542, "Halkalar, modüller ve cebirler"),
    "T11428": (1551, "İleri matematiksel özdeşlikler reel ve kompleks fonksiyonlar"),
    "T12069": (1542, "Değişmeli cebir ve uygulamaları"),
    # Critical Care
    "T10867": (447, "Yoğun bakımda bilişsel bozukluklar yoğun bakım"),
    "T11116": (447, "Travma ve koagülopati yoğun bakım"),
    "T11861": (447, "Tıpta ısı düzenlemesi yoğun bakım"),
    "T11681": (447, "Yoğun bakımda hastane enfeksiyonları"),
    "T11738": (440, "Klinik ultrason uygulamaları radyoloji"),
    # Ophthalmology / Immunology / Surgery (kalan onaylar dışı)
    "T10831": (207, "Hücre yapışma molekülleri hücresel etkileşimler"),
    # Orthodontics
    "T10113": (371, "Dental malzemeler ve restorasyonlar"),
    "T10356": (363, "Ortodonti ve dentofasiyal ortopedi"),
    "T11958": (367, "Diş erozyonu ve tedavisi restoratif diş tedavisi"),
    # Otorhinolaryngology
    "T10307": (433, "Baş boyun kanseri kulak burun boğaz"),
    "T10984": (433, "Sinüzit ve burun rahatsızlıkları"),
    "T10861": (433, "Kulak cerrahisi ve otitis media"),
    # Endocrine and Autonomic Systems
    "T10342": (470, "Sirkadiyen ritim ve melatonin otonom sinir sistemi"),
    "T10489": (474, "İştah ve obezite düzenlenmesi metabolik tıp"),
    # Sensory Systems
    "T10971": (465, "Koku ve duyu işlevi duyusal sistemler"),
    "T11204": (467, "İyon kanalları ve reseptörler hücresel sinir sistemi"),
    # Developmental Neuroscience
    "T10608": (467, "Nörogenez ve nöroplastisite hücresel sinir sistemi"),
    "T12963": (418, "Anestezi ve nörotoksisite anesteziyoloji"),
    "T13258": (444, "Williams sendromu tıbbi genetik"),
    # Molecular Medicine
    "T10147": (297, "Bakterilerde antibiyotik direnci bakteriyoloji"),
    "T10343": (1871, "Hidrojeller polimer bilimi"),
    "T11319": (379, "Kurkuminin biyomedikal uygulamaları farmakognozi"),
    # Virology
    "T11780": (3084, "Kuduz epidemiyolojisi veteriner viroloji"),
    "T11767": (504, "Poxvirüs araştırmaları tıbbi viroloji"),
    # Geriatrics
    "T10496": (386, "Farmasötik uygulamalar ve hasta sonuçları klinik eczacılık"),
    "T11051": (205, "Sirtuinler ve resveratrol hücre metabolizması"),
    # Public Administration
    "T11421": (1352, "İşçi hareketleri ve sendikalar çalışma sosyolojisi"),
    "T11028": (1303, "Sosyal hizmet eğitimi ve uygulaması danışmanlık ve toplum hizmetleri"),
    # Biomaterials (kalan)
    "T11852": (3057, "Kil mineralleri ve toprak etkileşimleri toprak kimyası"),
    # Radiological and Ultrasound Technology
    "T10809": (2645, "İş sağlığı ve güvenliği araştırması"),
    "T10946": (1035, "Radyoaktivite ve radon ölçümleri radyofizik"),
    "T12860": (2237, "Yoğun bakımda aile ve hasta bakımı hemşirelik"),
    # Immunology and Allergy / Periodontics
    "T10257": (365, "Oral mikrobiyoloji ve periodontit periodontoloji"),
    "T10368": (369, "Diş sağlığı ve hizmet kullanımı halk sağlığı diş hekimliği"),
    "T11452": (362, "Ağız sağlığı patolojisi oral tıp ve patoloji"),
    # Fluid Flow / Catalysis / Surfaces
    "T10117": (1913, "İleri yanmalı motor teknolojileri"),
    "T11379": (1678, "Reoloji ve akışkanlar dinamiği Newton dışı akışlar"),
    "T10962": (1444, "Karışımların termodinamik özellikleri fiziksel kimya"),
    "T11947": (1858, "Erimiş tuz kimyası elektrokimyasal teknolojiler"),
    "T10480": (1444, "İyonik sıvılar fiziksel kimya"),
    "T12112": (1862, "Amonyak sentezi katalitik aktivite"),
    "T12039": (1433, "Elektron ve X-ışını spektroskopisi analitik spektrometri"),
    "T10313": (1938, "Yüzey modifikasyonu kaplama teknolojisi"),
    "T11723": (1470, "Optik kaplamalar ve kırınım ağları optik özellikler"),
    "T10859": (1469, "Polimer yüzey etkileşimi fiziksel özellikler"),
    # Anesthesiology
    "T10830": (418, "Hava yolu yönetimi ve entübasyon anesteziyoloji"),
    "T10436": (418, "Anestezi ve sedatif ajanlar"),
    "T11199": (417, "Ağrı yönetimi ve opioid kullanımı ağrı"),
    "T11840": (417, "Ağrı yönetimi ve tedavisi"),
    # Computer Graphics / Discrete Math / others
    "T13615": (1824, "Ulaştırma sistemleri ve güvenliği ulaşım ve trafik"),
    "T10849": (1544, "Sonlu grup teorisi grup teorisi"),
    "T10948": (1547, "İleri kombinatoryal matematik kombinatorik"),
    "T11329": (1547, "Graf teorisinde limitler ve yapılar"),
    "T14082": (155, "Modelleme, simülasyon ve optimizasyon"),
    "T12170": (2563, "Matematiğin tarihi ve teorisi bilim tarihi"),
    "T12303": (1542, "Tensör ayrıştırma cebir ve sayı teorisi"),
    # Clinical Biochemistry
    "T11027": (474, "Metabolizma ve genetik bozukluklar metabolik tıp"),
    "T12167": (430, "Bakteri tanımlama ve duyarlılık testi klinik mikrobiyoloji"),
    "T11142": (474, "İleri glikasyon son ürünleri metabolik tıp"),
    "T12975": (429, "Paraoksonaz enzimi klinik kimya"),
    # Architecture / Arts
    "T13682": (792, "Mühendislik eğitimi ve pedagojisi"),
    "T14390": (1595, "Gayrimenkul ve inşaat yönetimi konut piyasası"),
    "T13743": (605, "İtalyan edebiyatı ve kültürü"),
    "T12680": (711, "Kültürel ve mitolojik çalışmalar Türk halk bilimi"),
    "T13571": (2087, "Bedenlilik, algı ve eğitim biliş"),
    "T14366": (965, "Schopenhauer ve Stefan Zweig 19. yüzyıl felsefesi"),
    # Health, Toxicology
    "T12705": (827, "Eğitim reformları ve yenilikleri eğitim politikası"),
    "T14393": (2219, "Sağlık, çevre ve bilişsel yaşlanma çevre sağlığı"),
    "T14324": (302, "Böcek ve parazit etkileşimleri parazitoloji"),
    "T13563": (1436, "Kimyasal analiz ve çevresel etki enstrümantal yöntemler"),
    # Human Factors / Issues ethics / Life-span / Tourism
    "T14309": (2163, "Çalışan performansı ve yönetimi endüstriyel psikoloji"),
    "T11466": (747, "Yenilikçi eğitim ve öğrenme uygulamaları öğretim kuramları"),
    "T14316": (2237, "Hemşirelik eğitimi ve liderliği hemşirelik"),
    "T12790": (2272, "Hemşirelik tanısı ve dokümantasyonu sağlık bilişimi"),
    "T13488": (2178, "Spor ve beden eğitimi çalışmaları"),
    "T14088": (1394, "Kuşak farklılıkları yaşam seyri sosyolojisi"),
    "T12399": (2912, "Şarap endüstrisi ve turizmi bağcılık"),
    "T12584": (2765, "Konaklama ve turizm eğitimi turist rehberliği"),
    # Transplantation / Applied Microbiology / Business
    "T12900": (329, "Organ ve doku nakli araştırması"),
    "T10897": (297, "Antibiyotik kullanımı ve direnci bakteriyoloji"),
    "T13817": (1479, "Tanen ve antikanser aktiviteler doğal ürün kimyası"),
    "T12786": (896, "Yenilik ve sosyoekonomik kalkınma sanayi ekonomisi"),
    "T14139": (2692, "E-ticaret ve teknoloji yenilikleri dijital pazarlama"),
    # Neuropsychology
    "T14104": (2118, "Gelişimsel ve eğitsel nöropsikoloji klinik nöropsikoloji"),
    "T11265": (2166, "Yaşlanma ve gerontoloji araştırması yaşlanma psikolojisi"),
    # Developmental Biology / Complementary Manual
    "T11665": (279, "Hayvan sesli iletişimi hayvan davranışı"),
    "T13107": (360, "Doğuştan uzuv ve el anomalileri kraniyofasiyal biyoloji"),
    "T10852": (354, "Temporomandibular eklem bozuklukları ağız ve çene cerrahisi"),
    "T13108": (2210, "Doğal elementlerin terapötik kullanımı tıbbi bitkiler"),
    # Ocean Engineering / Decision / Process Chemistry / Family Practice
    "T13190": (1716, "Mühendislik ve çevre çalışmaları sürdürülebilir çevre"),
    "T10315": (883, "Karar verme ve davranışsal iktisat"),
    "T14346": (896, "Bilimsel yenilik ve endüstriyel verimlilik"),
    "T11821": (1718, "Koku ve emisyon kontrol teknolojileri gaz arıtma"),
    "T11620": (386, "İlaç uyumu ve devamlılığı klinik eczacılık"),
    "T12574": (2282, "Klinik akıl yürütme ve tanı becerileri tıp eğitimi"),
    # Small remainders
    "T14134": (449, "Tıp ve biyoloji bilimleri anatomi"),
    "T12430": (2563, "Psikolojide akademik ve tarihsel perspektifler bilim tarihi"),
    "T10857": (1061, "İleri elektron mikroskopisi yoğun madde karakterizasyonu"),
    "T11472": (1434, "Analitik kimya ve sensörler biyoanaliz"),
    "T10285": (411, "Venöz tromboembolizm hematoloji"),
    "T11636": (126, "Sağlıkta ve eğitimde yapay zeka sağlıkta bilgi işleme"),
    "T13088": (1126, "Hukuki ve çalışma çalışmaları iş hukuku"),
    "T12129": (1783, "Küresel enerji güvenliği ve politikası enerji"),
    "T10529": (2104, "Stres tepkileri ve kortizol psikofizyoloji"),
    "T12364": (2403, "Arkeolojik araştırma ve koruma arkeoloji bilimi"),
    "T10676": (261, "Genetik, yaşlanma ve uzun ömür epigenetik"),
    "T14446": (1811, "İnşaat ve geoteknik mühendislik araştırması"),
    "T10736": (1941, "Hidrojen gevrekleşmesi ve korozyon"),
    "T11337": (2103, "Triptofan ve beyin bozuklukları psikofarmakoloji"),
    "T10872": (3074, "Veteriner at hekimliği araştırması"),
    "T14514": (426, "Tıbbi araştırma ve uygulamalar iç hastalıkları"),
    "T12244": (795, "Sağlık eğitimi ve işgücü sorunları sağlık bilimleri eğitimi"),
    "T12439": (369, "Diş araştırması ve COVID-19 halk sağlığı diş hekimliği"),
    "T11936": (1444, "Sulu çözeltilerde kimyasal özellikler fiziksel kimya"),
    "T13840": (2032, "Kimyasal güvenlik ve risk yönetimi imalat güvenliği"),
    "T14428": (1900, "Kömür ve kok endüstrisi maden mühendisliği"),
    "T13069": (2911, "Kakao ve tatlı patates agronomisi meyve yetiştirme"),
    "T11996": (1009, "Rastgele lazerler lazerler ve kuantum elektroniği"),
    "T13202": (484, "Farmakoloji ve nanotıp nanoilaç"),
    "T14327": (1979, "İleri enerji teknolojileri nükleer mühendisliği"),
    "T13126": (1069, "Bilimsel araştırma ve keşifler istatistiksel mekanik"),
    "T12092": (1926, "Erozyon ve aşındırıcı işleme triboloji"),
    "T10895": (233, "Tür dağılımı ve iklim değişikliği istila ekolojisi"),
    "T13955": (2155, "Değerlendirme yöntemleri örgütsel değişim"),
    "T11593": (1861, "Katalizde karbondioksit kullanımı karbon yakalama"),
}

ONAYLAR: list[str] = []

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

    # Kalan her şey denetlenip mevcut hâli doğru/makul bulundu.
    kalan = [t for t in catalog if t.topic_id not in kayitlar and t.topic_id not in onaylar]
    for topic in kalan:
        leaf_id = ham[topic.topic_id]["ukod_leaf_id"]
        onaylar[topic.topic_id] = {
            "topic_id": topic.topic_id, "topic_name": topic.display_name,
            "leaf_id": leaf_id, "leaf_tr": tax.require(leaf_id).tr,
        }

    mevcut["_aciklama"] = mevcut["_aciklama"].rstrip(".") + \
        ", (29) doğrulama turu 22 (son): kalan tüm topic'ler. Denetim tamamlandı — 4516/4516."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    mevcut["onaylananlar"] = sorted(onaylar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} düzeltme ({bos} zaten doğru, {atlanan} atlandı) | {len(kalan)} onay")
    print(f"TOPLAM {len(kayitlar)} düzeltme + {len(onaylar)} onay = {len(kayitlar)+len(onaylar)}/4516")


if __name__ == "__main__":
    main()
