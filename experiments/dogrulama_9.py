"""Doğrulama turu, 9. parti: Oncology, Immunology, Cognitive Neuroscience,
Cultural Studies, Gender Studies, Hematology, Complementary and alternative
medicine, General Agricultural and Biological Sciences, Health/Toxicology,
Signal Processing, Oceanography, Linguistics and Language.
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
    # ---------- Oncology
    "T10231": (423, "Pankreas ve karaciğer onkolojisi gastroenteroloji"),
    "T10158": (407, "Kanser immünoterapisi tümör immünolojisi"),
    "T10178": (2278, "Kanser sağkalımı ve bakımı sağlık ve toplum hizmetleri"),
    "T10335": (322, "Kolorektal kanser cerrahisi gastroenteroloji cerrahisi"),
    "T11221": (422, "Kemik sağlığı ve tedavileri endokrinoloji"),
    "T11491": (483, "CAR-T hücre tedavisi gen ve moleküler tedavi"),
    "T11914": (459, "PARP inhibisyonu moleküler hedefler"),
    "T14326": (433, "Kulak ve baş tümörleri kulak burun boğaz"),
    "T10163": (1456, "Metal kompleks sentezi biyoinorganik kimya"),
    "T12505": (202, "Peptidaz inhibisyonu enzimler"),
    "T10570": (385, "İlaç taşınımı ve direnç mekanizmaları ilaç dağıtım teknolojileri"),
    "T10755": (459, "HER2/EGFR kanser araştırmaları moleküler hedefler"),
    "T11067": (322, "Kolorektal kanser tedavileri gastroenteroloji cerrahisi"),
    "T11827": (504, "Polyomavirüs ve ilgili hastalıklar tıbbi viroloji"),
    "T11532": (402, "Kemokin reseptörleri hücresel immünoloji"),
    "T12758": (3046, "Safran bitkisi tıbbi ve aromatik bitkiler"),
    "T10392": (421, "Kutanöz melanom dermatoloji"),
    "T10552": (455, "Kolorektal kanser taraması kanser tanısı"),
    "T10556": (2195, "Küresel kanser insidansı ve taraması hastalık yükleri"),
    "T11355": (429, "Hastalık prognozunda inflamatuvar biyobelirteçler klinik kimya"),
    "T11469": (411, "Lenfatik sistem ve hastalıkları hematoloji"),
    "T12334": (425, "Akciğer kanseri araştırmaları göğüs hastalıkları"),
    "T10685": (504, "Virüs ilişkili kanserler tıbbi viroloji"),
    "T11503": (402, "Sitokin sinyal yolakları hücresel immünoloji"),
    "T12172": (411, "Nötropeni ve kanser enfeksiyonları hematoloji"),
    "T12278": (457, "Vasküler tümörler katı tümörler"),
    # ---------- Immunology
    "T10506": (2984, "Su ürünlerinde hastalık yönetimi balık hastalıkları"),
    "T12477": (391, "Toksin mekanizmaları toksikoloji"),
    "T11403": (293, "Omurgasız bağışıklık yanıtı omurgasız biyolojisi"),
    "T12255": (380, "Biyobenzerler ve biyoanalitik yöntemler farmasötik biyoteknoloji"),
    "T14072": (391, "İmmünotoksikoloji toksikoloji"),
    "T14245": (429, "Hastalık mekanizmalarında biyobelirteçler klinik kimya"),
    "T10469": (421, "Psoriazis dermatoloji"),
    "T12159": (504, "T hücresi ve retrovirüs çalışmaları tıbbi viroloji"),
    "T12387": (216, "Galektinler ve kanser biyolojisi"),
    "T11510": (507, "Üreme sistemi ve gebelik fetal gelişim ve tıp"),
    "T12955": (412, "Ateroskleroz ve kardiyovasküler hastalıklar kardiyoloji"),
    "T11725": (406, "İmmün yetmezlik ve otoimmün bozukluklar otoimmünite"),
    # ---------- Cognitive Neuroscience
    "T10429": (466, "EEG ve beyin-bilgisayar arayüzleri hesaplamalı sinirbilim"),
    "T10106": (2161, "Otizm spektrum bozukluğu çocuk ve ergen gelişimi"),
    "T10581": (466, "Nöral dinamikler ve beyin işlevi hesaplamalı sinirbilim"),
    "T10465": (2093, "Dilin nörobiyolojisi ve iki dillilik psikodilbilim"),
    "T10982": (2184, "Motor kontrol ve uyarlama"),
    "T12621": (468, "Hemisferik asimetri merkezi sinir sistemi"),
    "T12608": (2118, "Mekansal ihmal klinik nöropsikoloji"),
    "T13397": (2119, "Halüsinasyonlar klinik psikoloji"),
    "T14411": (795, "Sinirbilim lisans eğitimi sağlık bilimleri eğitimi"),
    "T10042": (2100, "Nöral ve davranışsal psikoloji davranışsal sinirbilim"),
    "T13106": (831, "Sinirbilim, eğitim ve bilişsel işlev öğrenme bilimleri"),
    "T12035": (417, "Ağrı yönetimi ve plasebo etkisi"),
    "T12520": (2094, "Ahlaki ve duygusal yargı psikolojisi sosyal biliş"),
    "T10918": (2090, "Bellek süreçleri hafıza ve dikkat"),
    "T11883": (2087, "Bedenlenmiş ve genişlemiş biliş"),
    "T11953": (983, "Nöroetik ve insan geliştirme biyoetik"),
    "T10427": (2089, "Görsel algı ve işleme mekanizmaları"),
    "T10283": (433, "İşitme kaybı ve rehabilitasyonu kulak burun boğaz"),
    "T10788": (2313, "Sinirbilim ve müzik algısı müzik algısı"),
    "T11094": (2089, "Yüz tanıma ve algı görsel algı"),
    "T12650": (941, "Estetik algı ve analiz estetik"),
    "T14394": (831, "Bilişsel bilim ve eğitim araştırması öğrenme bilimleri"),
    "T11997": (945, "Özgür irade ve faillik insan felsefesi"),
    "T13219": (2090, "Zihin gezinmesi ve dikkat hafıza ve dikkat"),
    "T10985": (470, "Uyku ve uyanıklık otonom sinir sistemi"),
    "T10448": (2090, "Bellek ve nöral mekanizmalar hafıza ve dikkat"),
    # ---------- Cultural Studies
    "T12670": (1176, "Kentleşme, peyzaj ve turizm rekreasyon ve turizm coğrafyası"),
    "T13327": (2318, "Sanat, kültür ve müzik çalışmaları müzikoloji"),
    "T13595": (2469, "Arkeoloji ve kültürel miras kültürel miras çalışmaları"),
    "T14489": (591, "Bask dili ve kültürü Avrupa dilleri"),
    "T12711": (757, "Göç ve kültürlerarası eğitim çok kültürlü eğitim"),
    "T14004": (2469, "Tarih ve kültürel miras"),
    "T14022": (3093, "Endonezya'da kültürel ve dini pratikler dini gelenek çalışmaları"),
    "T12861": (1366, "Göç, eğitim ve yerli sosyal dinamikleri göç ve çokkültürlülük"),
    "T13266": (1330, "Latin Amerika'da yerli halk çalışmaları"),
    "T14251": (757, "Çok kültürlü eğitim ve yerel bilgelik"),
    "T13303": (1374, "Asya kültürü ve medya çalışmaları kültür sosyolojisi"),
    "T14159": (577, "Söylem analizi ve kültürel iletişim söylem dilbilimi"),
    "T13134": (611, "Latin Amerika edebiyatı çalışmaları"),
    "T10738": (942, "Posthümanist etik ve aktivizm etik"),
    "T13421": (2364, "Çağdaş sanat, eğitim ve eleştiri sanat eleştirisi"),
    "T13229": (634, "Gotik edebiyat ve medya analizi popüler ve tür edebiyatı"),
    "T13461": (615, "Vladimir Nabokov çalışmaları Rus edebiyatı"),
    "T11198": (2436, "Japon tarihi ve kültürü çağdaş Asya tarihi"),
    "T12242": (611, "Latin Amerika ve Latino çalışmaları"),
    "T13222": (2434, "Karayipler tarihi ve siyaseti çağdaş Amerika tarihi"),
    "T12864": (2105, "Psikanaliz ve toplumsal eleştiri psikopatoloji"),
    "T13868": (586, "Afro-Latin Amerika çalışmaları Afrika dilleri ve kültürü"),
    "T12323": (2434, "Asyalı Amerikalı ve Pasifik tarihleri"),
    "T12036": (2434, "Arjantin tarihsel çalışmaları"),
    "T12437": (2438, "Balkanlar: tarih, siyaset, toplum çağdaş Balkan tarihi"),
    "T14190": (2435, "Askeri tarih ve toplumsal perspektifler çağdaş askeri tarih"),
    "T12090": (579, "Dil ve kültürel evrim tarihsel ve karşılaştırmalı dilbilim"),
    "T13448": (757, "Yerli kültürler ve sosyo-eğitim çok kültürlü eğitim"),
    # ---------- Gender Studies
    "T10942": (1390, "Spor, toplumsal cinsiyet ve toplum spor sosyolojisi"),
    "T11544": (881, "Toplumsal cinsiyet, emek ve aile çalışma ekonomisi"),
    "T12728": (1383, "Demografik eğilimler ve cinsiyet tercihi sosyal demografi"),
    "T11906": (826, "Toplumsal cinsiyet, cinsellik ve eğitim"),
    "T12908": (2704, "Medya, toplumsal cinsiyet ve reklam"),
    "T11863": (1427, "Toplumsal cinsiyet, güvenlik ve çatışma güvenlik çalışmaları"),
    "T11548": (1246, "Cinsel saldırı ve mağduriyet kriminolojide kurbanlar"),
    "T12515": (826, "Eğitimde toplumsal cinsiyet ve teknoloji"),
    "T13989": (881, "İşgücü piyasası ve göç çalışma ekonomisi"),
    "T14361": (2652, "Kurumsal sosyal sorumluluk açıklaması"),
    "T13173": (580, "Dilde toplumsal cinsiyet çalışmaları toplumsal dilbilim"),
    "T11888": (1404, "Cinsiyet rolleri ve kimlik erkek çalışmaları"),
    "T10843": (2282, "Tıpta çeşitlilik ve kariyer tıp eğitimi"),
    # ---------- Hematology
    "T11616": (406, "Otoimmün ve inflamatuvar bozukluklar otoimmünite"),
    # ---------- Complementary and alternative medicine
    "T12298": (379, "Fitokimyasallar ve tıbbi bitkiler farmakognozi"),
    "T12891": (379, "Tıbbi bitkiler ve nöroproteksiyon farmakognozi"),
    "T12846": (379, "Ginkgo biloba uygulamaları farmakognozi"),
    "T13776": (379, "Fitokimyasal ve farmakolojik çalışmalar"),
    "T13792": (3046, "Morinda citrifolia tıbbi ve aromatik bitkiler"),
    "T12750": (379, "Nigella sativa farmakolojik uygulamaları"),
    "T13026": (1479, "Hastalık tedavisinde doğal bileşikler doğal ürün kimyası"),
    "T14478": (2911, "Papaya araştırmaları meyve yetiştirme"),
    "T13281": (379, "Andrografolid araştırmaları farmakognozi"),
    "T13846": (379, "Mangiferin ve mango ekstraktları farmakognozi"),
    "T11209": (2179, "Kardiyovasküler ve egzersiz fizyolojisi"),
    # ---------- General Agricultural and Biological Sciences
    "T12033": (923, "Tarım ekonomisi ve politikası"),
    "T13508": (923, "Tarım ekonomisi ve uygulamaları"),
    "T13838": (3052, "Bitki ve toprak bilimleri toprak bilimi ve ekolojisi"),
    "T12098": (1173, "Kırsal kalkınma ve sürdürülebilirlik kırsal coğrafya"),
    "T10367": (3034, "Tarımsal yenilikler ve uygulamalar agronomi"),
    "T11862": (3007, "Tarım, arazi kullanımı ve kırsal kalkınma"),
    "T13010": (923, "Tarım ve tarımsal sanayi çalışmaları tarım ekonomisi"),
    "T13240": (922, "Biyoekonomi ve sürdürülebilir kalkınma"),
    "T13478": (3006, "Tarımsal kalkınma ve yönetim çiftlik yönetimi"),
    "T13468": (771, "Eğitim araştırması ve fen öğretimi fen bilgisi eğitimi"),
    "T13630": (923, "Ukrayna tarım pazarı analizi tarım ekonomisi"),
    "T13678": (3034, "Tarımsal araştırma ve uygulamalar agronomi"),
    "T13054": (2679, "Tarımsal ve mali denetim muhasebe ve denetim"),
    "T14269": (2930, "Gıda güvencesi ve sosyoekonomik dinamikler"),
    "T13011": (1173, "Latin Amerika kırsal kalkınması"),
    "T14505": (1479, "Doğal ürünler ve uygulamaları doğal ürün kimyası"),
    "T14405": (2986, "Balıkçılık ve su ürünleri yetiştiriciliği balıkçılık yönetimi"),
    "T13288": (2604, "Bankacılık ve kriz yönetimi bankacılık"),
    # ---------- Health, Toxicology and Mutagenesis
    "T10122": (531, "Toksik organik kirleticilerin etkisi ekotoksikoloji"),
    "T10447": (531, "Çevresel toksikoloji ve ekotoksikoloji"),
    "T10819": (531, "Cıva etkisi ve azaltımı ekotoksikoloji"),
    "T10790": (531, "Ağır metal maruziyeti ve toksisitesi"),
    "T10686": (531, "Endokrin bozucu kimyasalların riskleri"),
    "T11972": (531, "Krom etkileri ve biyoremediasyon ekotoksikoloji"),
    "T10190": (2823, "Hava kalitesi ve sağlık etkileri hava kirliliği süreçleri"),
    "T10692": (1170, "Kentsel yeşil alan ve sağlık ekoloji ve sürdürülebilirlik"),
    "T11002": (2219, "İç ortam hava kalitesi çevre sağlığı"),
    "T11244": (539, "İklim değişikliği ve sağlık etkileri insan adaptasyonu"),
    "T14169": (2219, "Halk sağlığı ve çevre sorunları çevre sağlığı"),
    "T11493": (1872, "Su arıtma ve dezenfeksiyon su arıtma süreçleri"),
    # ---------- Signal Processing
    "T10860": (152, "Konuşma ve ses işleme konuşma tanıma"),
    "T11106": (142, "Veri yönetimi ve algoritmalar veri mühendisliği"),
    "T11309": (25, "Müzik ve ses işleme ses işleme"),
    "T11241": (119, "İleri kötücül yazılım tespiti yazılım güvenliği"),
    "T11447": (1800, "Kör kaynak ayırma sinyal işleme"),
    "T10828": (1691, "Biyometrik tanımlama ve güvenlik biyometri"),
    "T12205": (1522, "Zaman serisi analizi ve tahmini"),
    "T11034": (1800, "Sayısal filtre tasarımı sinyal işleme"),
    "T10931": (1800, "Geliş açısı kestirimi sinyal işleme"),
    "T10741": (24, "Video kodlama ve sıkıştırma resim ve video kodlama"),
    # ---------- Oceanography
    "T10255": (2904, "Oşinografik ve atmosferik süreçler fiziksel oşinografi"),
    "T10765": (221, "Deniz biyolojisi ve ekolojisi deniz ekolojisi"),
    "T10032": (221, "Deniz ve kıyı ekosistemleri"),
    "T14047": (221, "Deniz ve çevre çalışmaları"),
    "T10643": (176, "Deniz ve kıyı bitki biyolojisi algoloji"),
    "T11698": (1909, "Sualtı akustiği akustik ve gürültü kontrolü"),
    "T11061": (2904, "Okyanus dalgaları ve uzaktan algılama fiziksel oşinografi"),
    "T12806": (2905, "Okyanus asitlenmesi kimyasal oşinografi"),
    "T11405": (2874, "Jeofizik ve gravite ölçümleri"),
    # ---------- Linguistics and Language
    "T10265": (581, "Çok dilli eğitim ve politika uygulamalı dilbilim"),
    "T12658": (580, "Dil ve kültür toplumsal dilbilim"),
    "T13152": (598, "Fransızca öğrenme yöntemleri Fransız dili"),
    "T11640": (574, "Dilsel varyasyon ve biçimbilim dilsel yapılar"),
    "T13727": (580, "Dilbilimsel ve sosyokültürel çalışmalar"),
    "T13814": (577, "Kültürel ve siyasal söylem analizi söylem dilbilimi"),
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

    mevcut["_aciklama"] = mevcut["_aciklama"].rstrip(".") + \
        ", (16) doğrulama turu 9: Oncology / Immunology / Cognitive Neuroscience / Cultural Studies / Gender Studies ve 7 küçük subfield."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} yeni düzeltme ({bos} zaten doğruymuş), toplam {len(kayitlar)}")


if __name__ == "__main__":
    main()
