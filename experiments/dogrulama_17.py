"""Doğrulama turu, 17. parti: Accounting, Renewable Energy, Building and
Construction, Pathology and Forensic Medicine, Astronomy, Pediatrics,
Language and Linguistics, Statistics, Developmental and Educational Psychology.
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
    # ---------- Accounting
    "T11365": (2631, "İslami finans ve bankacılık"),
    "T14030": (1115, "Vergilendirme ve hukuki sorunlar vergi hukuku"),
    "T11508": (2687, "Kurumlar vergisi ve vergiden kaçınma vergilendirme muhasebesi"),
    "T10081": (2676, "Denetim ve kazanç yönetimi denetim ve mali sorumluluk"),
    "T10517": (2630, "Finansal okuryazarlık ve emeklilik hanehalkı finansmanı"),
    "T12509": (2681, "Şirket iflası ve yönetişimi kurumsal yönetişim"),
    "T13509": (2677, "Muhasebe ve finansal yönetim finansal muhasebe"),
    "T12544": (2682, "İşletme sermayesi ve finansal performans mali tablo analizi"),
    "T13972": (1128, "İşletme hukuku ve etiği şirketler hukuku"),
    "T12276": (2628, "Finansal kuruluşlarda risk yönetimi"),
    "T13744": (2623, "Finansal okuryazarlık ve davranış davranışsal finans"),
    "T11653": (2626, "Finansal sıkıntı ve iflas tahmini finansal öngörü"),
    "T12378": (793, "Muhasebe eğitimi ve kariyer ekonomi-işletme eğitimi"),
    "T14183": (2600, "Bankacılık sektörü performansı bankacılık"),
    "T10019": (2681, "Kurumsal finans ve yönetişim"),
    "T11903": (2635, "Özel sermaye ve risk sermayesi yatırım yönetimi"),
    "T14180": (2780, "Hukuk, lojistik ve uluslararası ticaret"),
    "T14419": (2600, "Bankacılık sistemleri ve stratejileri"),
    "T12123": (2682, "Finansal analiz ve kurumsal yönetişim"),
    "T14239": (793, "İşletme, eğitim ve matematik araştırması"),
    "T14138": (2689, "Yaşam döngüsü maliyet analizi maliyet muhasebesi"),
    # ---------- Renewable Energy
    "T12639": (1783, "Küresel enerji ve sürdürülebilirlik enerji"),
    "T10030": (1858, "Enerji dönüşümü için elektrokatalizörler"),
    "T13691": (1783, "Enerji, çevre ve tarım analizi"),
    "T12617": (1783, "Enerji, çevre ve ulaşım politikaları"),
    "T14481": (1791, "Yenilenebilir enerji ve sürdürülebilirlik"),
    "T13331": (1716, "Enerji ve çevresel sürdürülebilirlik"),
    "T10078": (1862, "İleri fotokataliz teknikleri katalitik aktivite"),
    "T10024": (1862, "TiO2 fotokatalizi ve güneş pilleri"),
    "T11877": (1456, "Demir oksit kimyası biyoinorganik kimya"),
    "T12008": (1872, "Güneş enerjili su arıtma"),
    "T10476": (176, "Alg biyolojisi ve biyoyakıt algoloji"),
    "T11784": (1861, "CO2 indirgeme teknikleri karbon yakalama"),
    "T11626": (1456, "Metaloenzimler ve demir-kükürt proteinleri"),
    "T13746": (1920, "Mekanik sistemler ve mühendislik makine tasarımı"),
    "T13870": (516, "Çevresel ve ekolojik çalışmalar çevresel değerlendirme"),
    "T14224": (2008, "Petrol, gaz ve çevre sorunları petrol mühendisliği"),
    "T13975": (1783, "Enerji, ekonomi ve teknoloji eğilimleri"),
    # ---------- Building and Construction
    "T11006": (1831, "BIM ve inşaat entegrasyonu yapım teknolojileri"),
    "T12190": (1829, "Beton ve inşaat malzemelerinde yenilikler"),
    "T13263": (1819, "Bina enerji verimliliği mimari mühendislik"),
    "T12239": (1815, "İnşaat yönetimi ve sürdürülebilirlik yapım mühendisliği"),
    "T11344": (1824, "Trafik tahmini ve yönetimi ulaşım ve trafik"),
    "T12306": (2770, "Kentsel ve yük taşımacılığı lojistiği"),
    "T12325": (1594, "Kentsel tasarım ve mekansal analiz"),
    "T12546": (1600, "Akıllı otopark sistemleri ulaşım planlaması"),
    "T10284": (1782, "Anaerobik çürütme ve biyogaz biyokütle enerji"),
    "T12105": (1829, "Yapı malzemelerinin higrotermal özellikleri"),
    "T14456": (1897, "Patlatma etkisi ve analizi maden mühendisliği"),
    "T11511": (2012, "Tekstil liflerinin boyanması tekstil mühendisliği"),
    "T11672": (1714, "Endüstriyel atıkların geri dönüşümü atık yönetimi"),
    "T11847": (1806, "Geri dönüştürülmüş agrega betonu betonarme yapılar"),
    "T10121": (1819, "Bina enerji ve konfor optimizasyonu mimari mühendislik"),
    "T12698": (1836, "Jeouzamsal 3B modelleme fotogrametri"),
    "T10479": (1806, "Betonarme yapısal davranış"),
    "T10484": (2959, "Ahşap işleme ve özellikleri"),
    "T11933": (1897, "Madencilik ve kaynak yönetimi"),
    "T13477": (1636, "Sürdürülebilir tasarım ve gelişim tasarım"),
    "T11988": (1819, "Sürdürülebilir bina tasarımı ve değerlendirmesi"),
    "T13689": (1805, "Yeraltı altyapısı ve sürdürülebilirlik altyapı mühendisliği"),
    # ---------- Pathology and Forensic Medicine
    "T11134": (455, "Meme lezyonları ve karsinomları kanser tanısı"),
    "T13383": (457, "Tümörler ve onkolojik olgular katı tümörler"),
    "T10238": (436, "Omurga ve disk patolojisi ortopedi"),
    "T11330": (441, "Sistemik skleroz romatoloji"),
    "T10185": (452, "Lenfoma tanı ve tedavisi hematolojik tümörler"),
    "T13779": (216, "Kanser mekanizmaları ve tedavisi kanser biyolojisi"),
    "T10277": (307, "D vitamini araştırmaları beslenme bilimi"),
    "T11057": (412, "Kardiyak iskemi ve reperfüzyon kardiyoloji"),
    "T11154": (503, "İnsan ve hayvanlarda paraziter enfeksiyonlar"),
    "T13834": (423, "Whipple hastalığı gastroenteroloji"),
    "T11538": (395, "Oftalmoloji ve göz bozuklukları"),
    "T11318": (379, "Fitoöstrojen etkileri farmakognozi"),
    "T10925": (318, "Omurilik yaralanması beyin ve sinir cerrahisi"),
    "T12193": (469, "Trigeminal nevralji nöroloji"),
    "T10137": (469, "Multipl skleroz nöroloji"),
    "T11369": (453, "Kolorektal kanserde genetik faktörler kanser genetiği"),
    "T11207": (2145, "Alkol tüketimi ve sağlık etkileri madde bağımlılığı"),
    "T11730": (421, "Otoimmün büllöz deri hastalıkları dermatoloji"),
    "T14199": (2563, "Tarihsel ve bilimsel çalışmalar bilim tarihi"),
    "T12429": (458, "Kemoterapiye bağlı organ toksisitesi kemoterapi"),
    "T13363": (457, "Yumuşak doku tümörleri katı tümörler"),
    # ---------- Astronomy and Astrophysics
    "T11803": (1775, "Süperiletken ve THz cihaz teknolojisi kuantum mühendisliği"),
    "T10787": (1755, "Yıldırım ve elektromanyetik olaylar"),
    "T12450": (995, "Radyo astronomi gözlemleri astronomik aygıtlar"),
    "T12836": (2563, "Astronomi tarihi ve gelişimi bilim tarihi"),
    "T10325": (998, "Astro ve gezegen bilimi gezegen bilimi"),
    "T10159": (1052, "İyonosfer ve manyetosfer dinamiği uzay bilimleri"),
    "T13080": (1543, "İleri diferansiyel geometri cebirsel ve diferansiyel geometri"),
    "T12788": (994, "Uzay bilimi ve dünya dışı yaşam astrobiyoloji"),
    "T10251": (999, "Güneş ve uzay plazma dinamiği güneş fiziği"),
    "T13175": (2563, "Tarihsel astronomi bilim tarihi"),
    "T12717": (1142, "Uzay araştırmaları ve düzenlemesi uzay hukuku"),
    # ---------- Pediatrics
    "T14495": (311, "Halk sağlığı ve beslenme halk sağlığı beslenmesi"),
    "T10209": (2172, "Küresel anne ve çocuk sağlığı ebelik"),
    "T12229": (391, "Farmakolojik etkiler ve toksisite toksikoloji"),
    "T12547": (386, "Farmasötik çalışmalar klinik eczacılık"),
    "T13091": (426, "İnsan sağlığı ve hastalık iç hastalıkları"),
    "T11389": (2172, "Anne ve fetal sağlık hizmetleri ebelik"),
    "T11292": (417, "Çocuklarda ağrı yönetimi ağrı"),
    "T12235": (2124, "Çocuk istismarı ve travma travma psikolojisi"),
    "T11633": (351, "Prenatal madde maruziyeti yenidoğan"),
    "T10978": (338, "Prenatal tarama ve tanı çocuk genetik hastalıkları"),
    "T11732": (510, "Yardımcı üreme teknikleri üreme"),
    "T11629": (351, "Doğum, gelişim ve sağlık yenidoğan"),
    "T11141": (340, "Çocukluk kanseri sağkalımı çocuk hematolojisi ve onkolojisi"),
    "T14437": (989, "Çocuk sağlığında etik ve hukuk tıp etiği"),
    "T11174": (347, "Çocuk ürolojisi ve nefrolojisi"),
    "T13847": (630, "Edebiyat analizi ve eleştirisi karşılaştırmalı edebiyat"),
    # ---------- Language and Linguistics
    "T12768": (579, "Dilbilim ve dil evrimi tarihsel dilbilim"),
    "T14021": (633, "Ortaçağ Avrupa edebiyatı ve tarihi ortaçağ edebiyatı"),
    "T12341": (604, "İspanyol dilbilimi ve dil çalışmaları"),
    "T14170": (564, "Klasik çalışmalar ve filoloji Latince ve klasik Yunan"),
    "T10034": (574, "Sözdizim, anlambilim ve dilsel varyasyon"),
    "T12881": (578, "Dilbilim ve terminoloji sözlükbilim ve anlambilim"),
    "T10021": (562, "İngilizce öğretimi ikinci dil olarak İngilizce"),
    "T14081": (581, "Dil eğitimi ve pedagojisi uygulamalı dilbilim"),
    "T13606": (578, "Umberto Eco ve göstergebilim anlambilim"),
    "T12353": (578, "Sözlükbilim ve dil çalışmaları"),
    "T13310": (565, "Altyazı ve görsel-işitsel medya çeviribilim"),
    "T10759": (565, "Çeviri çalışmaları ve pratikleri çeviribilim"),
    # ---------- Statistics and Probability
    "T13546": (1517, "Nüfus sayımı ve tahmini örnekleme teorisi"),
    "T10968": (1511, "İstatistiksel dağılım kestirimi istatistiksel teori"),
    "T10243": (1508, "İstatistiksel yöntemler ve Bayesçi çıkarım"),
    "T12056": (1515, "Markov zincirleri ve Monte Carlo olasılık teorisi"),
    "T12135": (149, "Bulanık sistemler ve optimizasyon bulanık hesaplama"),
    "T13797": (1504, "Tıpta olasılıksal istatistik biyoistatistik"),
    "T11716": (1542, "Rastgele matrisler cebir ve sayı teorisi"),
    "T12062": (1563, "Yaklaşım teorisi ve dizi uzayları"),
    "T13680": (1558, "Eğitim ve karmaşıklık araştırması kompleks sistemler"),
    "T11235": (1504, "Klinik araştırmalarda istatistiksel yöntemler biyoistatistik"),
    "T10845": (1508, "İleri nedensel çıkarım istatistiksel analiz"),
    "T13030": (1517, "Anket örnekleme ve kestirim"),
    "T14374": (1504, "Epidemiyolojide istatistiksel yöntemler biyoistatistik"),
    "T11875": (767, "İstatistik eğitimi matematik eğitimi"),
    "T11345": (767, "Matematiksel gelişimin bilişsel yönleri matematik eğitimi"),
    "T13720": (2675, "Benford yasası ve dolandırıcılık tespiti adli muhasebe"),
    # ---------- Developmental and Educational Psychology
    "T10636": (747, "Yenilikçi öğretim ve öğrenme yöntemleri öğretim kuramları"),
    "T10731": (749, "Eğitsel oyunlar ve oyunlaştırma öğretim teknolojileri"),
    "T11587": (566, "İkinci dil edinimi"),
    "T14485": (566, "Dil edinimi ve eğitimi"),
    "T11820": (2113, "Öğrenme stilleri ve bilişsel farklılıklar öğrenme psikolojisi"),
    "T13353": (2092, "Akış deneyimi öğrenme, motivasyon ve duygu"),
    "T13447": (716, "Eğitsel ve psikolojik değerlendirmeler ölçme teorileri"),
    "T10730": (808, "Dil gelişimi ve bozuklukları konuşma engelli eğitimi"),
    "T12993": (2162, "Gelişim ve eğitim psikolojisi eğitim psikolojisi"),
    "T10813": (2165, "Spor psikolojisi ve performans"),
    "T10103": (775, "Okuma ve okuryazarlık gelişimi Türkçe eğitimi"),
    "T11285": (807, "İşitme engeli ve iletişim işitme engelli eğitimi"),
    "T13600": (771, "Fen eğitimi ve algılar fen bilgisi eğitimi"),
    "T14085": (2123, "Öğrenci stresi ve baş etme stres"),
    "T11983": (2124, "Kimlik, bellek ve terapi travma psikolojisi"),
    "T12241": (2109, "Çocuklarda fiziksel ve motor gelişim bilişsel gelişim"),
    "T10656": (2113, "Çocuk ve hayvan öğrenme gelişimi öğrenme psikolojisi"),
}

ONAYLAR: list[str] = [
    "T13366", "T11954", "T10905", "T10468", "T12271", "T11225", "T10744",
    "T10095", "T11323", "T10039", "T10477", "T10463", "T11960", "T11445",
    "T10026", "T10406", "T11060", "T12068", "T12552", "T11184", "T13156",
    "T13122", "T14006", "T13912", "T13260", "T13538", "T12373", "T10383",
    "T13500", "T10136", "T13141", "T11871", "T10826",
    "T12887", "T14301",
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
        ", (24) doğrulama turu 17: Accounting / Renewable Energy / Building / Pathology / Astronomy / Pediatrics / Linguistics / Statistics / Developmental Psychology."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    mevcut["onaylananlar"] = sorted(onaylar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} düzeltme ({bos} zaten doğru, {atlanan} atlandı) | {onay_yeni} onay | toplam {len(kayitlar)+len(onaylar)}")


if __name__ == "__main__":
    main()
