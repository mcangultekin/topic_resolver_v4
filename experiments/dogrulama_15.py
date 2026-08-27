"""Doğrulama turu, 15. parti: Social Psychology, General Health Professions,
Genetics, History, Plant Science (kalan), Organizational Behavior and HRM.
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
    # ---------- Social Psychology
    "T12753": (2121, "Psikoloji, koçluk ve terapi psikoterapi uygulama"),
    "T12006": (2029, "Ergonomi ve kas-iskelet bozuklukları"),
    "T12256": (2034, "Tesis ve işyeri yönetimi imalat yönetimi"),
    "T11756": (735, "Mentorluk ve akademik gelişim kariyer danışmanlığı"),
    "T13829": (1378, "Polonya'da sağlık ve çalışma sağlık sosyolojisi"),
    "T11295": (2120, "Danışmanlık pratikleri psikolojik danışmanlık"),
    "T14045": (2181, "Sağlık, eğitim ve beden kültürü fiziksel aktivite"),
    "T12175": (2141, "Sosyal temsiller ve kimlik sosyal psikoloji"),
    "T14229": (2178, "Beden eğitimi ve spor oyunları"),
    "T13968": (1374, "Çağdaş kültürel ve toplumsal çalışmalar kültür sosyolojisi"),
    "T11400": (2165, "Sporda motivasyon ve benlik spor psikolojisi"),
    "T11768": (2121, "Müzik terapisi ve sağlık psikoterapi"),
    "T11793": (2189, "Rekreasyon ve doğa yönetimi spor ve rekreasyon"),
    "T13060": (2165, "Macera sporları ve heyecan arayışı spor psikolojisi"),
    "T13542": (2092, "Azim ve öz yeterlik öğrenme, motivasyon ve duygu"),
    "T13510": (2708, "Nostalji ve tüketici davranışı"),
    "T14173": (2278, "Eğitim, sağlık ve sosyoloji araştırması"),
    "T12448": (2132, "Paranormal deneyimler ve inançlar din psikolojisi"),
    "T11104": (2124, "Bellek, travma ve anma travma psikolojisi"),
    "T10475": (2122, "Psikolojik iyi oluş ve yaşam doyumu sağlık psikolojisi"),
    "T10485": (2161, "Zorbalık ve saldırganlık çocuk ve ergen gelişimi"),
    "T11795": (2135, "Mizah çalışmaları kişilik ve bireysel farklılıklar"),
    "T14513": (2730, "Liderlik ve kahramanlık çalışmaları liderlik"),
    "T10699": (279, "Primat davranışı ve ekolojisi hayvan davranışı"),
    "T12268": (2160, "Yalan tespiti ve adli psikoloji"),
    "T12802": (2163, "Yetkinlik geliştirme endüstriyel ve örgütsel psikoloji"),
    "T11541": (2100, "Nöroendokrin düzenleme ve davranış davranışsal sinirbilim"),
    "T10709": (147, "Sosyal robot etkileşimi akıllı robotik"),
    "T12313": (2094, "Duygular ve ahlaki davranış sosyal biliş"),
    "T13435": (770, "Hayvan ve bitki bilimi eğitimi biyoloji eğitimi"),
    "T12997": (751, "Açık hava ve deneyimsel eğitim okul dışı öğrenme"),
    "T12551": (2141, "Affetme ve ilgili davranışlar sosyal psikoloji"),
    "T12593": (2134, "Eğitim ve sağlıkta iletişim iletişim psikolojisi"),
    "T11431": (2184, "Eylem gözlemi ve senkronizasyon motor kontrol"),
    "T12488": (2121, "Yazı yoluyla ruh sağlığı psikoterapi"),
    "T14295": (2127, "Terapide ve kültürde aileler aile psikolojisi"),
    "T12496": (2089, "Renk algısı ve tasarım görsel algı"),
    "T13777": (2087, "Bilişsel ve psikolojik yapılar biliş"),
    "T10525": (2143, "İnsan-otomasyon etkileşimi trafik psikolojisi"),
    "T10272": (2271, "Ruh sağlığı tedavisi ve erişim ruh sağlığı hizmetleri"),
    "T12882": (2121, "Jung analitik psikolojisi psikoterapi"),
    "T12493": (2139, "Bellek, şiddet ve tarih politik psikoloji"),
    # ---------- General Health Professions
    "T13883": (2217, "Çocuk ve ergen sağlığı toplum çocuk sağlığı"),
    "T11590": (2258, "Birinci basamak ve sağlık çıktıları aile hekimliği"),
    "T10312": (2284, "Sağlık, hemşirelik ve yaşlı bakımı"),
    "T12413": (2282, "Sağlık ve tıp eğitimi"),
    "T12781": (2195, "Küresel sağlık sorunları başlıca küresel hastalık yükleri"),
    "T12741": (2172, "Maternal ve yenidoğan sağlık hizmetleri ebelik"),
    "T14090": (2195, "Sağlık ve çatışma çalışmaları"),
    "T12041": (2213, "Halk sağlığı politikaları koruyucu sağlık hizmetleri"),
    "T12151": (2273, "Sağlıkta çeviri ve iletişim sağlık danışmanlığı"),
    "T13822": (2216, "Yerli halk sağlığı ve eğitimi sağlıkta hakkaniyet"),
    "T11537": (989, "Tıp pratiğinde etik tıp etiği"),
    "T10827": (2273, "Hasta-hekim iletişimi sağlık danışmanlığı"),
    "T10795": (2130, "Sağlık çalışanlarında tükenmişlik çalışma psikolojisi"),
    "T11084": (2645, "İşyeri sağlığı ve iyi oluş iş ve işyeri sağlığı"),
    "T11832": (823, "Doktora eğitimi sorunları lisansüstü programlar"),
    "T13423": (1322, "Sosyal politikalar ve sağlık reformu sosyal refah politikaları"),
    "T13805": (2161, "Ergen sağlığı ve davranışları çocuk ve ergen gelişimi"),
    "T13861": (2214, "Sağlık ve yaşam tarzı sağlığın geliştirilmesi"),
    "T14130": (1102, "Sağlık, hukuk ve yönetişim tıbbi ve sağlık hukuku"),
    "T11610": (2930, "Gıda güvencesi ve sağlık gıda kimyası"),
    "T12614": (1329, "Yerli halk çalışmaları ve ekoloji etnoloji"),
    "T12681": (2758, "Küresel sağlık ve medikal turizm turizm kaynak değerlendirmesi"),
    "T14118": (1383, "Almanya'da sosyal ve demografik sorunlar sosyal demografi"),
    "T13457": (369, "Diş hekimliği eğitimi ve pratiği halk sağlığı diş hekimliği"),
    "T11816": (2232, "Hemşirelik rolleri ve uygulamaları hemşirelik işgücü"),
    "T11959": (881, "İstihdam ve refah çalışmaları çalışma ekonomisi"),
    "T11464": (1316, "Evsizlik ve toplumsal sorunlar sosyal dışlanma"),
    "T12196": (2278, "Toplum sağlığı ve kalkınma sağlık ve toplum hizmetleri"),
    "T11744": (795, "Sağlık bilimleri araştırması ve eğitimi"),
    "T11376": (2284, "Geriatrik bakım ve huzurevleri yaşlı bakımı"),
    "T10327": (2172, "Ergen cinsel ve üreme sağlığı ebelik"),
    "T11497": (2282, "Meslekler arası eğitim ve işbirliği tıp eğitimi"),
    "T12595": (1366, "Roman çalışmaları göç ve çokkültürlülük"),
    "T13242": (445, "Erkek üreme sağlığı üroloji"),
    # ---------- Genetics
    "T10594": (3085, "Çiftlik hayvanlarında genetik özellikler zootekni"),
    "T10120": (301, "Bakteri genetiği ve biyoteknolojisi mikrobiyal genetik"),
    "T10756": (422, "Östrojen ve hormon etkileri endokrinoloji"),
    "T12929": (285, "Hayvan genetiği ve üremesi hayvan gelişim ve üreme"),
    "T11374": (360, "Yarık dudak ve damak kraniyofasiyal biyoloji"),
    "T11642": (444, "Genomik ve nadir hastalıklar tıbbi genetik"),
    "T12370": (3045, "Cucurbitaceae araştırmaları tarımda bitki ıslahı"),
    "T12749": (260, "Irk, genetik ve toplum antropolojik genetik"),
    "T12355": (421, "Genetik ve nadir deri hastalıkları dermatoloji"),
    "T13664": (196, "Genom yeniden düzenleme algoritmaları sekans analizi"),
    "T10129": (318, "Glioma tanı ve tedavisi beyin ve sinir cerrahisi"),
    "T10554": (411, "Hemoglobinopatiler hematoloji"),
    "T10176": (487, "Mezenkimal kök hücre rejeneratif tıp"),
    "T11628": (452, "Miyeloproliferatif neoplazmlar hematolojik tümörler"),
    "T12400": (469, "Nörogenetik ve kas hastalıkları nöroloji"),
    "T12199": (327, "Vasküler anomaliler kalp ve damar cerrahisi"),
    "T13738": (433, "Doğuştan kulak ve burun anomalileri kulak burun boğaz"),
    "T13984": (308, "Beslenme, genetik ve hastalık kişiselleştirilmiş beslenme"),
    "T13199": (423, "Sindirim sistemi ve sağlığı gastroenteroloji"),
    "T11310": (441, "Bağ dokusu hastalıkları romatoloji"),
    "T10769": (453, "BRCA gen mutasyonları kanser genetiği"),
    "T12919": (411, "Kan hastalıkları ve tedavileri hematoloji"),
    "T12924": (421, "Dermatolojik ve iskelet bozuklukları dermatoloji"),
    "T13354": (2190, "Genetik ve fiziksel performans spor ve genetik"),
    "T11974": (277, "Lepidoptera biyolojisi ve taksonomisi entomoloji"),
    "T12447": (293, "Örümcek taksonomisi omurgasız biyolojisi"),
    "T11468": (263, "Bitki ve hayvanlarda gen haritalaması"),
    "T10261": (194, "Genetik ilişkilendirme ve epidemiyoloji nicel genetik"),
    "T14333": (260, "Dermatoglifi ve insan özellikleri antropolojik genetik"),
    "T11412": (434, "Genetik ve böbrek kist hastalıkları nefroloji"),
    "T11679": (360, "Kraniyofasiyal bozukluklar"),
    "T12989": (395, "Oküler bozukluklar göz hastalıkları"),
    "T10702": (277, "Böcek ve örümcek ekolojisi entomoloji"),
    "T11353": (391, "Zehirli hayvan sokmaları toksikoloji"),
    "T10134": (423, "İnflamatuvar bağırsak hastalığı gastroenteroloji"),
    "T11171": (422, "Diyabet ve ilişkili bozukluklar endokrinoloji"),
    "T11214": (279, "İnsan-hayvan etkileşimi hayvan davranışı"),
    "T10751": (259, "Adli ve genetik araştırma adli biyoloji"),
    "T11968": (494, "Yüksek irtifa ve hipoksi sistem fizyolojisi"),
    "T11928": (261, "Genetik sendromlar ve damgalama epigenetik"),
    "T12232": (297, "Yersinia ve veba bakteriyoloji"),
    "T11772": (270, "Genetik ve nörogelişimsel bozukluklar nörogenetik"),
    "T11917": (411, "Koagülasyon ve anjiyoödem hematoloji"),
    # ---------- History
    "T12454": (2437, "Avrupa siyasi tarihi analizi çağdaş Avrupa tarihi"),
    "T14109": (2437, "İskoç tarihi ve ulusal kimliği"),
    "T14518": (2574, "Amerikan sporu ve edebiyatı spor tarihi"),
    "T13845": (2566, "Klasik çalışmalar ve hukuk tarihi"),
    "T12739": (2437, "İspanya üzerine tarihsel çalışmalar"),
    "T12585": (2432, "Kuzey Afrika tarihi ve edebiyatı"),
    "T13006": (2437, "İspanya tarihi ve siyaseti"),
    "T13575": (630, "Seyahat yazını ve edebiyat karşılaştırmalı edebiyat"),
    "T13863": (2518, "Kültür tarihi ve kimlik oluşumu küresel ve dünya tarihi"),
    "T13333": (2434, "Amerikan siyasi ve toplumsal dinamikleri"),
    "T12409": (3095, "Reform ve erken modern Hristiyanlık"),
    "T13593": (2403, "Tarihsel ve arkeolojik çalışmalar arkeoloji bilimi"),
    "T14451": (2446, "Roma'nın tarihsel ve dini çalışmaları"),
    "T13750": (3095, "Mormonluk, din ve tarih Hristiyanlık araştırmaları"),
    "T12862": (3095, "Katoliklik ve din çalışmaları"),
    "T13577": (3097, "Sefarad Yahudileri ve Engizisyon"),
    "T12886": (2437, "Polonya tarihsel ve kültürel çalışmaları"),
    "T14386": (91, "Kütüphaneler, el yazmaları ve kitaplar kütüphane çalışmaları"),
    "T13519": (1588, "Tarihsel mimari ve kentleşme kent tarihi"),
    "T12777": (2590, "Felsefe, tarih ve tarihyazımı tarihyazımı"),
    "T14312": (2434, "Orta Amerika'da tarihsel çalışmalar"),
    "T12382": (2573, "Brezilya'da eğitim tarihi sosyal bilimlerin tarihi"),
    "T12909": (2437, "Fransız tarihsel ve kültürel çalışmaları"),
    "T12076": (2544, "Rönesans ve erken modern çalışmalar yeniçağ tarihi"),
    "T13089": (2477, "Ortaçağ ve erken modern İberya ortaçağ tarihi"),
    "T13848": (2585, "Osmanlı ve Türk çalışmaları Osmanlı tarihi"),
    "T12778": (2576, "Tıp tarihi ve tropikal sağlık"),
    "T12990": (2576, "Tıp tarihi ve yenilikler"),
    "T13392": (2573, "İspanya'da eğitim tarihi sosyal bilimlerin tarihi"),
    "T13708": (2565, "Duygular tarihi fikirler tarihi"),
    "T13484": (2437, "Alman tarihi ve toplumu"),
    "T14355": (2437, "Britanya adaları tarihsel çalışmaları"),
    "T12324": (2576, "Tıp tarihi çalışmaları"),
    "T12999": (2477, "Ortaçağ tarihi ve Haçlı seferleri"),
    "T13766": (2568, "Medya ve gazetecilik tarihi iletişim tarihi"),
    "T13938": (2520, "Tarihsel ve güncel siyasi dinamikler uluslararası tarih"),
    "T13231": (2520, "Tarih, kültür ve diplomasi"),
    "T12575": (2576, "Tıp tarihi ve araştırması"),
    "T12868": (2305, "Fotoğraf ve görsel kültür fotoğraf ve lens sanatları"),
    "T13302": (2406, "Amazon arkeolojisi ve etnotarihi"),
    "T14494": (610, "Amerikan edebiyatı ve kültürü kuzey amerika edebiyatı"),
    "T13495": (2509, "Biyografik ve tarihsel analiz biyografi"),
    # ---------- Plant Science (kalan)
    "T12115": (3045, "Genetik ve çevresel ürün çalışmaları tarımda bitki ıslahı"),
    "T10184": (181, "Bitki moleküler biyolojisi"),
    "T12113": (179, "Bitkilerde büyüme ve beslenme bitki fizyolojisi"),
    "T12475": (183, "Bitki parazitizmi ve direnci bitki patolojisi"),
    "T11268": (179, "Işığın bitkilere etkisi bitki fizyolojisi"),
    "T11760": (179, "Bitkilerin yüksek CO2'ye tepkisi"),
    "T12407": (3043, "Bitki büyüme artırma teknikleri tarımda bitki biyokimyası"),
    "T12828": (3045, "Bitki genetik ve mutasyon çalışmaları"),
    "T11578": (2917, "Bitki patojen bakterileri fitopatoloji"),
    "T11750": (2917, "Fitoplazmalar ve Hemiptera patojenleri"),
    "T12858": (2917, "Bitki hastalık direnci ve genetiği"),
    "T12660": (2917, "Bitki hastalık yönetimi teknikleri"),
    "T13390": (1374, "Kültürel ve toplumsal dinamikler kültür sosyolojisi"),
    "T11613": (379, "Fitokimya ve biyolojik aktiviteler farmakognozi"),
    "T11973": (177, "Bitki kimyasal bileşenleri analizi bitki biyokimyası"),
    "T14194": (1479, "Bitkilerde biyoaktif bileşikler doğal ürün kimyası"),
    "T12657": (379, "Fitokimya ve tıbbi bitki uygulamaları"),
    "T12813": (179, "Bitki elektrofizyolojisi bitki fizyolojisi"),
    "T14365": (182, "Yaprak özellikleri ve büyüme ölçümü"),
    "T12472": (179, "Bitkilerin su stresine tepkisi"),
    # ---------- Organizational Behavior and HRM
    "T11726": (2732, "Örgütsel yönetim ve yenilik organizasyon"),
    "T12376": (2730, "Kurumsal yönetim ve liderlik"),
    "T13163": (2730, "Örgütsel öğrenme ve liderlik"),
    "T13626": (2734, "Eğitsel ve örgütsel gelişim"),
    "T13235": (2733, "Yönetim teorisi ve pratiği organizasyon ve yönetim teorisi"),
    "T13812": (2646, "Yapay zeka ve insan kaynakları teknolojileri"),
    "T13642": (2734, "Örgütsel küçülme ve yeniden yapılanma"),
    "T13580": (2155, "Yönetim ve performans değerlendirmesi örgütsel değişim"),
    "T11843": (2728, "Aile işletmesi performansı küçük işletme yönetimi"),
    "T13408": (1128, "Şirketler hukuku ve insan hakları"),
    "T13226": (2734, "Takdir edici sorgulama ve örgütsel değişim"),
    "T14264": (1093, "Hukuk, etik ve yapay zeka hukuk, bilim ve teknoloji"),
    "T13431": (749, "Eğitim yöntemleri ve entegrasyon öğretim teknolojileri"),
    "T14026": (610, "Flannery O'Connor ve Thomas Merton kuzey amerika edebiyatı"),
    "T10154": (2698, "Müşteri hizmet kalitesi ve sadakati müşteri ilişkileri"),
    "T14450": (2645, "Çalışan refahı ve dil çalışmaları işyeri refahı"),
    "T12816": (2195, "Küresel halk sağlığı politikaları hastalık yükleri"),
    "T10344": (2732, "Yönetim ve örgüt çalışmaları organizasyon"),
    "T12415": (2646, "İşveren markası ve e-İK işgücü planlaması"),
    "T12918": (2262, "Sağlık sistemleri ve teknolojisi dijital sağlık"),
    "T13803": (2735, "Örgütsel strateji ve kültür örgüt kültürü"),
    "T14410": (2645, "Güvenlik ve risk yönetimi iş sağlığı ve güvenliği"),
    "T13449": (2734, "Örgütsel yönetim ve değişim"),
    "T11502": (2719, "Tesis yeri ve acil durum yönetimi"),
    "T13149": (2734, "Örgütsel değişim ve liderlik"),
}

ONAYLAR: list[str] = [
    "T11433", "T12704", "T10970", "T13585", "T14220", "T11454", "T10677",
    "T14056", "T10156", "T13022", "T14186", "T13099", "T14358", "T11722",
    "T13555", "T11639", "T12947", "T11446", "T10737", "T13896", "T13695",
    "T14463", "T12480", "T10629", "T12847", "T10012", "T11213", "T11077",
    "T11764", "T12618", "T11546", "T10014", "T11098",
    "T12771", "T11771", "T10076", "T13015", "T13238", "T10431", "T13934",
    "T11426", "T12843", "T13603", "T10006", "T14436", "T11543",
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
        ", (22) doğrulama turu 15: Social Psychology / General Health Professions / Genetics / History / Plant Science / Organizational Behavior."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    mevcut["onaylananlar"] = sorted(onaylar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} düzeltme ({bos} zaten doğru, {atlanan} atlandı) | {onay_yeni} onay | toplam {len(kayitlar)+len(onaylar)}")


if __name__ == "__main__":
    main()
