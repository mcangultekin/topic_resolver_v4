"""Doğrulama turu, 18. parti: History and Philosophy of Science, Urban Studies,
Political Science (kalan), Artificial Intelligence (kalan), Industrial and
Manufacturing Engineering, Visual and Performing Arts, Applied Mathematics,
General Social Sciences, Cell Biology, Organic Chemistry (kalan),
Management Information Systems, Finance.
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
    # ---------- History and Philosophy of Science
    "T12648": (823, "Akademik yazım ve yayıncılık lisansüstü programlar"),
    "T13516": (80, "Yayıncılık ve bilimsel iletişim açık erişim"),
    "T13359": (2178, "Spor bilimi ve eğitimi beden eğitimi ve spor pedagojisi"),
    "T14442": (2563, "Bilimde tarihsel çalışmalar bilim tarihi"),
    "T14151": (630, "Edebi analiz ve kültürel çalışmalar"),
    "T13757": (1567, "Grafik tasarım ve tipografi görsel iletişim tasarımı"),
    "T14266": (1350, "Teknoloji, toplum ve disiplinlerarası çalışmalar"),
    "T12471": (2563, "Bilim ve doğa tarihi"),
    "T14475": (2563, "Bilim ve tıp tarihi"),
    "T13558": (933, "Felsefe, bilim ve tarih bilim felsefesi"),
    "T14131": (630, "Giambattista Vico ve Joyce karşılaştırmalı edebiyat"),
    "T13308": (1350, "Sibernetik ve toplumda teknoloji"),
    "T14116": (2569, "Havacılık tarihi mühendislik ve teknoloji tarihi"),
    "T11137": (933, "Tarihsel felsefe ve bilim bilim felsefesi"),
    "T10778": (933, "Bilim felsefesi ve tarihi"),
    "T12445": (2563, "Yirminci yüzyıl bilimsel gelişmeleri bilim tarihi"),
    "T12182": (770, "Evrim ve fen eğitimi biyoloji eğitimi"),
    # ---------- Urban Studies
    "T12502": (1596, "Kentleşme ve şehir planlama"),
    "T11858": (1372, "Kentsel gelişim ve toplumsal sorunlar kent sosyolojisi"),
    "T10239": (1586, "Kent planlama ve yönetişim katılım ve yönetişim"),
    "T13343": (1166, "Türkiye'de kent ve toplumsal sorunlar beşeri coğrafyada kent"),
    "T12483": (1597, "Küresel kent ağları stratejik ve bölgesel planlama"),
    "T13731": (61, "İleri hesaplama ve algoritmalar hesaplama teorisi"),
    "T13033": (1269, "Sosyal bilimler ve yönetişim kamu yönetimi"),
    "T14152": (1819, "Sağlık tesisi tasarımı mimari mühendislik"),
    "T14520": (1596, "Sürdürülebilir kentsel ve kırsal kalkınma"),
    "T13819": (1595, "İşbirlikli ve sürdürülebilir konut girişimleri konut piyasası"),
    "T13694": (1109, "Göç hukuku ve insan hakları"),
    "T11410": (1592, "Kültür endüstrileri ve kentsel gelişim kentsel estetik"),
    "T13513": (1372, "Kentsel ve sosyokültürel dinamikler kent sosyolojisi"),
    "T12995": (1588, "Kentsel gelişim ve kültürel miras kent tarihi"),
    "T13699": (1592, "Sanat aracılığıyla kamusal alanlar kentsel estetik"),
    "T13850": (1372, "Gece kent kültürü kent sosyolojisi"),
    "T12273": (1166, "Latin Amerika kent çalışmaları"),
    "T14016": (2161, "Uluslararası ilişkiler ve otizm çocuk ve ergen gelişimi"),
    "T12147": (1173, "Kentsel ve kırsal kalkınma sorunları kırsal coğrafya"),
    # ---------- Political Science (kalan)
    "T13029": (1409, "Güney Asya çalışmaları ve çatışmalar"),
    "T10628": (1426, "Çin'in sosyoekonomik reformları Uzakdoğu çalışmaları"),
    "T13002": (1409, "Güneydoğu Asya sosyopolitik çalışmaları"),
    "T12956": (1409, "Asya jeopolitiği ve etnografyası"),
    "T13057": (1409, "Asya sanayi ve ekonomik kalkınması"),
    "T13186": (902, "Rusya ve Sovyet politik ekonomisi bölgesel iktisat"),
    "T14433": (902, "Komünizm sonrası ekonomik ve siyasi geçiş"),
    "T13000": (1414, "Dünya sistemleri ve küresel dönüşümler küreselleşme"),
    "T12572": (1287, "İstihbarat, güvenlik ve savaş stratejisi savunma çalışmaları"),
    "T14086": (1287, "Askeri ve savunma çalışmaları"),
    # ---------- Artificial Intelligence (kalan)
    "T10181": (150, "Doğal dil işleme teknikleri"),
    "T10028": (150, "Konu modelleme doğal dil işleme"),
    "T13083": (150, "İleri metin analizi teknikleri"),
    "T13734": (61, "İleri hesaplama teknikleri hesaplama teorisi"),
    "T13674": (164, "Bilgisayar bilimi ve mühendisliği bilgisayar yazılımı"),
    "T10462": (100, "Robotikte takviyeli öğrenme"),
    "T11010": (148, "Mantık, akıl yürütme ve bilgi bilgi temsili"),
    "T10456": (156, "Çok ajanlı sistemler ve müzakere otonom ajanlar"),
    "T10201": (152, "Konuşma tanıma ve sentezi"),
    "T12031": (152, "Konuşma ve diyalog sistemleri konuşma tanıma"),
    "T10906": (157, "Yapay zeka temelli problem çözme planlama ve karar verme"),
    # ---------- Industrial and Manufacturing Engineering
    "T11159": (2033, "İmalat süreci ve optimizasyonu imalat süreçleri"),
    "T10551": (1521, "Çizelgeleme ve optimizasyon algoritmaları yöneylem"),
    "T11814": (2770, "İleri imalat ve lojistik optimizasyonu"),
    "T11568": (1806, "Demiryolu sistemleri ve enerji verimliliği inşaat mühendisliği"),
    "T12782": (2044, "Montaj hattı dengeleme üretimde optimizasyon"),
    "T12176": (1521, "Optimizasyon ve paketleme problemleri yöneylem"),
    "T10763": (2042, "Endüstride dijital dönüşüm teknoloji yönetimi"),
    "T12746": (1724, "Sürdürülebilir endüstriyel ekoloji yaşam döngüsü değerlendirmesi"),
    "T13027": (1959, "Uygulamalı ileri teknolojiler mühendislik uygulaması"),
    "T11223": (2770, "Deniz limanları ve lojistik"),
    "T12984": (2770, "Ulaştırma ve lojistik yenilikleri"),
    "T10567": (2770, "Araç rotalama optimizasyonu"),
    "T13113": (1959, "Mühendislik teknolojisi ve metodolojileri"),
    "T13290": (2028, "Çeşitli endüstri mühendisliği teknolojileri"),
    "T12111": (19, "Endüstriyel görü sistemleri ve kusur tespiti bilgisayar görüşü"),
    "T13287": (1887, "Robotik süreç otomasyonu otomasyon mühendisliği"),
    # ---------- Visual Arts and Performing Arts
    "T14002": (2364, "Sanat, teknoloji ve kültür sanat eleştirisi"),
    "T14322": (941, "Sanat, estetik ve algı estetik"),
    "T12283": (2434, "Latin Amerika tarihi ve kültürü"),
    "T13342": (2364, "Sanat tarihi ve piyasa analizi resim tarihi"),
    "T12179": (801, "Sanat eğitimi ve gelişimi güzel sanatlar eğitimi"),
    "T12390": (2306, "Çizgi roman ve grafik anlatı güzel sanatlar"),
    "T12632": (2364, "Görsel kültür ve sanat teorisi"),
    "T13860": (2336, "Sanat ve performans çalışmaları uygulamalı tiyatro"),
    "T12444": (2364, "Sanat, siyaset ve modernizm sanat tarihi"),
    "T13413": (1374, "Kültürel ve tarihsel çalışmalar kültür sosyolojisi"),
    "T13334": (2378, "Güney Asya sineması ve kültürü sinema kuramları"),
    "T12803": (2572, "Sinema tarihi ve eleştirisi"),
    "T13133": (2364, "Mimarlık ve sanat tarihi çalışmaları"),
    "T13683": (801, "Mimarlık, sanat ve eğitim güzel sanatlar eğitimi"),
    "T13216": (2306, "Sanatsal ve yaratıcı araştırma güzel sanatlar"),
    "T14243": (799, "Eğitimde yaratıcı drama"),
    "T11391": (2335, "Tiyatro ve performans çalışmaları tiyatro kuramı"),
    # ---------- Applied Mathematics
    "T10229": (1543, "Geometrik analiz ve eğrilik akışları diferansiyel geometri"),
    "T11012": (1914, "Gaz dinamiği ve kinetik teori"),
    "T10884": (1550, "Holomorf ve operatör teorisi operatör cebirleri"),
    "T10194": (1546, "Doğrusal olmayan kısmi diferansiyel denklemler"),
    "T12589": (1534, "Diferansiyel denklemler ve sınır problemleri"),
    "T11191": (1557, "Matematiksel fonksiyonlar ve polinomlar özel fonksiyonlar"),
    "T10940": (1546, "Navier-Stokes denklemi çözümleri kısmi diferansiyel denklemler"),
    "T11830": (1515, "Nokta süreçleri ve geometrik eşitsizlikler olasılık teorisi"),
    "T11049": (1548, "İleri harmonik analiz Lie grupları ve Fourier analizi"),
    "T11564": (1551, "Matematiksel eşitsizlikler reel ve kompleks fonksiyonlar"),
    "T13487": (1507, "İstatistiksel ve sayısal algoritmalar hesaplamalı istatistik"),
    "T10541": (1541, "Doğrusal olmayan diferansiyel denklem analizi adi diferansiyel denklemler"),
    "T11210": (1548, "Matematiksel analiz ve dönüşüm yöntemleri"),
    "T12812": (1551, "Meromorf ve tam fonksiyonlar"),
    "T12508": (1541, "Fonksiyonel denklemlerin kararlılığı"),
    "T12522": (767, "Matematik eğitimi ve pedagojisi"),
    "T12037": (1543, "Cebirsel ve geometrik analiz"),
    # ---------- Cell Biology
    "T10492": (268, "Mikrotübül ve mitoz dinamiği hücre ve çekirdek bölünmesi"),
    "T10379": (207, "Hücresel mekanik ve etkileşimler hücresel etkileşimler"),
    "T11150": (208, "Endoplazmik retikulum stresi protein trafiği"),
    "T11685": (262, "Zebra balığı biyomedikal araştırma gelişimsel genetik"),
    "T12065": (213, "Hippo yolağı ve YAP/TAZ sinyal iletimi"),
    "T13637": (202, "Kalpain proteaz işlevi enzimler"),
    "T10825": (183, "Bitki patojenleri ve mantar hastalıkları bitki patolojisi"),
    "T11144": (421, "Melanin ve deri pigmentasyonu dermatoloji"),
    "T12533": (202, "Aldoz redüktaz ve taurin enzimler"),
    "T11131": (203, "Proteoglikanlar ve glikozaminoglikanlar glikobiyoloji"),
    "T11650": (421, "Deri ve hücre biyolojisi dermatoloji"),
    "T13127": (205, "Biyotin çalışmaları hücre metabolizması"),
    "T11399": (205, "Kas metabolizması ve beslenme hücre metabolizması"),
    "T12094": (215, "Hemoglobin yapısı ve işlevi yapısal biyoloji"),
    # ---------- Organic Chemistry (kalan)
    "T13568": (2959, "Odun ve öd ağacı araştırmaları ahşap işleme"),
    "T12228": (1454, "Koordinasyon kimyası ve organometalikler inorganik kimya"),
    "T12458": (1454, "Organometalik bileşiklerin sentezi"),
    "T11746": (1454, "İnorganik ve organometalik kimya"),
    # ---------- Management Information Systems
    "T11891": (135, "Büyük veri ve iş zekası"),
    "T10164": (2724, "Kalite ve tedarik yönetimi kalite yönetimi"),
    "T10703": (11, "İş süreci modelleme ve analizi iş süreçleri yönetimi"),
    "T10797": (2688, "Muhasebe ve örgütsel yönetim yönetim muhasebesi"),
    "T11912": (2775, "Dış kaynak ve tedarik zinciri yönetimi"),
    "T10328": (2775, "Tedarik zinciri ve envanter yönetimi"),
    "T10974": (1521, "İleri kuyruk teorisi yöneylem"),
    "T14320": (20, "Optik ve görüntü analizi görüntü işleme"),
    "T11995": (2627, "FinTech ve dijital finans finansal piyasalar"),
    "T11572": (15, "Bilgi teknolojisi yönetişimi yönetim bilişim sistemleri"),
    "T12734": (15, "Bilgi sistemleri ve teknoloji uygulamaları"),
    "T11734": (12, "Karar destek sistemi uygulamaları"),
    "T11938": (15, "ERP sistemleri uygulaması yönetim bilişim sistemleri"),
    "T14121": (2770, "Lojistik ve ulaştırma sistemleri"),
    "T13794": (2677, "Finansal raporlama ve XBRL finansal muhasebe"),
    # ---------- Finance
    "T10503": (2627, "Küresel finansal kriz ve politikalar finansal piyasalar"),
    "T10127": (2602, "Bankacılık istikrarı ve düzenlemesi bankacılık denetleme"),
    "T11817": (1595, "Konut, finans ve neoliberalizm konut piyasası"),
    "T14464": (922, "Toplum kalkınması ve sosyal etki sürdürülebilir kalkınma"),
    "T13074": (2602, "Küresel finansal düzenleme ve krizler"),
    "T11976": (2635, "Sermaye yatırımı ve risk analizi yatırım yönetimi"),
    "T13146": (2622, "Sürdürülebilir finans ve yeşil tahviller çevre finansmanı"),
    "T14317": (2627, "Finans, piyasalar ve düzenleme"),
    "T14154": (2627, "Finans, bankacılık ve piyasa dinamikleri"),
    "T10047": (2635, "Finansal piyasalar ve yatırım stratejileri"),
    "T10067": (1556, "Stokastik süreçler ve finansal uygulamalar finansal matematik"),
    "T10282": (2625, "Finansal risk ve oynaklık modellemesi finansal ekonometri"),
    "T11496": (2628, "Kredi riski ve finansal düzenlemeler finansal risk yönetimi"),
    "T14101": (2627, "21. yüzyıl finansal krizi"),
    "T14166": (900, "Avrupa para ve maliye politikaları Avrupa Birliği ekonomisi"),
    "T11531": (919, "Sağlık sistemleri ve reformları sağlık ekonomisi"),
}

ONAYLAR: list[str] = [
    "T14402", "T14237", "T14429", "T13598", "T14284", "T12752", "T13120",
    "T13572", "T13369", "T10664", "T12262", "T11550", "T14413", "T13898",
    "T13904", "T14335", "T11741", "T13624", "T12877", "T13041", "T14087",
    "T13910", "T13765", "T14228", "T10092", "T11549", "T10013", "T12191",
    "T11611", "T10548", "T12189", "T10871", "T13208", "T10701", "T13013",
    "T14297", "T12179",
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
        ", (25) doğrulama turu 18: History and Philosophy of Science / Urban Studies / AI / Industrial Engineering / Visual Arts / Applied Mathematics / Cell Biology / MIS / Finance."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    mevcut["onaylananlar"] = sorted(onaylar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} düzeltme ({bos} zaten doğru, {atlanan} atlandı) | {onay_yeni} onay | toplam {len(kayitlar)+len(onaylar)}")


if __name__ == "__main__":
    main()
