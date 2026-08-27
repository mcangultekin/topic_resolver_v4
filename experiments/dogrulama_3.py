"""Doğrulama turu, 3. parti: Information Systems, Economics and Econometrics,
Clinical Psychology.

`Information Systems` altında 21 konu "Bilgi Sistemleri Geliştirme
Metodolojileri"nde toplanmıştı; içlerinde yazılım mühendisliği, veri
madenciliği, kriptografi ve eğitim teknolojisi vardı. `Economics and
Econometrics`te 44 konu tek bir "Ekonomik Modeller ve Öngörü" yaprağına
sıkışmıştı — Balkan çalışmaları, Asya maden yatakları jeokimyası ve Ayn Rand
incelemeleri dahil. Bunlar ekonometri değil; ilgili iktisat alt dallarına ya
da tamamen başka disiplinlere taşındı.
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
    # ---------- Information Systems
    "T13602": (128, "Eğitimde medya kullanımı eğitimde bilgi işleme"),
    "T14430": (823, "Yükseköğretim ve öğretim yöntemleri"),
    "T10260": (164, "Yazılım mühendisliği araştırması bilgisayar yazılımı"),
    "T10430": (169, "Yazılım mühendisliği teknikleri yazılım kalitesi ve süreçler"),
    "T10538": (140, "Veri madenciliği algoritmaları"),
    "T13270": (141, "QR kod uygulamaları veri modelleri ve dizinleme"),
    "T14025": (828, "Eğitim teknolojisi ve değerlendirme"),
    "T13373": (140, "Veri madenciliği ve makine öğrenmesi uygulamaları"),
    "T12016": (133, "Web veri madenciliği bilgi alma ve web arama"),
    "T13386": (759, "Eğitim yöntemleri ve öğretmen gelişimi"),
    "T13832": (157, "İleri karar verme teknikleri planlama ve karar verme"),
    "T14403": (827, "Eğitim sorunları ve yenilikleri eğitim politikası"),
    "T14435": (133, "Bilgi erişimi ve veri madenciliği"),
    "T11693": (115, "Kriptografi ve kalan aritmetiği"),
    "T13976": (89, "Web görünürlüğü ve enformetri"),
    "T12601": (143, "Web uygulamaları ve veri yönetimi veritabanı sistemleri"),
    "T14519": (828, "Eğitim ve öğrenme teknolojilerinde yenilikler"),
    "T13873": (828, "Eğitim yöntemleri ve teknolojisi"),
    "T14103": (818, "Eğitim yönetimi ve kalite yükseköğretim yönetimi"),
    "T13647": (135, "Yapay zeka ve büyük veri uygulamaları"),
    "T12863": (91, "Web ve kütüphane hizmetleri kütüphane çalışmaları"),
    "T11813": (85, "Kütüphane koleksiyon geliştirme bilgi kaynaklarının organizasyonu"),
    "T12395": (828, "Eğitimde yenilik ve teknoloji"),
    "T13565": (831, "Eğitim ve öğrenme müdahaleleri öğrenme bilimleri"),
    "T12408": (827, "Eğitimde yenilik ve sorunlar eğitim politikası"),
    "T11370": (749, "Eğitimde mobil öğrenme öğretim teknolojileri"),
    "T10203": (138, "Tavsiye sistemleri"),
    "T13194": (92, "Gelişmekte olan topluluklarda BİT sosyal ve topluluk bilişimi"),
    "T12799": (164, "Mobil ve web uygulamaları bilgisayar yazılımı"),
    "T14216": (749, "Çoklu ortam öğrenme sistemleri öğretim teknolojileri"),
    "T14484": (144, "Teknoloji ve veri analizi"),
    "T10286": (82, "Bilgi erişimi ve arama davranışı"),
    "T11800": (116, "Kullanıcı kimlik doğrulama ve güvenlik sistemleri"),
    "T14516": (791, "İngilizce öğrenme ve öğretme sosyal ve beşeri bilimler eğitimi"),
    "T13166": (91, "Bilgi bilimi ve kütüphaneler kütüphane çalışmaları"),
    "T14345": (852, "Bilimsel araştırma ve felsefi sorgulama iktisat metodolojisi"),
    "T12519": (110, "Siber suç ve kolluk adli bilişim"),
    "T12034": (113, "Dijital ve siber adli inceleme dijital adli tıp"),
    "T13673": (91, "Kütüphane bilimi ve bilgi kütüphane çalışmaları"),
    "T13081": (128, "Dijital eğitim ve toplum eğitimde bilgi işleme"),
    "T14307": (983, "Biyoetik ve insan hakları"),
    "T14029": (610, "Thoreau ve Amerikan edebiyatı"),
    "T14409": (827, "Eğitim sistemleri ve politikaları"),
    "T13913": (828, "Eğitimde blok zinciri eğitim teknolojisi"),
    "T14498": (828, "Öğrenmede eğitim teknolojisi"),
    "T12338": (93, "Eğitimde dijital okuryazarlık bilgi okuryazarlığı"),
    "T14414": (828, "Eğitimde yapay zeka eğitim teknolojisi"),
    "T14496": (828, "Eğitim teknolojisi ve e-öğrenme"),
    "T10270": (111, "Blok zinciri güvenliği bilgi güvenliği ve kriptoloji"),
    "T10734": (116, "Bilgi ve siber güvenlik sistem ve ağ güvenliği"),
    "T11644": (116, "Spam ve oltalama tespiti sistem ve ağ güvenliği"),
    "T11614": (112, "Bulut veri güvenliği bulut bilişim güvenliği"),
    "T13999": (117, "Dijital haklar yönetimi veri güvenliği ve korunması"),
    "T12479": (119, "Web uygulama güvenlik açıkları yazılım güvenliği"),
    "T11937": (87, "Araştırma verisi yönetimi dijital küratörlük ve koruma"),
    "T10679": (170, "Servis odaklı mimari yazılım mimarisi"),
    "T14330": (91, "Kütüphane bilimi ve bilgi sistemleri"),
    "T13608": (124, "Bilim ve mühendislikte hesaplama teknikleri"),
    "T13482": (792, "Mühendislik eğitimi ve teknolojisi"),
    "T10101": (30, "Bulut bilişim ve kaynak yönetimi"),
    "T14347": (135, "Büyük veri ve dijital ekonomi"),
    "T13867": (861, "Ekonomik büyüme ve kalkınma büyüme"),
    "T14215": (1863, "Kimya ve çevre mühendisliği araştırması kimya mühendisliği tasarımı"),
    "T13016": (828, "Yenilikçi eğitim teknolojileri"),
    "T14071": (2279, "COVID-19 sürecinde sağlık hizmetleri sağlık yönetimi"),
    "T14387": (1716, "Çevre mühendisliği ve kültür çalışmaları sürdürülebilir çevre"),
    "T13038": (39, "Nesnelerin interneti ve yapay zeka siberfizik sistemler"),
    "T14042": (116, "Teknoloji ve güvenlik sistemleri"),
    "T12943": (126, "COVID-19 dijital temas takibi sağlıkta bilgi işleme"),
    "T13964": (828, "Eğitim teknolojisi ve optimizasyon"),
    "T13932": (909, "Eğitim, teknoloji ve ekonomi eğitim ekonomisi"),
    "T14174": (157, "Yapay zeka ve karar destek sistemleri"),
    "T13676": (828, "Eğitim ve teknoloji araştırması"),
    # ---------- Economics and Econometrics
    "T10391": (919, "Sağlık politikası ve yönetimi sağlık ekonomisi"),
    "T13255": (896, "İşletme, yenilik ve ekonomi sanayi ekonomisi"),
    "T11770": (867, "Maliye politikası ve ekonomik büyüme"),
    "T12137": (889, "Ekonomik teoriler ve modeller iktisat teorisi"),
    "T10632": (891, "Konut piyasası ve ekonomisi kent ekonomisi"),
    "T14008": (902, "Balkan ve Doğu Avrupa çalışmaları bölgesel iktisat"),
    "T10785": (854, "Ekonomi teorisi ve kurumlar kurumsal iktisat teorisi"),
    "T12394": (921, "Sigorta ve finansal risk yönetimi sigorta ekonomisi"),
    "T12446": (867, "Ekonomik büyüme ve maliye politikaları"),
    "T10471": (882, "İklim değişikliği politikası ve ekonomisi çevre ekonomisi"),
    "T10393": (861, "Ekonomik büyüme ve verimlilik büyüme"),
    "T11059": (870, "Piyasa dinamiği ve oynaklık sermaye piyasaları"),
    "T11762": (887, "Hukuk, ekonomi ve yargı sistemleri hukuk ve iktisat"),
    "T11792": (919, "İlaç ekonomisi ve politikası sağlık ekonomisi"),
    "T14404": (900, "Avrupa sosyoekonomik ve siyasi çalışmaları Avrupa Birliği ekonomisi"),
    "T11621": (894, "Maliye politikaları ve politik ekonomi"),
    "T12722": (896, "Yenilik politikası ve Ar-Ge sanayi ekonomisi"),
    "T13389": (902, "Alman ekonomik analizi bölgesel iktisat"),
    "T13042": (913, "Ekonomik ve mali çalışmalar kamu ekonomisi"),
    "T11898": (923, "Tarım ve gıda piyasaları ekonomisi tarım ekonomisi"),
    "T13278": (896, "Ekonomik ve işletme geliştirme stratejileri sanayi ekonomisi"),
    "T13547": (896, "Ekonomik ve endüstriyel kalkınma sanayi ekonomisi"),
    "T11014": (880, "Bölgesel ekonomi ve mekansal analiz"),
    "T14094": (2459, "İtalya: iktisat tarihi Avrupa iktisat tarihi"),
    "T13472": (2434, "Brezilya tarihi ve dış politikası çağdaş Amerika tarihi"),
    "T14231": (902, "Yeni Zelanda ekonomik ve sosyal çalışmaları bölgesel iktisat"),
    "T13138": (1107, "Hukuki ve anayasal çalışmalar anayasa hukuku"),
    "T13411": (881, "İşgücü piyasası ve eğitim çalışma ekonomisi"),
    "T14424": (889, "Ekonomik analiz ve politika iktisat teorisi"),
    "T13442": (2884, "Asya maden yatakları jeokimyası"),
    "T14213": (1297, "Küresel siyaset ve ekonomi uluslararası siyaset"),
    "T13949": (904, "Kuşak ve Yol Girişimi dış ticaret"),
    "T13825": (894, "Ekonomi politikaları ve etkileri politik ekonomi"),
    "T13237": (922, "Sosyoekonomik kalkınma ve sürdürülebilirlik"),
    "T14223": (630, "Ayn Rand ve Brontë çalışmaları karşılaştırmalı edebiyat"),
    "T14066": (880, "Ekonomik kalkınma ve bölgesel rekabetçilik bölgesel ekonomi"),
    "T14467": (1269, "Kamu yönetimi, BİT ve politika geliştirme kamu yönetimi"),
    "T13387": (827, "Siyaset, ekonomi ve eğitim politikası"),
    "T10804": (919, "Sağlık sistemleri ve ekonomik değerlendirme sağlık ekonomisi"),
    "T11674": (2187, "Spor analitiği ve performans spor faaliyetleri yönetimi"),
    "T10438": (882, "Enerji, çevre ve ekonomik büyüme çevre ekonomisi"),
    "T11711": (877, "COVID-19 pandemisinin etkileri afet ekonomisi"),
    "T10208": (881, "İşgücü piyasası dinamiği ve ücret eşitsizliği çalışma ekonomisi"),
    "T10841": (882, "Ekonomik ve çevresel değerleme çevre ekonomisi"),
    "T14334": (2195, "HIV/AIDS etkisi ve müdahaleler başlıca küresel hastalık yükleri"),
    "T11043": (896, "Birleşme ve rekabet analizi sanayi ekonomisi"),
    "T12851": (896, "Firma yeniliği ve büyümesi sanayi ekonomisi"),
    "T12825": (1287, "Savunma ve askeri politika çalışmaları savunma çalışmaları"),
    "T11911": (840, "Mekansal ve panel veri analizi"),
    "T13588": (880, "Bölgesel dayanıklılık ve kalkınma bölgesel ekonomi"),
    "T14294": (2708, "Dürtüsel satın alma ve teknoloji etkisi tüketici davranışı"),
    "T13399": (863, "İşsizlik ve ekonomik büyüme istihdam"),
    "T10605": (2460, "Tarihsel ekonomik ve sosyal çalışmalar dünya iktisat tarihi"),
    "T13894": (876, "Hindistan ekonomik ve sosyal kalkınması gelişme ekonomisi"),
    "T10991": (893, "Oyun teorisi ve oylama sistemleri"),
    "T12052": (902, "Polonya sosyoekonomik kalkınması bölgesel iktisat"),
    "T13007": (901, "Ekonomik yaptırımlar uluslararası iktisadi kuruluşlar"),
    "T14503": (901, "Küreselleşme ve ekonomi politikaları uluslararası iktisadi kuruluşlar"),
    "T13961": (885, "Kaynak ve koruma sosyoekonomisi doğal kaynaklar ekonomisi"),
    "T10758": (2378, "Sinema ve medya çalışmaları"),
    "T12641": (2459, "İspanya'nın tarihsel ve sosyoekonomik çalışmaları Avrupa iktisat tarihi"),
    "T11270": (1558, "Karmaşık sistemler ve zaman serisi analizi matematikte kompleks sistemler"),
    "T14051": (880, "Bölgesel ekonomik ve mekansal analiz"),
    "T13407": (880, "Bölgesel kalkınma ve yönetim bölgesel ekonomi"),
    "T11257": (916, "Vergilendirme ve uyum kamu ekonomisi - vergilendirme"),
    "T10987": (886, "Mikrofinans ve finansal kapsayıcılık finansal ekonomi"),
    "T14230": (896, "Meslek lisanslama düzenlemesi sanayi ekonomisi"),
    # ---------- Clinical Psychology
    "T11132": (2105, "Psikanaliz ve psikopatoloji araştırmaları"),
    "T10263": (2147, "Yeme bozuklukları ve davranışları"),
    "T10376": (2119, "İntihar ve kendine zarar verme klinik psikoloji"),
    "T12844": (2119, "Psikoloji ve ruh sağlığı klinik psikoloji"),
    "T13944": (2271, "Psikiyatrik bakım ve ruh sağlığı hizmetleri"),
    "T13118": (2119, "Psikolojik tedaviler ve bozukluklar klinik psikoloji"),
    "T13143": (2161, "Çocuk terapisi ve gelişimi"),
    "T12245": (2127, "Danışmanlık, terapi ve aile dinamiği aile psikolojisi"),
    "T10565": (2160, "Psikopati ve adli psikiyatri adli psikoloji"),
    "T11093": (2135, "Kişilik bozuklukları kişilik ve bireysel farklılıklar"),
    "T12666": (2576, "Tarihsel psikiyatri ve tıp uygulamaları tıp tarihi"),
    "T12335": (2110, "Cinsellik, davranış ve teknoloji cinsel gelişim"),
    "T11040": (2135, "Kişilik özellikleri ve psikoloji"),
    "T11678": (2283, "Sağlıkta karar verme ve kısıtlamalar uygulama bilimi"),
    "T12663": (2129, "Beden imgesi ve dismorfi benlik"),
    "T12553": (2103, "Psikedelikler ve ilaç çalışmaları psikofarmakoloji"),
    "T13419": (2112, "Ego gelişimi ve eğitim uygulamaları kişilik gelişimi"),
    "T12889": (2105, "Psikanaliz, felsefe ve siyaset psikopatoloji"),
    "T13272": (2151, "Psikolojik tedavi ve değerlendirmeler klasik test kuramları"),
    "T13782": (2121, "Psikoterapide transaksiyonel analiz"),
    "T10182": (2161, "Çocuk ve ergen psikososyal gelişimi"),
    "T14313": (2122, "Sağlık ve iyi oluş çalışmaları sağlık psikolojisi"),
    "T10168": (2122, "COVID-19 ve ruh sağlığı sağlık psikolojisi"),
    "T11761": (2124, "Dayanıklılık ve ruh sağlığı travma psikolojisi"),
    "T11632": (2127, "Aile ve engellilik desteği aile psikolojisi"),
    "T12258": (2135, "Mükemmeliyetçilik ve erteleme kişilik ve bireysel farklılıklar"),
    "T12980": (2127, "Ruhsal hastalıkta aile bakımı aile psikolojisi"),
    "T14434": (2333, "Tarihsel ve modern tiyatro çalışmaları"),
    "T11123": (2119, "Obsesif-kompulsif spektrum bozuklukları klinik psikoloji"),
    "T11705": (2145, "Kumar davranışı ve tedavisi madde bağımlılığı"),
    "T12684": (808, "Kekemelik araştırması ve tedavisi konuşma engelli eğitimi"),
    "T13262": (638, "Göstergebilim ve kültürel yorum stilistik ve metinsel analiz"),
    "T11388": (2146, "Yas ve keder ölümbilim"),
    "T10762": (2124, "Göç, sağlık ve travma travma psikolojisi"),
    "T10426": (2124, "Çocuk istismarı ve travma"),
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

    mevcut["_aciklama"] = mevcut["_aciklama"].rstrip(".") + \
        ", (10) doğrulama turu 3: Information Systems / Economics and Econometrics / Clinical Psychology."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} yeni düzeltme ({bos} zaten doğruymuş), toplam {len(kayitlar)}")


if __name__ == "__main__":
    main()
