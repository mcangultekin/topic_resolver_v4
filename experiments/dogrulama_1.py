"""Doğrulama turu, 1. parti: yığılma oranı en yüksek beş subfield.

Yöntem değişti. Gömlem tabanlı aday üretimi ölçüldü ve bırakıldı (495 elle
karara karşı BGE-M3 top-1 = 0.147, top-10 = 0.469; topic açıklamasını eklemek
sonucu 0.129'a düşürdü). Artık aday listesi yok: mevcut eşleşmeler yaprağa
göre gruplanıp basılıyor, yanlış olanlar işaretleniyor, doğru yaprak ilgili
UKOD alt ağacından doğrudan seçiliyor.

Kapsam: Molecular Biology (135), Organic Chemistry (61),
Literature and Literary Theory (53), Biomaterials (13),
Global and Planetary Change (30).

Bu subfield'lar için `subfield_havuzlari.py`'de havuz tanımlı değil; kararlar
taksonominin tamamı üzerinden verildi. Mevcut eşleşmesi doğru bulunanlar
listeye alınmadı.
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
    # ---------- Molecular Biology: "Proteomik" mıknatısından çıkanlar
    "T12254": (190, "Biyoinformatikte makine öğrenmesi yöntem geliştirme"),
    "T10521": (264, "RNA ve protein sentezi gen ifadesi"),
    "T11710": (197, "Biyomedikal metin madenciliği uygulamalı biyoinformatik"),
    "T10602": (203, "Glikozilasyon ve glikoproteinler glikobiyoloji"),
    "T10911": (1481, "Kimyasal sentez ve analiz organik kimyasal sentez"),
    "T10207": (1434, "İleri biyoalgılama ve biyoanaliz"),
    "T10044": (215, "Protein yapısı ve dinamiği yapısal biyoloji"),
    "T10269": (261, "Epigenetik ve DNA metilasyonu"),
    "T11970": (273, "Moleküler biyoloji teknikleri moleküler genetik"),
    "T10725": (264, "RNA interferansı ve gen aktarımı gen ifadesi"),
    "T10497": (301, "Mantar ve maya genetiği mikrobiyal genetik"),
    "T10604": (264, "RNA araştırması ve splicing gen ifadesi"),
    "T10887": (191, "Biyoinformatik ve genomik ağlar biyolojik ağ analizi"),
    "T10836": (195, "Metabolomik ve kütle spektrometrisi"),
    "T10222": (266, "Genomik ve kromatin dinamiği genom yapısı"),
    "T11663": (303, "Böceklerde viral enfeksiyonlar viroloji"),
    "T10773": (207, "Hücre dışı veziküller hücresel etkileşimler"),
    "T12257": (1479, "Biyoaktif doğal bileşikler doğal ürün kimyası"),
    "T10621": (191, "Gen düzenleyici ağ analizi biyolojik ağ analizi"),
    "T11561": (1499, "Protein hidrolizi ve biyoaktif peptitler"),
    "T12360": (1479, "Bitki kaynaklı lignanlar doğal ürün kimyası"),
    "T11559": (452, "Lösemide retinoidler hematolojik tümörler"),
    "T12827": (273, "Biyokimyasal ve moleküler araştırma moleküler genetik"),
    "T11305": (426, "Amiloidoz tanı ve tedavisi iç hastalıkları"),
    "T11924": (205, "Poliamin metabolizması hücre metabolizması"),
    "T14285": (1871, "Biyopolimer sentezi polimer bilimi"),
    "T13736": (1494, "Steroid kimyası biyolojik olarak aktif moleküller"),
    "T11237": (181, "Bitkide gen ifadesi analizi bitki moleküler biyolojisi"),
    "T12441": (205, "Porfirin metabolizması hücre metabolizması"),
    "T11335": (469, "Prion hastalıkları nörolojik hastalık"),
    "T11124": (215, "Protein saflaştırma ve kararlılık yapısal biyoloji"),
    "T12566": (179, "Brassica'da azot ve kükürt etkileri bitki fizyolojisi"),
    "T13326": (215, "Biyokimyasal ve yapısal karakterizasyon yapısal biyoloji"),
    "T12576": (197, "Aşı ve immünoinformatik uygulamalı biyoinformatik"),
    "T12104": (202, "Protein tirozin fosfatazlar enzimler"),
    "T11736": (261, "Histon deasetilaz inhibitörleri epigenetik"),
    "T12867": (1434, "İleri biyoalgılama teknikleri biyoanaliz"),
    "T12688": (202, "Mikrobiyal metabolizma ve enzim işlevi enzimler"),
    "T13157": (216, "Kansere ilişkin gen düzenlenmesi kanser biyolojisi"),
    "T12763": (202, "ATP sentaz ve ATPazlar enzimler"),
    "T12534": (202, "Protein yıkımı ve inhibitörleri enzimler"),
    "T12946": (196, "Fraktal ve DNA dizi analizi sekans analizi"),
    "T13725": (202, "Ananas ve bromelain enzimler"),
    "T13651": (1479, "Tıbbi bitkiler ve biyoaktif bileşikler doğal ürün kimyası"),
    "T13012": (1494, "Koenzim Q10 biyolojik olarak aktif moleküller"),
    # ---------- Molecular Biology: "Genotoksisite" mıknatısından çıkanlar
    "T10015": (267, "Genomik ve filogenetik çalışmalar genomik"),
    "T10066": (300, "Bağırsak mikrobiyotası mikrobiyal ekoloji"),
    "T10432": (1493, "DNA ve nükleik asit kimyası biyolojik makromoleküller"),
    "T10123": (266, "DNA onarım mekanizmaları genom yapısı"),
    "T10878": (273, "CRISPR ve genetik mühendislik moleküler genetik"),
    "T11515": (297, "Bacillus ve Francisella bakteriyoloji"),
    "T11385": (1479, "Doğal ürün biyoaktiviteleri ve sentezi"),
    "T10593": (297, "Bakteriyel biyofilmler bakteriyoloji"),
    "T14049": (182, "Bitki ve mantar tür tanımları bitki morfolojisi"),
    "T11956": (262, "Cinsel farklılaşma bozuklukları gelişimsel genetik"),
    "T11845": (216, "Kanser terapötikleri kanser biyolojisi"),
    "T12756": (379, "Bitki toksisitesi ve farmakolojik özellikler farmakognozi"),
    "T12215": (379, "Fitokimyasal çalışmalar farmakognozi"),
    "T12530": (1479, "Biyoaktif diterpenoidler doğal ürün kimyası"),
    "T11332": (379, "Genomik ve fitokimyasallar farmakognozi"),
    "T12610": (264, "RNA düzenlenmesi ve hastalık gen ifadesi"),
    "T12187": (202, "Glutatyon transferazlar enzimler"),
    "T13454": (1481, "Fenotiyazin sentezi organik kimyasal sentez"),
    "T12685": (379, "Fitokimyasal bileşiklerin biyolojik aktivitesi farmakognozi"),
    "T11889": (379, "Ginseng biyolojik etkileri farmakognozi"),
    "T13221": (1479, "Diterpenoid ve biflavonoid aktivitesi doğal ürün kimyası"),
    "T11884": (205, "Redoks biyolojisi ve oksidatif stres hücre metabolizması"),
    "T12820": (261, "Kromatin yeniden şekillenmesi epigenetik"),
    "T14065": (273, "Biyolojik araştırma ve hastalık moleküler genetik"),
    "T13188": (1479, "Alkaloid sentezi ve biyoaktivitesi doğal ürün kimyası"),
    # ---------- Molecular Biology: hücre grubundan çıkanlar
    "T11841": (268, "Çekirdek yapısı ve işlevi hücre ve çekirdek bölünmesi"),
    "T11289": (192, "Tek hücre ve mekansal transkriptomik"),
    "T10301": (205, "Mitokondri işlevi hücre metabolizması"),
    "T11927": (180, "Bitki üreme biyolojisi"),
    "T12668": (299, "Maya ve pas mantarları mikoloji"),
    "T11919": (360, "Diş gelişimi ve anomalileri kraniyofasiyal biyoloji"),
    "T11677": (342, "Doğuştan kalp defektleri çocuk kardiyolojisi"),
    "T12140": (445, "Böbrek ve ilişkili kanserler üroloji"),
    "T11078": (401, "İnflamazom ve bağışıklık bozuklukları doğuştan bağışıklık"),
    "T11219": (422, "Kemik metabolizması endokrinoloji"),
    "T10691": (395, "Retina gelişimi ve bozuklukları göz hastalıkları"),
    "T10441": (494, "Kas fizyolojisi sistem fizyolojisi"),
    "T12789": (262, "Planarya biyolojisi gelişimsel genetik"),
    "T13426": (264, "Kruppel benzeri faktörler gen ifadesi"),
    "T12835": (264, "FOXO transkripsiyon faktörü gen ifadesi"),
    # ---------- Molecular Biology: küçük gruplardaki yanlışlar
    "T13937": (197, "Genetik ve biyoinformatik uygulamalı biyoinformatik"),
    "T11879": (300, "Protist çeşitliliği ve filogenisi mikrobiyal ekoloji"),
    "T10303": (179, "Fotosentez süreçleri bitki fizyolojisi"),
    "T11339": (474, "Metabolizma, diyabet ve kanser metabolik tıp"),
    "T10240": (187, "Bitki doku kültürü ve rejenerasyonu"),
    "T11882": (177, "Bitki biyokimyası ve biyosentezi"),
    # ---------- Organic Chemistry
    "T12527": (1480, "Kimya ve stereokimya fiziksel organik kimya"),
    "T13124": (1481, "Kimyasal sentez ve alkaloidler organik sentez"),
    "T10835": (1481, "Karbonhidrat kimyası ve sentezi"),
    "T10274": (1481, "Sentez ve biyolojik aktivite organik sentez"),
    "T14099": (1481, "Heterosiklik bileşik sentezi"),
    "T10405": (1871, "İleri polimer sentezi polimer bilimi"),
    "T10354": (1481, "Katalitik C–H fonksiyonlandırma organik sentez"),
    "T10721": (1480, "Yüzey aktif maddeler ve koloidal sistemler fiziksel organik kimya"),
    "T14459": (1481, "Organik bileşiklerin sentezi ve reaksiyonları"),
    "T11748": (1481, "Organofosfor bileşik sentezi"),
    "T13160": (1494, "Sentez ve biyolojik değerlendirme aktif moleküller"),
    "T12893": (1481, "Sikloadisyon reaksiyonları organik sentez"),
    "T10909": (1437, "Yenilebilir yağ kalitesi ve analizi kalite kontrolü"),
    "T10956": (1970, "Fulleren kimyası nanomalzemeler"),
    "T11440": (1481, "Klik kimyası organik sentez"),
    "T11298": (1481, "Aromatik bileşiklerin sentezi"),
    "T10817": (1481, "Çok bileşenli heterosiklik sentez"),
    "T12251": (1481, "Sentez ve katalitik reaksiyonlar"),
    "T10578": (1480, "Supramoleküler kimya fiziksel organik kimya"),
    "T13304": (1481, "Kükürt içeren bileşiklerin sentezi"),
    "T12270": (1481, "Mikrodalga destekli sentez"),
    "T12318": (1481, "Kinazolinon sentezi"),
    "T12410": (1493, "Yapısal ve kimyasal analiz biyolojik makromoleküller"),
    "T13230": (1481, "Heterosiklik bileşiklerin sentezi ve reaktivitesi"),
    "T12526": (1494, "Antimikrobiyal ajanlar biyolojik olarak aktif moleküller"),
    "T11790": (1481, "N-heterosiklik karbenler organik sentez"),
    "T13115": (1481, "Eksenel ve atropizomerik kiralite sentezi"),
    "T13833": (1481, "Ferrosen kimyası organik sentez"),
    "T13105": (1494, "Benzodiazepin türevleri aktif moleküller"),
    "T13489": (1481, "β-laktam bileşik sentezi"),
    "T13859": (1481, "Organik kimya sentez yöntemleri"),
    "T13265": (1481, "Tetrazol türevi sentezi"),
    "T13239": (1481, "Fosfor bileşikleri ve reaksiyonları"),
    "T13649": (1481, "İleri sentetik organik kimya"),
    "T12562": (1481, "Pirol sentezi ve karakterizasyonu"),
    "T14318": (1871, "Polidiasetilen malzemeler polimer bilimi"),
    "T12653": (1481, "Siklizasyon ve arin kimyası"),
    "T12973": (1481, "İndol türevi sentezi"),
    "T13876": (1494, "Kimyasal sentez ve farmakolojik çalışmalar aktif moleküller"),
    "T11989": (1481, "Oksidatif organik reaksiyonlar organik sentez"),
    "T11831": (1481, "Kimyasal sentez ve reaksiyonlar"),
    "T12240": (1970, "Katalitik reaksiyonlar için nanomalzemeler"),
    "T12852": (1480, "Kimyasal termodinamik ve moleküler yapı fiziksel organik kimya"),
    "T12570": (1871, "Fotopolimerizasyon polimer bilimi"),
    "T11441": (1481, "Organobor ve organosilikon kimyası"),
    # ---------- Literature and Literary Theory
    "T11893": (587, "Alman edebiyatı ve kültürü"),
    "T13028": (630, "Edebiyat ve kültür çalışmaları karşılaştırmalı edebiyat"),
    "T14149": (638, "Tarihsel ve edebi analizler stilistik ve metinsel analiz"),
    "T12977": (604, "İspanyol edebiyatı ve kültürü"),
    "T12912": (636, "Shakespeare ve uyarlama rönesans edebiyatı"),
    "T13704": (598, "Fransız edebiyatı ve şiiri"),
    "T13179": (626, "Edebiyat, kültür ve eleştiri edebi teori"),
    "T13174": (603, "Amerikan ve İngiliz edebiyatı analizi"),
    "T12972": (587, "Alman sömürgeciliği ve kimlik çalışmaları"),
    "T10366": (638, "Söylem analizi stilistik ve metinsel analiz"),
    "T10011": (630, "Edebiyat tarihi ve temaları karşılaştırmalı edebiyat"),
    "T12457": (627, "Ekoeleştiri ve çevre edebiyatı"),
    "T11717": (637, "Postkolonyal edebiyat çalışmaları"),
    "T12130": (632, "Çağdaş edebiyat ve eleştiri modern ve postmodern edebiyat"),
    "T14172": (611, "Latin Amerika kültür çalışmaları"),
    "T13667": (598, "Fransız edebiyatı ve eleştirisi"),
    "T13145": (634, "Polisiye ve dedektif kurgu popüler ve tür edebiyatı"),
    "T12974": (632, "Modernist edebiyat ve eleştiri"),
    "T13024": (626, "Edebi teori ve kültürel hermenötik"),
    "T13433": (630, "Dünya edebiyatında kısa öykü"),
    "T13329": (603, "Joseph Conrad ve edebiyat"),
    "T14217": (610, "Amerikan edebiyatı ve mizah kuzey amerika edebiyatı"),
    "T13778": (630, "Karşılaştırmalı ve dünya edebiyatı"),
    "T13250": (638, "Göstergebilim ve temsil stilistik ve metinsel analiz"),
    "T14001": (603, "Evelyn Waugh çalışmaları İngiliz edebiyatı"),
    "T14385": (587, "Franz Kafka çalışmaları Alman edebiyatı"),
    "T14305": (610, "Modern Amerikan edebiyatı"),
    "T13666": (632, "Edebiyatta postmodernizm"),
    "T13466": (630, "Karşılaştırmalı edebi analiz"),
    "T12398": (638, "Şiir analizi ve eleştirisi stilistik ve metinsel analiz"),
    "T12678": (626, "Edebiyatta temalar edebi teori"),
    "T11794": (604, "Erken modern İspanyol edebiyatı"),
    "T13245": (632, "Samuel Beckett ve modernizm"),
    "T14193": (630, "Edebiyat ve kültürel bellek"),
    "T13450": (618, "Türk edebiyatı ve kültürü modern Türk edebiyatı"),
    "T12559": (598, "Fransız edebiyatı ve eleştirel teori"),
    "T12461": (626, "Anlatı teorisi ve analizi edebi teori"),
    "T13427": (611, "Latin Amerika edebiyatı analizi"),
    "T13733": (635, "Moravian Kilisesi ve William Blake romantik dönem edebiyatı"),
    "T14247": (630, "Borges ve Kipling karşılaştırmalı edebiyat"),
    "T13486": (611, "Büyülü gerçekçilik ve García Márquez"),
    "T13259": (610, "Amerikan Yahudi kurgusu"),
    "T13672": (603, "Thomas Hardy edebiyat çalışmaları"),
    # ---------- Biomaterials
    "T12012": (176, "Diyatome ve alg araştırmaları algoloji"),
    "T10661": (1871, "Biyobozunur polimer sentezi polimer bilimi"),
    "T10063": (484, "Nanoparçacık temelli ilaç taşınımı nanoilaç"),
    "T10610": (1871, "İleri selüloz araştırmaları polimer bilimi"),
    "T13185": (1479, "Fitokimya ve biyoaktif bileşikler doğal ürün kimyası"),
    "T10530": (1945, "Magnezyum alaşımları metaller ve alaşım malzemeleri"),
    "T11278": (1868, "Kalsiyum karbonat kristalizasyonu malzeme bilimi"),
    "T10488": (1940, "Gıda ambalajı için nanokompozit filmler kompozit malzemeler"),
    "T11419": (1868, "Supramoleküler kendiliğinden düzenlenme malzeme bilimi"),
    "T12085": (1499, "Kolajen ekstraksiyonu proteinler ve peptitler"),
    # ---------- Global and Planetary Change
    "T10230": (221, "Deniz ve balıkçılık araştırmaları deniz ekolojisi"),
    "T11588": (2819, "Atmosferik gaz dinamiği atmosferik bileşim ve kimya"),
    "T11753": (517, "Orman yönetimi ve politikası doğal kaynak yönetimi"),
    "T10347": (2818, "Atmosferik aerosoller ve bulutlar"),
    "T10266": (179, "Bitki su ilişkileri ve karbon dinamiği bitki fizyolojisi"),
    "T11088": (2987, "Deniz çift kabukluları ve yetiştiriciliği"),
    "T11524": (1668, "İleri uçak tasarımı aerodinamik"),
    "T14329": (538, "Bilim ve iklim çalışmaları iklim değişikliğinin ekolojik etkileri"),
    "T13507": (630, "Edebiyat, siyaset ve sürgün karşılaştırmalı edebiyat"),
    "T11089": (228, "Radyoaktif kirlilik ve transfer radyoekoloji"),
    "T12213": (233, "Deniz ekolojisi ve istilacı türler istila ekolojisi"),
    "T11963": (516, "Işığın çevre ve sağlığa etkisi çevresel değerlendirme ve izleme"),
    "T10319": (518, "Koruma ve biyolojik çeşitlilik"),
    "T10119": (539, "İklim değişikliği yönetişimi insan adaptasyonu"),
    "T12916": (2823, "COVID-19'un hava kalitesine etkisi hava kirliliği süreçleri"),
    "T13203": (516, "Çin'de çevresel değişimler çevresel değerlendirme ve izleme"),
    "T13377": (533, "Ekosistem dinamiği ve dayanıklılığı ekosistem işlevi"),
    "T10555": (535, "Ateşin ekosistemlere etkisi yangın ekolojisi"),
    "T10226": (532, "Arazi kullanımı ve ekosistem hizmetleri"),
    "T10930": (2859, "Taşkın riski değerlendirmesi yüzey suyu hidrolojisi"),
    "T11186": (2859, "Hidroloji ve kuraklık analizi yüzey suyu hidrolojisi"),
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

    yeni = bos = 0
    for topic_id, (yaprak_id, gerekce) in KARARLAR.items():
        if topic_id in kayitlar or topic_id in onaylanan:
            raise SystemExit(f"{topic_id} önceki partide karara bağlanmış")
        topic = catalog.require(topic_id)
        node = tax.require(yaprak_id)
        if not node.is_leaf:
            raise SystemExit(f"{yaprak_id} yaprak değil: {node.tr}")
        if node.tr.rstrip().endswith("(Diğer)"):
            raise SystemExit(f"{topic_id} torba yaprağa gidiyor: {node.tr}")
        if yaprak_id == ham[topic_id]["ukod_leaf_id"]:
            bos += 1
            continue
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

    mevcut["_aciklama"] = mevcut["_aciklama"].replace(
        "(7) Electrical and Electronic Engineering.",
        "(7) Electrical and Electronic Engineering, (8) doğrulama turu 1: "
        "Molecular Biology / Organic Chemistry / Literature and Literary Theory / "
        "Biomaterials / Global and Planetary Change.",
    )
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} yeni düzeltme ({bos} zaten doğruymuş), toplam {len(kayitlar)}")


if __name__ == "__main__":
    main()
