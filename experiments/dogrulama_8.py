"""Doğrulama turu, 8. parti: Materials Chemistry, Public Health,
Control and Systems Engineering, Computer Vision, Atomic and Molecular Physics.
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
    # ---------- Materials Chemistry
    "T11242": (1979, "Nükleer malzemeler ve özellikleri nükleer mühendisliği"),
    "T10079": (1970, "Nanoparçacık sentezi nanomalzemeler"),
    "T10735": (1862, "Mezogözenekli malzemeler ve kataliz katalitik aktivite"),
    "T10592": (1979, "Füzyon malzemeleri ve teknolojileri"),
    "T11915": (1480, "Pickering emülsiyonları fiziksel organik kimya"),
    "T10865": (1945, "Şekil hafızalı alaşım dönüşümleri metaller ve alaşımlar"),
    "T11240": (1933, "Lüminesans ve floresan malzemeler optik malzemeler"),
    "T12302": (1862, "Katalizde ileri nanomalzemeler katalitik aktivite"),
    "T11342": (1970, "Karbon ve kuantum noktaları nanomalzemeler"),
    "T11907": (1970, "Bakır esaslı nanomalzemeler"),
    "T12340": (1938, "Anodik oksit filmler kaplama teknolojisi"),
    "T12506": (1979, "Nükleer malzemeler ve radyasyon etkileri"),
    "T11842": (1909, "Ultrason ve kavitasyon akustik ve gürültü kontrolü"),
    "T12149": (1970, "Nanokümelerin sentezi nanomalzemeler"),
    "T11940": (1970, "Katmanlı çift hidroksitler nanomalzemeler"),
    "T13159": (1915, "Yapısal mekanik ve malzemeler katı mekanik"),
    "T13039": (1943, "Magnezyum oksit özellikleri seramikler"),
    "T13463": (1945, "Nanogözenekli metaller ve alaşımlar"),
    "T10478": (1970, "Elmas ve karbon esaslı malzemeler nanomalzemeler"),
    "T10275": (1970, "2B malzemeler ve uygulamaları nanomalzemeler"),
    "T10321": (1970, "Kuantum noktası sentezi nanomalzemeler"),
    "T13104": (1942, "Malzemelerin kimyasal ve fiziksel özellikleri karakterizasyon"),
    "T13889": (1779, "İleri malzeme ve yarı iletken teknolojileri"),
    "T11277": (1942, "Malzemelerin termal özellikleri karakterizasyon"),
    "T10811": (1857, "Hidrojen depolama elektrokimyasal enerji depolama"),
    "T11341": (1970, "Bor ve karbon nanomalzemeleri"),
    "T12299": (1979, "Radyasyon kalkanı malzemeleri nükleer mühendisliği"),
    "T12938": (1942, "Malzeme seçimi ve özellikleri karakterizasyon"),
    "T11699": (1915, "Yüksek hızlı çarpma ve malzeme davranışı katı mekanik"),
    "T10192": (1862, "Malzeme biliminde katalitik süreçler"),
    "T10083": (1970, "Grafen araştırma ve uygulamaları nanomalzemeler"),
    "T11878": (1061, "Katıhal spektroskopisi ve kristalografi yoğun madde karakterizasyonu"),
    "T10311": (1857, "Katıoksit yakıt hücreleri elektrokimyasal enerji depolama"),
    "T11169": (1970, "Silisyum nanoyapılar nanomalzemeler"),
    "T12046": (1970, "MXene ve MAX faz malzemeleri"),
    "T10511": (1756, "Yüksek gerilim yalıtımı ve dielektrik olgular"),
    "T10440": (1935, "İleri termoelektrik malzemeler fonksiyonel malzemeler"),
    "T11887": (1064, "Yarıkristal yapılar yoğun maddenin yapısal özellikleri"),
    "T12875": (1942, "Termal genleşme ve iyonik iletkenlik karakterizasyon"),
    "T11646": (1915, "Mikro/nano yapılarda gradyan elastisite katı mekanik"),
    "T13249": (1943, "Seramiklerin dielektrik özellikleri"),
    "T11881": (1064, "Kristalizasyon ve çözünürlük yoğun maddenin yapısal özellikleri"),
    "T12613": (1061, "X-ışını kırınımı yoğun madde karakterizasyonu"),
    "T11162": (202, "Enzim yapısı ve işlevi enzimler"),
    "T13465": (1979, "Grafit ve nükleer teknoloji"),
    "T12427": (1926, "Metal alaşım aşınması triboloji"),
    "T14184": (1934, "Metalurji ve malzeme bilimi fiziksel metalurji"),
    "T14076": (1915, "Malzeme özellikleri ve hasar mekanizmaları katı mekanik"),
    "T10903": (1481, "Porfirin ve ftalosiyanin kimyası organik sentez"),
    "T12420": (1948, "Silikon ve siloksan kimyası polimer teknolojisi"),
    "T11708": (1480, "Fotokromik ve floresan kimya fiziksel organik kimya"),
    "T12038": (1970, "Kovalent organik çerçeveler nanomalzemeler"),
    "T11087": (1932, "Katılaşma ve kristal büyümesi döküm teknolojileri"),
    "T10204": (1934, "Mikroyapı ve mekanik özellikler fiziksel metalurji"),
    # ---------- Public Health
    "T10254": (2282, "Tıp eğitiminde yenilikler"),
    "T11153": (498, "Streptokok enfeksiyonları tıbbi bakteriyoloji"),
    "T10866": (307, "Beslenme çalışmaları ve diyet beslenme bilimi"),
    "T10823": (503, "Leishmaniasis tıbbi parazitoloji"),
    "T11163": (329, "Organ bağışı ve nakli"),
    "T10997": (395, "Oküler yüzey ve kontakt lens göz hastalıkları"),
    "T10576": (2145, "Opioid kullanım bozukluğu madde bağımlılığı"),
    "T13112": (311, "Beslenme ve sağlık halk sağlığı beslenmesi"),
    "T12057": (2708, "Tüketici tutumları ve gıda etiketlemesi tüketici davranışı"),
    "T13340": (431, "Palyatif ve onkolojik bakım klinik onkoloji"),
    "T14512": (2029, "Eğitim ve sağlıkta insan faktörleri ergonomi"),
    "T12878": (386, "İlaç kalitesi ve sahteciliği klinik eczacılık"),
    "T10010": (2181, "Obezite, fiziksel aktivite ve diyet"),
    "T12811": (2284, "Yaşlanma, sağlık ve engellilik yaşlı bakımı"),
    "T10786": (2172, "Gebelik ve doğum sonrası ruh sağlığı"),
    "T10482": (2199, "Matematiksel epidemiyoloji epidemiyolojik modelleme"),
    "T12602": (2282, "Tıp eğitimi ve öğrenci kabulü"),
    "T13544": (326, "Kadın kanserlerinin önlenmesi jinekolojik onkoloji"),
    "T12054": (509, "Menstrüel sağlık kadın hastalıkları ve doğum"),
    "T12715": (509, "Gebelikle ilgili tıbbi araştırma"),
    "T11015": (444, "Down sendromu tıbbi genetik"),
    "T13097": (323, "Erkek meme sağlığı genel cerrahi"),
    "T10177": (2278, "Palyatif ve yaşam sonu bakım sağlık ve toplum hizmetleri"),
    "T13147": (983, "Sağlıkta etik ve biyoetik"),
    "T10582": (989, "Klinik araştırmalarda etik tıp etiği"),
    "T10912": (2262, "Teletıp ve teletıp uygulamaları dijital sağlık"),
    "T13953": (440, "Tıpta dijital görüntüleme radyoloji"),
    "T12655": (1371, "Kadın sünneti kadın araştırmaları"),
    "T13048": (989, "Hasta onuru ve mahremiyeti tıp etiği"),
    "T10166": (503, "Sivrisinek kaynaklı hastalıklar tıbbi parazitoloji"),
    "T10091": (503, "Sıtma araştırması ve kontrolü tıbbi parazitoloji"),
    "T10364": (509, "Üreme biyolojisi ve doğurganlık kadın hastalıkları ve doğum"),
    "T12664": (2283, "Klinik kılavuz uygulamaları uygulama bilimi"),
    "T12492": (3071, "Zoonotik hastalıklar veteriner epidemiyoloji"),
    "T11731": (2195, "Küresel sağlık ve cerrahi başlıca küresel hastalık yükleri"),
    "T10950": (340, "Akut lenfoblastik lösemi çocuk hematolojisi ve onkolojisi"),
    "T11964": (509, "Gebelikte ilaç etkisi kadın hastalıkları ve doğum"),
    "T11961": (335, "Yenidoğan ve maternal enfeksiyonlar çocuk bulaşıcı hastalıkları"),
    "T11833": (318, "Spinal disrafizm beyin ve sinir cerrahisi"),
    "T10600": (509, "Üreme sağlığı ve kontrasepsiyon"),
    "T12402": (420, "Seyahat ilişkili sağlık sorunları bulaşıcı hastalıklar"),
    "T12920": (1719, "Sağlık ve çevresel atık yönetimi katı ve tehlikeli atıklar"),
    "T12208": (427, "Mesleki maruziyet ve astım iş ve meslek hastalıkları"),
    # ---------- Control and Systems Engineering
    "T12804": (1750, "Güç iletiminde termal analiz elektrik enerjisi taşıma"),
    "T10876": (1880, "Hata tespiti ve kontrol sistemleri kontrol mühendisliği"),
    "T14474": (1887, "Endüstriyel teknoloji ve kontrol otomasyon mühendisliği"),
    "T10791": (1880, "İleri kontrol sistemleri optimizasyonu"),
    "T10223": (1750, "Mikroşebeke kontrolü elektrik enerjisi taşıma"),
    "T12206": (1912, "Titreşim ve dinamik analiz"),
    "T10046": (1880, "Belirsiz sistemlerin kararlılığı ve kontrolü"),
    "T11053": (1873, "Süreç optimizasyonu ve entegrasyonu süreç kontrolü"),
    "T10220": (1917, "Makine arıza teşhisi varlık yönetimi"),
    "T11236": (1880, "Kontrol sistemleri ve tanımlama"),
    "T11110": (1561, "Diferansiyel denklemlerin kararlılığı dinamik sistemler"),
    "T11394": (1921, "Mekanik sistemlerin dinamiği ve kontrolü makine teorisi"),
    "T11749": (1880, "Yinelemeli öğrenme kontrolü"),
    "T11081": (1880, "İleri kontrol sistemi tasarımı"),
    "T12888": (1287, "Askeri strateji ve teknoloji savunma çalışmaları"),
    "T12709": (1559, "Optimizasyon ve matematiksel programlama yöneylem araştırması"),
    "T12000": (2040, "Sistem mühendisliği metodolojileri"),
    "T12772": (1561, "Dinamik sistemlerin kontrolü ve kararlılığı"),
    "T14083": (1880, "Ekstremum arayan kontrol sistemleri"),
    "T13954": (1668, "Havacılık mühendisliği ve uygulamaları aerodinamik"),
    "T10040": (1880, "Doğrusal olmayan sistemlerin uyarlamalı kontrolü"),
    "T10571": (1921, "Robotik mekanizmalar ve dinamik makine teorisi"),
    "T10653": (147, "Robot manipülasyonu ve öğrenme akıllı robotik"),
    "T10917": (1750, "Akıllı şebeke güvenliği elektrik enerjisi taşıma"),
    "T13382": (1887, "Robotik ve otomatik sistemler otomasyon mühendisliği"),
    "T10972": (1750, "Güç sistemlerinde arıza tespiti"),
    "T11615": (1889, "Mobil robotların kontrolü ve dinamiği saha robotiği"),
    "T14011": (1920, "Asansör sistemleri ve kontrolü makine tasarımı"),
    "T13535": (39, "Kablosuz sensör ağları ve nesnelerin interneti"),
    "T11920": (1773, "Darbeli güç teknolojisi güç elektroniği"),
    "T10524": (1600, "Trafik kontrolü ve yönetimi ulaşım planlaması"),
    "T13065": (1897, "Madencilik teknikleri ve ekonomisi maden mühendisliği"),
    "T11602": (1926, "Manyetik yataklar ve levitasyon triboloji"),
    "T12941": (1772, "Gömülü sistemler ve FPGA tasarımı"),
    # ---------- Computer Vision and Pattern Recognition
    "T14339": (21, "Görüntü işleme ve 3B yeniden oluşturma hesaplamalı görüntüleme"),
    "T11349": (2316, "Müzik teknolojisi ve ses çalışmaları"),
    "T10627": (133, "İleri görüntü ve video erişimi bilgi alma"),
    "T10586": (147, "Robotik yol planlama algoritmaları akıllı robotik"),
    "T10036": (98, "İleri sinir ağı uygulamaları nöral ağlar"),
    "T10531": (19, "İleri görme ve görüntüleme bilgisayar görüşü"),
    "T10688": (20, "Görüntü ve sinyal gürültü giderme görüntü işleme"),
    "T10799": (144, "Veri görselleştirme ve analitiği veri analizi"),
    "T10052": (1686, "Tıbbi görüntü bölütleme biyomedikal görüntüleme"),
    "T10824": (133, "Görüntü erişimi ve sınıflandırma bilgi alma"),
    "T10057": (23, "Yüz ve ifade tanıma örüntü tanıma"),
    "T10388": (111, "Steganografi ve damgalama bilgi güvenliği ve kriptoloji"),
    "T10601": (23, "El yazısı metin tanıma örüntü tanıma"),
    "T10638": (1768, "Optik ölçüm ve girişim teknikleri elektronikte ölçme"),
    "T10775": (97, "Çekişmeli üretici ağlar derin öğrenme"),
    "T11017": (115, "Kaosa dayalı görüntü şifreleme kriptografi"),
    "T11448": (23, "Yüz tanıma ve analizi örüntü tanıma"),
    "T10812": (23, "İnsan duruşu ve eylem tanıma örüntü tanıma"),
    "T11439": (26, "Video analizi ve özetleme video işleme"),
    "T12292": (61, "Graf teorisi ve algoritmalar hesaplama teorisi"),
    "T12874": (1686, "Kan hastalıkları için dijital görüntüleme"),
    "T12357": (110, "Dijital medya adli tespiti adli bilişim"),
    "T14319": (23, "Para birimi tanıma örüntü tanıma"),
    # ---------- Atomic and Molecular Physics, and Optics
    "T12004": (1006, "İleri frekans ve zaman standartları atom ve molekül fiziği"),
    "T10425": (1006, "Soğuk atom fiziği ve Bose-Einstein yoğuşması"),
    "T11177": (1007, "Spektroskopi ve kuantum kimyasal çalışmalar doğrusal olmayan optik"),
    "T14311": (1755, "Elektrik ve elektromanyetik araştırma mühendislik elektromanyetiği"),
    "T10657": (1063, "Topolojik malzemeler yoğun maddenin elektronik özellikleri"),
    "T11853": (1779, "Yarı iletken malzemeler ve arayüzler"),
    "T11449": (1009, "Mekanik ve optik rezonatörler lazerler ve kuantum elektroniği"),
    "T10739": (1755, "Elektromanyetik saçılma ve analiz"),
    "T11683": (1006, "Kuantum ve klasik elektrodinamik"),
    "T11804": (1062, "Kuantum çok cisim sistemleri yoğun madde modellemesi"),
    "T11414": (1006, "Kuantum optiği ve atomik etkileşimler"),
    "T11897": (1060, "Dijital holografi ve mikroskopi yoğun madde görüntüleme"),
    "T11993": (1006, "Atomik ve atomaltı fizik araştırmaları"),
    "T10022": (1779, "Yarı iletken kuantum yapılar ve cihazlar"),
    "T10382": (1063, "Kuantum ve elektron taşınım olayları"),
    "T10049": (1065, "İnce filmlerin manyetik özellikleri yoğun maddenin yüzey özellikleri"),
    "T13531": (1065, "Yüzey ve ince film olayları"),
    "T12077": (1034, "Vakum ve plazma arkları plazma fiziği"),
    "T12612": (1006, "Güçlü ışık-madde etkileşimleri"),
    "T14363": (1064, "Kristal malzemelerde optik özellikler ve soğutma"),
    "T10622": (1006, "Kuantum mekaniği ve uygulamaları"),
    "T11262": (1006, "Kuantum mekaniği ve Hermitsel olmayan fizik"),
    "T11666": (2089, "Renk bilimi ve uygulamaları görsel algı"),
    "T12220": (1006, "Kuantum elektrodinamiği ve Casimir etkisi"),
    "T11603": (1034, "Toz ve plazma dalga olayları plazma fiziği"),
    "T11965": (1062, "Kuantum, süperakışkan ve helyum dinamiği"),
    "T10923": (1061, "Kuvvet mikroskopisi teknikleri yoğun madde karakterizasyonu"),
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
        ", (15) doğrulama turu 8: Materials Chemistry / Public Health / Control and Systems / Computer Vision / Atomic and Molecular Physics."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} yeni düzeltme ({bos} zaten doğruymuş), toplam {len(kayitlar)}")


if __name__ == "__main__":
    main()
