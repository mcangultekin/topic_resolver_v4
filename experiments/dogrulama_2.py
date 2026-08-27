"""Doğrulama turu, 2. parti: Education, Plant Science, Ecology, Cardiology.

`Education` (137) yığılmanın en garip biçimini gösteriyordu: 25 konu
"Eğitimin Felsefi ve Sosyal Temelleri"nde, 23'ü "Öğretmen Eğitimi"nde
toplanmıştı ve içlerinde Kur'an tefsiri, Bakhtin çalışmaları ve Hollanda
kültür araştırmaları vardı. `Plant Science`de 35 konu tek bir "Bitki Gelişim
ve Üreme Biyolojisi" yaprağındaydı — tahıl, pamuk, muz, sera teknolojisi ve
yabancı ot kontrolü dahil; bunların çoğu Ziraat dalına ait.

Mevcut eşleşmesi doğru bulunanlar listeye alınmadı.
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
    # ---------- Education
    "T13064": (591, "Hollanda toplum ve kültür çalışmaları Avrupa dilleri ve kültürü"),
    "T12998": (783, "Eğitim ve İslami çalışmalar din eğitimi"),
    "T13646": (3107, "Kur'an tefsiri çalışmaları tefsir"),
    "T12966": (615, "Rus edebiyatı ve Bakhtin çalışmaları"),
    "T12160": (586, "Afrika kültür ve felsefe çalışmaları"),
    "T13351": (1290, "Eleştirel teori ve siyaset felsefesi siyasal teori"),
    "T13662": (2200, "Sağlıkta nitel araştırma epidemiyolojik yöntemler"),
    "T14205": (801, "Eğitim ve sanat bütünleşmesi güzel sanatlar eğitimi"),
    "T13464": (816, "Yükseköğretim ve sürdürülebilirlik yükseköğretim politikaları"),
    "T13368": (817, "Üniversite sorunları ve reformları yükseköğretim sistemleri"),
    "T13737": (755, "Eleştirel ve özgürleştirici pedagoji eğitimin felsefi temelleri"),
    "T13425": (829, "Kırsal ve etnik eğitim kapsayıcı eğitim"),
    "T10130": (767, "Matematik eğitimi"),
    "T10072": (771, "Fen eğitimi ve pedagojisi fen bilgisi eğitimi"),
    "T14376": (771, "Bilim ve eğitim araştırmaları fen bilgisi eğitimi"),
    "T12952": (731, "Okul liderliği ve öğretmen performansı eğitimde liderlik"),
    "T13131": (829, "İşbirlikli öğretim ve kapsayıcılık"),
    "T14033": (829, "Kırsal bağlamda eğitim kapsayıcı eğitim"),
    "T14287": (801, "Müzik eğitimi ve analizi güzel sanatlar eğitimi"),
    "T14508": (787, "Mesleki eğitim ve öğretim"),
    "T14007": (757, "Yerli ve yere dayalı eğitim çok kültürlü eğitim"),
    "T12345": (753, "Yetişkin ve sürekli eğitim"),
    "T13305": (759, "Öğretmenin mesleki gelişimi ve motivasyonu"),
    "T13853": (716, "Öğretmen eğitimi ve değerlendirme ölçme teorileri"),
    "T12590": (772, "STEM eğitimi"),
    "T13978": (791, "Yabancı dil öğretim yöntemleri sosyal ve beşeri bilimler eğitimi"),
    "T14037": (588, "Arapça eğitim çalışmaları Arap dili ve kültürü"),
    "T13161": (782, "İdeolojik ve politik eğitim sosyal bilgiler eğitimi"),
    "T12060": (828, "Çocuk gelişimi ve dijital teknoloji eğitim teknolojisi"),
    "T13084": (749, "COVID-19 döneminde eğitim öğretim teknolojileri"),
    "T14240": (749, "E-öğrenme ve COVID-19 öğretim teknolojileri"),
    "T13299": (727, "Eğitim liderliği ve yönetimi eğitim yönetimi"),
    "T13981": (826, "Şiddet, eğitim ve toplumsal cinsiyet"),
    "T14161": (795, "Sağlık ve eğitim çalışmaları sağlık bilimleri eğitimi"),
    "T13952": (828, "Bilgi teknolojisi ve öğrenme eğitim teknolojisi"),
    "T10589": (762, "Erken çocukluk eğitimi okul öncesi eğitim"),
    "T10267": (817, "Yükseköğretim araştırmaları yükseköğretim sistemleri"),
    "T11676": (734, "Ailenin eğitime katılımı aile danışmanlığı"),
    "T11779": (821, "Yükseköğretim ve istihdam edilebilirlik"),
    "T14207": (823, "Yükseköğretim uygulamaları lisans ve lisansüstü programlar"),
    "T13403": (817, "Latin Amerika'da yükseköğretim sistemleri"),
    "T13207": (736, "Gençlerde madde kullanımı ve okul devamı madde bağımlılığı danışmanlığı"),
    "T14060": (800, "Eğitim ve iletişim çalışmaları medya ve iletişim eğitimi"),
    "T14136": (786, "Eğitim ve askeri bütünleşme teknik ve mesleki eğitim"),
    "T10674": (827, "Okul seçimi ve performans eğitim politikası"),
    "T13701": (779, "Psikodilbilim ve davranış çalışmaları psikoloji eğitimi"),
    "T12880": (831, "Nitel araştırma yöntemleri öğrenme bilimleri"),
    "T14277": (832, "Sosyal beceriler ve eğitim öğretmen ve öğrenci refahı"),
    "T14421": (755, "Eğitim felsefeleri ve pedagojiler"),
    "T12070": (775, "Yazma ve el yazısı eğitimi Türkçe eğitimi"),
    "T14097": (769, "Kimya eğitimi ve araştırması"),
    "T13273": (818, "Yükseköğretimde bilgi yönetimi yükseköğretim yönetimi"),
    "T13594": (2283, "Sağlık hizmetlerinde yenilik uygulama bilimi ve değerlendirme"),
    "T13895": (731, "Eğitim liderliği ve yenilik eğitimde liderlik"),
    "T10959": (720, "Öğrenci değerlendirme ve geri bildirim sınıfiçi ölçme"),
    "T12204": (827, "Afrika'da eğitim ve siyaset eğitim politikası"),
    "T11835": (816, "Yükseköğretimde sürdürülebilirlik yükseköğretim politikaları"),
    "T11039": (742, "Öğretim uygulamalarının değerlendirilmesi program değerlendirme"),
    "T13117": (795, "Sağlık eğitimi ve geçerlilik sağlık bilimleri eğitimi"),
    "T12531": (754, "Değerler ve ahlak eğitimi"),
    "T13348": (754, "Pancasila değerleri eğitimi değerler eğitimi"),
    "T12474": (826, "Eğitimde disiplin ve eşitsizlik cinsiyet ve eğitim"),
    "T13774": (782, "Yurttaşlık eğitimi ve demokrasi sosyal bilgiler eğitimi"),
    "T13987": (796, "Çocuk gelişimi ve eğitimi"),
    "T14449": (754, "Eğitim ve karakter gelişimi değerler eğitimi"),
    "T13502": (922, "Toplum ve sürdürülebilir kalkınma"),
    "T14391": (224, "Çin'de orman, toprak ve bitki ekolojisi karasal ekoloji"),
    "T13936": (790, "Beden eğitimi ve jimnastik"),
    "T13872": (787, "Mesleki ve girişimcilik eğitimi"),
    "T13040": (826, "Toplumsal cinsiyet, eğitim ve kalkınma"),
    "T12616": (783, "Din eğitimi ve okullar"),
    "T12545": (757, "Küresel eğitim ve çokkültürlülük"),
    "T12591": (829, "Kapsayıcı eğitim ve çeşitlilik"),
    "T13063": (829, "Göçmen ve mülteci eğitimi kapsayıcı eğitim"),
    "T13884": (731, "Eğitim liderliği uygulamaları eğitimde liderlik"),
    "T13061": (775, "Okuryazarlık ve eğitim uygulamaları Türkçe eğitimi"),
    "T13844": (823, "Yükseköğretimde öğrenme uygulamaları"),
    "T14274": (787, "Eğitim ve mesleki öğretim mesleki eğitim"),
    "T11299": (744, "Problem ve proje temelli öğrenme öğrenme kuramları"),
    "T11806": (751, "Hizmet temelli öğrenme ve toplum katılımı okul dışı öğrenme"),
    "T14095": (2318, "Edebiyat, müzikoloji ve kültürel analiz müzikoloji ve etnomüzikoloji"),
    "T12978": (791, "Sosyal bilimlerde yenilikçi öğretim yöntemleri"),
    "T13789": (827, "Küresel eğitim sistemleri ve politikaları"),
    "T14075": (2121, "Psikodrama çalışmaları psikoterapi uygulama ve araştırma"),
    # ---------- Plant Science
    "T11796": (2911, "Bahçe ve bağcılık araştırmaları meyve yetiştirme"),
    "T12045": (3041, "Çeltik yetiştirme ve verim tahıllar"),
    "T13246": (3034, "Tarım ve ürün yönetimi agronomi"),
    "T13125": (2922, "Tarımsal zararlı yönetimi tarımda entomoloji"),
    "T12795": (2911, "Muz yetiştiriciliği meyve yetiştirme"),
    "T14009": (518, "Ekoloji ve koruma çalışmaları koruma ve biyolojik çeşitlilik"),
    "T11247": (3038, "Bitki besin alımı gübreler ve uygulaması"),
    "T12571": (3041, "Soya genetiği ve yetiştiriciliği tahıllar ve baklagiller"),
    "T12834": (2914, "Çiçekli bitki yetiştiriciliği sera bitkileri"),
    "T12605": (2911, "Üzümsü meyve genetiği meyve yetiştirme"),
    "T12431": (3037, "Şeker kamışı yetiştirme endüstri bitkileri"),
    "T10473": (3039, "Hasat sonrası kalite ve raf ömrü hasat sonrası teknolojiler"),
    "T10774": (2918, "Yabancı ot kontrolü ve herbisit herboloji"),
    "T12243": (3037, "Pamuk yetiştiriciliği endüstri bitkileri"),
    "T12855": (3041, "Yer fıstığı araştırmaları tahıllar ve baklagiller"),
    "T12093": (2914, "Sera teknolojisi ve iklim kontrolü"),
    "T11418": (3038, "Bitkide mikro besin etkileşimleri gübreler"),
    "T13008": (3045, "Tarımsal uygulamalar ve bitki genetiği tarımda bitki ıslahı"),
    "T11229": (3045, "Genetik ve bitki ıslahı"),
    "T12253": (3007, "Kentsel tarım ve sürdürülebilirlik tarım arazisi yönetimi"),
    "T12742": (3037, "Ayçiçeği ve aspir yetiştiriciliği endüstri bitkileri"),
    "T12344": (3033, "Tarımda silisyum etkileri agrokimyasallar"),
    "T14398": (3006, "Tarım ve sosyal konular çiftlik ve kırsal yönetim"),
    "T11979": (2913, "Sarımsak ve soğan çalışmaları sebze yetiştirme"),
    "T11066": (3040, "Organik gıda ve tarım organik tarım"),
    "T14521": (3046, "Tıbbi bitki araştırmaları tıbbi ve aromatik bitkiler"),
    "T12894": (2911, "Hurma palmiyesi araştırmaları meyve yetiştirme"),
    "T12721": (3046, "Moringa oleifera tıbbi ve aromatik bitkiler"),
    "T13218": (3037, "Susam ve sesamin endüstri bitkileri"),
    "T12944": (280, "Hayvan beslenmesi ve sağlığı hayvan diyeti ve beslenme"),
    "T13992": (2913, "Cynara cardunculus sebze yetiştirme"),
    "T10733": (3041, "Buğday ve arpa genetiği tahıllar"),
    "T11179": (2919, "Nematod yönetimi nematoloji"),
    "T10520": (2920, "Tarımda mikotoksinler pestisitler ve toksikoloji"),
    "T11065": (2922, "Böcek zararlı kontrolü tarımda entomoloji"),
    "T10875": (2920, "Pestisit maruziyeti ve toksisitesi"),
    "T12732": (3006, "Tarım ve çiftlik güvenliği çiftlik yönetimi"),
    "T13214": (2917, "Külleme mantar hastalıkları fitopatoloji"),
    "T12305": (3041, "Manyok araştırması ve siyanür tahıllar ve baklagiller"),
    "T13142": (3041, "GABA ve çeltik araştırması tahıllar"),
    "T12087": (379, "Doğal bileşik farmakolojisi farmakognozi"),
    "T12058": (3043, "Allelopati tarımda bitki biyokimyası"),
    "T12991": (202, "Fitaz ve uygulamaları enzimler"),
    "T12346": (379, "Tıbbi bitkilerin fitokimyası farmakognozi"),
    "T13422": (379, "Ficus türlerinin fitokimyası farmakognozi"),
    "T14195": (580, "Dilbilim ve kültür çalışmaları toplumsal dilbilim"),
    "T13934": (185, "Yerli bilgi sistemleri ve tarım etnobotanik"),
    "T10494": (303, "Bitki virüsü araştırmaları viroloji"),
    "T10434": (272, "Kromozomal ve genetik varyasyonlar sitogenetik"),
    "T12455": (518, "Akdeniz ve İber florası koruma ve biyolojik çeşitlilik"),
    "T10616": (3013, "Akıllı tarım ve yapay zeka tarımsal üretim simülasyonu"),
    "T11426": (178, "Genetiği değiştirilmiş organizmalar bitki biyoteknolojisi"),
    "T11470": (3036, "Baklagil azot fiksasyonu çayır-mera ve yem bitkileri"),
    "T13688": (2913, "Arpacık soğanı yetiştiriciliği sebze yetiştirme"),
    "T10451": (300, "Mikoriza mantarları ve bitki etkileşimleri mikrobiyal ekoloji"),
    "T11136": (202, "Enzim aracılı boya bozunumu enzimler"),
    "T12211": (179, "Alüminyum toksisitesi ve toleransı bitki fizyolojisi"),
    "T12665": (2959, "Bambu özellikleri ve uygulamaları ahşap işleme"),
    "T10869": (177, "Polisakkaritler ve bitki hücre duvarı bitki biyokimyası"),
    "T12161": (182, "Bitki yüzey özellikleri bitki morfolojisi ve anatomisi"),
    # ---------- Ecology
    "T10815": (302, "Parazit biyolojisi ve konak etkileşimleri parazitoloji"),
    "T10089": (291, "Kuş ekolojisi ve davranışı kuş bilimi"),
    "T14039": (518, "Ekoloji ve biyoçeşitlilik koruma ve biyolojik çeşitlilik"),
    "T10199": (519, "Yaban hayatı ekolojisi ve korunması yaban hayatı yönetimi"),
    "T11791": (300, "Mikrobiyal topluluk ekolojisi mikrobiyal ekoloji"),
    "T12097": (293, "Sucul omurgasız ekolojisi omurgasız biyolojisi"),
    "T11004": (293, "Kabuklu biyolojisi ve ekolojisi omurgasız biyolojisi"),
    "T11048": (303, "Bakteriyofajlar viroloji"),
    "T11913": (279, "Hayvan ekolojisi ve davranışı"),
    "T10659": (292, "Deniz hayvanları omurgalı biyolojisi"),
    "T10341": (221, "Mercan ve deniz ekosistemleri deniz ekolojisi"),
    "T11691": (277, "Orman böcek ekolojisi entomoloji"),
    "T11056": (290, "Fizyolojik ve biyokimyasal uyarlanmalar karşılaştırmalı fizyoloji"),
    "T11259": (3040, "Tarım sürdürülebilirliği organik tarım"),
    "T12180": (224, "Kutup araştırmaları ve ekolojisi karasal ekoloji"),
    "T12073": (231, "Ekolojide izotop analizi moleküler ekoloji"),
    "T13388": (519, "Mera ve yaban hayatı yönetimi"),
    "T12640": (231, "Biyoçeşitlilikte çevresel DNA moleküler ekoloji"),
    "T13490": (229, "Sucul ekosistemler ve biyoçeşitlilik tatlı su ekolojisi"),
    "T13485": (221, "Deniz ve kıyı ekosistemleri deniz ekolojisi"),
    "T14468": (3052, "Bitki ekolojisi ve toprak bilimi toprak bilimi ve ekolojisi"),
    "T10111": (3011, "Tarımda uzaktan algılama tarımsal mekansal analiz ve modelleme"),
    "T12091": (229, "Turbalık ve sulak alan ekolojisi tatlı su ekolojisi"),
    "T10577": (2859, "Hidroloji ve sediment taşınımı yüzey suyu hidrolojisi"),
    "T10779": (221, "Kıyı sulak alan ekosistem dinamiği deniz ekolojisi"),
    "T13909": (516, "Çevre kalitesi ve kirlilik çevresel değerlendirme ve izleme"),
    "T12644": (519, "Yaban hayatı-yol etkileşimleri yaban hayatı yönetimi"),
    "T14177": (517, "Su kaynakları ve yönetimi doğal kaynak yönetimi"),
    "T12703": (3037, "Palm yağı üretimi ve sürdürülebilirlik endüstri bitkileri"),
    # ---------- Cardiology
    "T11112": (303, "Viral enfeksiyonlar ve immünoloji viroloji"),
    "T11083": (2122, "Kalp sağlığı ve ruh sağlığı sağlık psikolojisi"),
    "T11021": (1685, "EKG izleme ve analizi biyomedikal enstrümantasyon"),
    "T11922": (2179, "Egzersizin kardiyovasküler etkileri egzersiz fizyolojisi"),
    "T11535": (458, "Kemoterapiye bağlı kardiyotoksisite kemoterapi"),
    "T11930": (418, "Kardiyak anestezi ve cerrahi sonuçlar anesteziyoloji"),
    "T10172": (327, "Kalp kapak hastalıkları ve tedavisi kalp ve damar cerrahisi"),
    "T10065": (412, "Atriyal fibrilasyon yönetimi kardiyoloji"),
    "T10598": (412, "Kalp pili ve defibrilasyon kardiyoloji"),
    "T10882": (412, "Kardiyomiyopati ve miyozin kardiyoloji"),
    "T10924": (412, "Kardiyovasküler sağlık ve hastalık önleme kardiyoloji"),
    "T12979": (474, "Kardiyovasküler hastalık ve adipozite metabolik tıp"),
    "T11064": (412, "Antiplatelet tedavi kardiyoloji"),
    "T12230": (509, "Gebelikte kardiyovasküler sorunlar kadın hastalıkları ve doğum"),
    "T11638": (412, "Kalp tümörleri ve trombüsleri kardiyoloji"),
    "T13522": (412, "Kardiyovasküler sağlık ve risk faktörleri kardiyoloji"),
    "T11001": (494, "Renin-anjiyotensin sistemi sistem fizyolojisi"),
    "T13430": (474, "Lipid metabolizması ve bozuklukları metabolik tıp"),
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

    mevcut["_aciklama"] = mevcut["_aciklama"].rstrip(".") + \
        ", (9) doğrulama turu 2: Education / Plant Science / Ecology / Cardiology."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} yeni düzeltme ({bos} zaten doğruymuş), toplam {len(kayitlar)}")


if __name__ == "__main__":
    main()
