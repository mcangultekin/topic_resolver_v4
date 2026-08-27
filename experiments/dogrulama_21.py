"""Doğrulama turu, 21. parti: 30 küçük subfield."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.catalog.ukod import load_taxonomy

KARARLAR: dict[str, tuple[int, str]] = {
    # Geophysics
    "T10271": (2875, "Sismik görüntüleme ve ters çözüm sismoloji"),
    "T10413": (2879, "Yüksek basınç jeofiziği uygulamalı jeofizik"),
    "T13205": (2893, "Dünya çapında jeolojik ve jeofizik çalışmalar jeoloji"),
    "T13404": (2896, "Latin Amerika'da tektonik çalışmalar yapısal jeoloji"),
    "T12821": (2893, "Jeolojik oluşumlar ve süreçler jeoloji"),
    # Literature and Literary Theory
    "T12542": (566, "İkinci dil öğrenimi ve öğretimi dil edinimi"),
    "T12184": (581, "Dilbilim ve eğitim araştırması uygulamalı dilbilim"),
    "T12586": (711, "Folklor, mitoloji ve edebiyat Türk halk bilimi"),
    "T11935": (656, "Okuryazarlık, medya ve eğitim medya okuryazarlığı"),
    "T12214": (654, "Medya etkisi ve sağlık kitle iletişimi"),
    "T12377": (625, "Dijital beşeri bilimler dijital edebiyat"),
    # Biochemistry
    "T13711": (1436, "Çevre bilimi ve teknolojisi enstrümantal yöntemler"),
    "T10035": (379, "Fitokimyasallar ve antioksidan aktivite farmakognozi"),
    "T12770": (202, "Amino asit enzimleri ve metabolizması enzimler"),
    "T10445": (205, "Antioksidan aktivite ve oksidatif stres hücre metabolizması"),
    "T12910": (389, "Eikozanoidler ve hipertansiyon farmakolojisi temel farmakoloji"),
    "T10693": (411, "Kan transfüzyonu ve yönetimi hematoloji"),
    "T11481": (205, "Biyolojide kükürt bileşikleri hücre metabolizması"),
    "T12497": (379, "Annonaceae'nin geleneksel ve tıbbi kullanımı farmakognozi"),
    "T12915": (201, "Biyokimyasal asit araştırmaları analitik biyokimya"),
    # Control and Systems Engineering
    "T13717": (104, "İleri algoritmalar ve uygulamaları makine öğrenmesi algoritmaları"),
    "T14225": (1763, "İleri sensör ve kontrol sistemleri elektronik algılayıcılar"),
    "T14470": (144, "İleri veri işleme teknikleri veri analizi"),
    "T12290": (43 + 5, "İnsan hareketi ve animasyon grafikler ve oyunlar"),
    "T14420": (1800, "Sistem ve sinyal işlemede ileri araştırma sinyal işleme"),
    # Speech and Hearing
    "T12831": (2237, "Okul sağlığı ve hemşirelik eğitimi hemşirelik"),
    "T11692": (1909, "Gürültü etkileri ve yönetimi akustik ve gürültü kontrolü"),
    "T13036": (3075, "Veteriner hekimlik uygulama ve eğitimi"),
    "T14507": (2508 + 10, "Tarih, kültür ve toplum küresel ve dünya tarihi"),
    "T11358": (2244, "Disfaji değerlendirmesi ve yönetimi konuşma patolojisi"),
    "T13071": (749, "Dijital hikâye anlatımı ve eğitim öğretim teknolojileri"),
    "T13206": (351, "Yenidoğan cilt bakımı yenidoğan"),
    "T12823": (2161, "Ergen ve çocuk sağlığı çocuk ve ergen gelişimi"),
    "T14040": (2087, "Problem çözme becerileri gelişimi biliş"),
    "T13813": (362, "Oral ve kraniyofasiyal lezyonlar oral tıp ve patoloji"),
    # Small Animals
    "T10838": (279, "Hayvan davranışı ve refahı"),
    "T12281": (3075, "Hayvan deneyleri ve alternatifleri veteriner etik"),
    # Museology
    "T14380": (91, "Kütüphaneler ve bilgi hizmetleri kütüphane çalışmaları"),
    "T13922": (2360, "Tarihsel sanat ve kültür çalışmaları sanat tarihi"),
    "T12514": (2295, "Moda ve kültürel tekstiller geleneksel Türk sanatları"),
    "T13367": (1374, "Kültürel ve sosyopolitik çalışmalar kültür sosyolojisi"),
    "T13268": (2305, "Fotoğraf ve görsel sanatlar"),
    "T13316": (2304, "El sanatları, tekstil ve tasarım"),
    "T14035": (630, "Edebiyat, kültür ve estetik karşılaştırmalı edebiyat"),
    "T13515": (1567, "Kültürel ve iletişim tasarımı araştırması görsel tasarım"),
    # Computer Science Applications
    "T12797": (2569, "Bilgisayar teknolojileri tarihi mühendislik ve teknoloji tarihi"),
    "T14246": (828, "E-öğrenme ve bilgi yönetimi eğitim teknolojisi"),
    "T11122": (830, "Çevrimiçi öğrenme ve analitik öğrenme analitiği"),
    "T12171": (828, "Açık eğitim ve e-öğrenme"),
    "T10533": (167, "Programlama öğretimi programlama dilleri"),
    "T13541": (39, "Nesnelerin interneti tabanlı kontrol sistemleri"),
    "T14114": (954, "Dijital medya ve felsefe teknoloji felsefesi"),
    # Transportation
    "T13800": (2719, "Deprem ve afet etki çalışmaları afet yönetimi"),
    "T13154": (1090, "Hukuki ve düzenleyici analiz hukuk teorisi"),
    "T10298": (1600, "Kentsel ulaşım ve erişilebilirlik ulaşım planlaması"),
    "T10698": (1600, "Ulaştırma planlaması ve optimizasyonu"),
    "T13562": (2762, "Kruvaziyer turizmi yönetimi turizm yönetimi"),
    "T11980": (1184, "İnsan hareketliliği ve konum analizi ulaşım coğrafyası"),
    "T12985": (1732, "Denizcilik güvenliği ve tarihi deniz mühendisliği"),
    "T14250": (1783, "Enerji ve çevre sistemleri enerji"),
    "T12725": (2770, "Ulaştırma ve lojistik sistemleri"),
    # Global and Planetary Change (kalan)
    "T10332": (292, "Amfibi ve sürüngen biyolojisi omurgalı biyolojisi"),
    # Waste Management
    "T14249": (2857, "Su kalitesi izleme ve analizi kirletici hidrolojisi"),
    "T12017": (1714, "Geri dönüşüm ve atık yönetimi teknikleri"),
    "T11108": (1719, "Kentsel katı atık yönetimi katı ve tehlikeli atıklar"),
    "T12524": (1481, "Kimyasal sentez ve karakterizasyon organik sentez"),
    "T12186": (3038, "Fosfor ve besin yönetimi gübreler"),
    "T11781": (1853, "Atıksu arıtma ve yeniden kullanım"),
    "T11624": (1853, "Yapay sulak alanlarla atıksu arıtma"),
    "T14179": (1714, "Atık yönetimi ve geri dönüşüm"),
    "T11952": (1719, "Düzenli depolama çevresel etki çalışmaları"),
    # Oncology (kalan)
    "T11296": (2195, "COVID-19 ve sağlık hizmetlerine etkisi hastalık yükleri"),
    "T14364": (429, "Klusterin ve hastalık patolojisi klinik kimya"),
    # Mechanical Engineering (kalan)
    "T11737": (1942, "İleri malzemeler ve mekanik malzeme karakterizasyonu"),
    # General Social Sciences (kalan)
    "T12913": (1389, "Disiplinlerarası araştırma derlemesi sosyolojik metodoloji"),
    "T14198": (931, "Felsefi düşünce ve analiz metafelsefe"),
    "T14371": (963, "Hume felsefesi 17. yüzyıl felsefesi"),
    "T13671": (973, "Felsefe ve fenomenoloji kıta felsefesi"),
    "T14375": (1374, "Kültürel, dilbilimsel ve ekonomik çalışmalar kültür sosyolojisi"),
    "T13586": (2195, "HIV, TB ve CYBE epidemiyolojisi hastalık yükleri"),
    "T13066": (1349, "Bilgi toplumu ve teknoloji eğilimleri bilgi sosyolojisi"),
    "T14340": (2685, "İslami sosyal raporlama sürdürülebilirlik muhasebesi"),
    # Reproductive Medicine
    "T11662": (1090, "Hukuki olgular ve yorum hukuk teorisi"),
    "T13656": (2563, "Bilim, araştırma ve tıp bilim tarihi"),
    "T10550": (326, "Yumurtalık kanseri jinekolojik onkoloji"),
    "T10390": (509, "Yumurtalık işlevi ve bozuklukları"),
    "T10935": (509, "Endometriozis kadın hastalıkları ve doğum"),
    "T10960": (494, "Üreme hormonlarının hipotalamik kontrolü sistem fizyolojisi"),
    # Physical and Theoretical Chemistry
    "T13297": (2563, "Kimyanın tarihi ve gelişimi bilim tarihi"),
    "T12327": (1444, "Çeşitli kimya araştırma konuları fiziksel kimya"),
    "T11129": (1444, "Fotokimya ve elektron transferi"),
    # Public Health (kalan)
    "T14293": (488, "Biyoteknoloji ve ilgili alanlar tıbbi biyoteknoloji"),
    "T13751": (2278, "Sağlık ve eğitimde çeşitli yaklaşımlar"),
    "T12168": (2283, "Sağlık ve tıp araştırmalarının etkisi uygulama bilimi"),
    "T13275": (426, "Tıp ve sağlık bilimleri araştırması iç hastalıkları"),
    "T13945": (1102, "Hukuki, sağlık ve COVID-19 sorunları sağlık hukuku"),
    # Hardware and Architecture
    "T10054": (41, "Paralel hesaplama ve optimizasyon yüksek performanslı hesaplama"),
    "T10904": (1772, "Gömülü sistem tasarım teknikleri"),
    "T11032": (1764, "VLSI ve analog devre testi cihaz performansı"),
    "T10933": (35, "Gerçek zamanlı sistem çizelgeleme işletim sistemleri"),
    "T12122": (114, "Fiziksel klonlanamaz fonksiyonlar donanım güvenliği"),
    "T12326": (29, "Ağ paketi işleme ağ oluşturma ve iletişim"),
    "T14067": (30, "Bulut bilişim ve uzak masaüstü"),
    "T14098": (32, "Hesaplamada enerji verimliliği enerji tasarruflu hesaplama"),
    # Animal Science and Zoology
    "T13294": (2948, "Hayvancılık ve kanatlı yönetimi hayvansal üretim"),
    "T13338": (3072, "Farmakolojik etkiler ve testler veteriner farmakoloji"),
    # Development
    "T11168": (1229 + 1, "Uluslararası kalkınma ve yardım gelişme çalışmaları"),
    "T12636": (1172, "Bölgesel kalkınma ve yenilik kalkınma coğrafyası"),
    "T12667": (902, "Rusya'da ekonomik ve teknolojik gelişmeler bölgesel iktisat"),
    "T12490": (170, "Yazılım mühendisliği ve tasarım örüntüleri yazılım mimarisi"),
    "T14418": (922, "Kalkınma, etik ve toplum sürdürülebilir kalkınma"),
    "T14218": (792, "Mühendislik eğitimi ve küresel etki"),
    "T14027": (827, "21. yüzyıl eğitimi ve yönetişimi eğitim politikası"),
    # Human-Computer Interaction
    "T11398": (23, "El hareketi tanıma sistemleri örüntü tanıma"),
    "T13155": (577, "Dijital iletişim ve dil söylem dilbilimi"),
    # Paleontology
    "T10087": (2403, "Arkeoloji ve eski çevre çalışmaları arkeoloji bilimi"),
    "T12142": (293, "Deniz omurgasızları fizyolojisi omurgasız biyolojisi"),
    "T12637": (277, "Scarabaeidae taksonomisi entomoloji"),
    # Aquatic Science
    "T11390": (176, "Deniz yosunu kaynaklı biyoaktif bileşikler algoloji"),
    "T12710": (2076, "Mühendislik ve tarımsal yenilikler ziraat mühendisliği"),
    # Orthopedics and Sports Medicine
    "T10071": (422, "Kemik sağlığı ve osteoporoz endokrinoloji"),
    "T11246": (442, "Spor yaralanmaları ve önlenmesi spor hekimliği"),
    "T10455": (436, "Ayak ve ayak bileği cerrahisi ortopedi"),
    "T11068": (436, "Tendon yapısı ve tedavisi ortopedi"),
    "T12209": (441, "Kemik ve eklem hastalıkları romatoloji"),
    "T12269": (2029, "Titreşimin sağlığa etkileri ergonomi"),
    # Emergency Medical Services
    "T11430": (2719, "Afet müdahalesi ve yönetimi"),
    "T11990": (2279, "Küresel sağlık işgücü sorunları sağlık yönetimi"),
    "T13770": (339, "Çocuk sağlığı ve solunum hastalıkları çocuk göğüs hastalıkları"),
    "T10641": (434, "Santral venöz kateter ve hemodiyaliz nefroloji"),
    "T12367": (368 - 1, "Diş travması ve tedavileri restoratif diş tedavisi"),
    "T11773": (2279, "Sağlık operasyonları ve çizelgeleme sağlık yönetimi"),
    # Physical Therapy
    "T13224": (2178, "Spor ve beden eğitimi araştırması"),
    "T10114": (2243, "Denge, yürüyüş ve düşme önleme fiziksel tıp ve rehabilitasyon"),
    "T11718": (2178, "Beden eğitimi ve pedagoji"),
    "T13189": (2178, "Beden eğitimi ve antrenman çalışmaları"),
    "T12315": (2166, "Yaşlılarda araç kullanımı yaşlanma psikolojisi"),
    "T14407": (2176, "Atletik antrenman ve eğitim antrenman"),
}

ONAYLAR: list[str] = [
    "T10001", "T11757", "T10110", "T10572", "T12424", "T13474", "T14192",
    "T11844", "T14270", "T12810", "T13293", "T13344", "T11525", "T11074",
    "T11899", "T11905", "T12322", "T11580", "T12249", "T13385", "T13791",
    "T11462", "T11704", "T14100", "T10029", "T13530", "T12615", "T14296",
    "T11752", "T10336", "T10583", "T12379", "T10755", "T12103", "T13434",
    "T11138", "T10834", "T10998", "T12907", "T11062", "T10568", "T13451",
    "T13640", "T10116", "T11156", "T13539", "T12044", "T12274", "T10798",
    "T13253", "T11824", "T14212", "T13252", "T10152", "T10333", "T11495",
    "T12674", "T12365", "T12691", "T11047", "T12275", "T13700", "T11432",
    "T11540", "T14315", "T13926", "T14439", "T10648", "T10470", "T10789",
    "T11707", "T10803", "T14074", "T11926", "T11354", "T10109", "T10955",
    "T12319", "T10450", "T13892", "T12841", "T13391", "T10157", "T13986",
    "T13037" if False else "T11662",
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

    mevcut["_aciklama"] = mevcut["_aciklama"].rstrip(".") + ", (28) doğrulama turu 21: 30 küçük subfield."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    mevcut["onaylananlar"] = sorted(onaylar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} düzeltme ({bos} zaten doğru, {atlanan} atlandı) | {onay_yeni} onay | toplam {len(kayitlar)+len(onaylar)}")


if __name__ == "__main__":
    main()
