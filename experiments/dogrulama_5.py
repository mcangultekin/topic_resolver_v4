"""Doğrulama turu, 5. parti: Philosophy, Mechanical Engineering,
Management/Monitoring/Policy and Law.

`Philosophy` altındaki 30 konu "İletişim Etiği" yaprağına yığılmıştı —
Nietzsche, Wittgenstein, Kierkegaard, Augustinus ve Holokost bellek
çalışmaları dahil. `Mechanical Engineering`de 30 konu "Malzeme Tasarım ve
Davranışları"ndaydı; çoğu aslında Malzeme Mühendisliği'ne ait (alaşımlar,
kaynak, toz metalurjisi, kompozitler).

Ayrıca 4. partide yapılan bir eşleme hatası düzeltiliyor: T13517
("Environmental and Industrial Safety") yanlışlıkla [2036] Makine Aletleri'ne
yazılmıştı, doğrusu [2032] İmalat Güvenliği ve Kalite.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.catalog.ukod import load_taxonomy

DUZELTILEN_HATA = {"T13517": (2032, "İmalat güvenliği ve kalite (4. partideki yanlış id düzeltildi)")}

KARARLAR: dict[str, tuple[int, str]] = {
    # ---------- Philosophy
    "T13497": (949, "Hermeneutik ve anlatısal kimlik metafizik"),
    "T12119": (938, "Dilbilim ve söylem analizi dil felsefesi"),
    "T14059": (965, "Nietzsche, Schopenhauer ve Hegel 19. yüzyıl felsefesi"),
    "T12927": (953, "Bellek, tarih, travma ve kimlik tarih felsefesi"),
    "T12743": (947, "İspanyol kültürü ve kimliği kültür felsefesi"),
    "T12623": (947, "Kültürel, medya ve edebiyat çalışmaları kültür felsefesi"),
    "T13144": (939, "Kötülük teolojisi ve felsefesi din felsefesi"),
    "T13887": (975, "Augustinus çalışmaları ve teoloji ortaçağ felsefesi"),
    "T14401": (954, "Teknoloji, çevre ve kentsel planlama teknoloji felsefesi"),
    "T13902": (978, "Hint tarihi ve felsefesi Uzakdoğu felsefesi"),
    "T11477": (932, "Epistemoloji, etik ve metafizik bilgi felsefesi"),
    "T11982": (959, "Retorik ve iletişim çalışmaları iletişim felsefesi"),
    "T13277": (939, "Medya, din ve dijital iletişim din felsefesi"),
    "T12366": (942, "Felsefe, etik ve varoluşçuluk etik"),
    "T12558": (966, "Wittgenstein felsefesi 20. yüzyıl felsefesi"),
    "T13931": (953, "Felsefe ve tarihsel düşünce tarih felsefesi"),
    "T12957": (952, "Savaş, etik ve meşrulaştırma siyaset felsefesi"),
    "T13462": (977, "İspanyol felsefesi ve edebiyatı çağdaş felsefe"),
    "T13301": (947, "Kültürel çalışmalar ve disiplinlerarası araştırma kültür felsefesi"),
    "T13545": (931, "Felsefi ve kuramsal analiz metafelsefe"),
    "T12726": (947, "Felsefi ve kültürel analiz kültür felsefesi"),
    "T14148": (965, "Kierkegaard felsefesi 19. yüzyıl felsefesi"),
    "T13225": (2516, "Polonya-Yahudi Holokost belleği ırk tarihi"),
    "T13264": (966, "Walter Benjamin çalışmaları 20. yüzyıl felsefesi"),
    "T14092": (941, "Etik, estetik ve sanat estetik"),
    "T14314": (939, "Şiddet, din ve felsefe din felsefesi"),
    "T14024": (940, "Eğitim, felsefe ve toplum eğitim felsefesi"),
    "T14460": (947, "Edebi, kültürel ve tarihsel analiz kültür felsefesi"),
    "T13940": (626, "Felsefe ve edebi analiz edebi teori"),
    "T13788": (947, "Kültürel kimlik ve temsil kültür felsefesi"),
    "T13712": (964, "Kant felsefesi ve modern yorumları 18. yüzyıl felsefesi"),
    "T12517": (963, "17. yüzyıl siyasi ve felsefi düşüncesi"),
    "T13661": (3095, "Reform teolojisi ve yönetişim Hristiyanlık araştırmaları"),
    "T13087": (966, "Simone de Beauvoir ve Sartre 20. yüzyıl felsefesi"),
    "T12440": (3095, "Karl Barth ve Hristiyan teolojisi"),
    "T14278": (973, "Marksizm ve eleştirel teori kıta felsefesi"),
    "T12164": (827, "Eğitim uygulamaları ve sorunları eğitim politikası"),
    "T12133": (940, "Felsefe ve eğitimde pragmatizm eğitim felsefesi"),
    "T12507": (634, "Ütopik ve distopik kurgu popüler ve tür edebiyatı"),
    "T13153": (964, "Rousseau ve Aydınlanma düşüncesi 18. yüzyıl felsefesi"),
    "T13908": (933, "Bilimsel ve tarihsel analizler bilim felsefesi"),
    "T12511": (975, "Ortaçağ ve klasik felsefe"),
    "T12949": (1409, "Güney Asya çalışmaları ve diaspora Asya toplumu çalışmaları"),
    "T13150": (939, "Din çalışmaları ve din felsefesi"),
    "T11463": (971, "Klasik felsefe ve düşünce eskiçağ felsefesi"),
    "T13005": (3096, "Dini çalışmalar ve manevi pratikler karşılaştırmalı dini araştırmalar"),
    "T12857": (975, "Ortaçağ felsefesi ve teolojisi"),
    "T10297": (942, "Felsefi etik ve teori etik"),
    "T12308": (2119, "Ruh sağlığı ve psikiyatri klinik psikoloji"),
    # ---------- Mechanical Engineering
    "T12959": (1942, "Mühendislik ve malzeme bilimi malzeme karakterizasyonu"),
    "T11126": (1953, "Metalurjik süreçler ve termodinamik üretim metalurjisi"),
    "T10386": (1934, "Çeliklerin mikroyapısı fiziksel metalurji"),
    "T10717": (1945, "Alüminyum alaşım kompozitleri metaller ve alaşımlar"),
    "T10700": (1944, "Metal şekillendirme simülasyonu malzeme üretim teknolojileri"),
    "T10672": (1636, "Tasarım eğitimi ve uygulaması tasarım"),
    "T10705": (2035, "Eklemeli imalat malzeme ve süreçleri katmanlı üretim"),
    "T12897": (1940, "Kompozit malzemelerin yapısal analizi"),
    "T11100": (1945, "İntermetalikler ve ileri alaşım özellikleri"),
    "T12099": (1940, "İleri malzemeler ve kompozitler"),
    "T10633": (1945, "Metalik camlar ve amorf alaşımlar"),
    "T10723": (1916, "İleri kaynak teknikleri kaynak teknolojileri"),
    "T11664": (1940, "Fiber takviyeli polimer kompozitler"),
    "T10840": (1945, "Yüksek sıcaklık alaşımları ve sürünme"),
    "T10938": (1935, "Faz değişim malzemeleri fonksiyonel malzemeler"),
    "T10707": (1940, "Hücresel ve kompozit yapılar"),
    "T11145": (1948, "Epoksi reçine kürlenmesi polimer teknolojisi"),
    "T11143": (1945, "Yüksek entropili alaşımlar"),
    "T13140": (1944, "Malzeme mühendisliği ve işleme"),
    "T12086": (1915, "Yapısal bütünlük ve güvenilirlik katı mekanik"),
    "T13584": (1859, "Kömür yanması ve bulamaç işleme enerji ve yakmada kimyasal süreçler"),
    "T12932": (1952, "Toz metalurjisi teknikleri"),
    "T13685": (1937, "Malzeme bilimi ve termodinamik hesaplamalı malzeme bilimleri"),
    "T13645": (1934, "Metal ve alaşımların termodinamik özellikleri fiziksel metalurji"),
    "T12774": (1953, "Boksit atığı ve değerlendirilmesi üretim metalurjisi"),
    "T14096": (1944, "Malzeme mühendisliğindeki gelişmeler"),
    "T14454": (1948, "Polimer bilimi ve uygulamaları polimer teknolojisi"),
    "T12106": (1938, "Yüzey işlem ve artık gerilme kaplama teknolojisi"),
    "T13470": (1938, "Yüzey işlem ve kaplamalar"),
    "T11091": (1854, "Ekstraksiyon ve ayırma süreçleri ayırma işlemleri"),
    "T12282": (1899, "Mineral işleme ve öğütme cevher hazırlama"),
    "T10834": (1916, "Kaynak teknikleri ve artık gerilmeler"),
    "T12169": (1942, "Tahribatsız muayene teknikleri malzeme karakterizasyonu"),
    "T11351": (1862, "Kataliz ve hidrodesülfürizasyon katalitik aktivite"),
    "T10967": (1861, "Karbondioksit tutma teknolojileri"),
    "T10850": (1669, "Isı transferi ve kaynama akışkan akışı ve ısı transferi"),
    "T11837": (1953, "Demir ve çelik üretim süreçleri üretim metalurjisi"),
    "T13094": (1897, "Madencilik ve gazlaştırma teknolojileri"),
    "T12898": (1773, "İndüksiyon ısıtma ve invertör teknolojisi güç elektroniği"),
    "T11230": (1791, "Yenilikçi enerji hasat teknolojileri yenilenebilir enerji"),
    "T12201": (2076, "Tarımsal mühendislik ve mekanizasyon ziraat mühendisliği"),
    "T12406": (1888, "Nesnelerin interneti tabanlı araç güvenliği otonom araç sistemleri"),
    "T13790": (1714, "Atık yönetimi ve çevresel etki"),
    "T11372": (1908, "Hidrolik ve pnömatik sistemler akım makinaları"),
    "T10842": (1806, "Demiryolu mühendisliği ve dinamiği inşaat mühendisliği"),
    "T12729": (2964, "Ağaç kökü ve stabilite çalışmaları orman ekosistemleri"),
    "T11687": (1890, "Teleoperasyon ve haptik sistemler tıbbi robotik"),
    "T14304": (2770, "Ulaşım sistemleri ve teknolojisi ulaşım ve lojistik"),
    "T13644": (1880, "Mühendislikte kontrol sistemleri kontrol mühendisliği"),
    "T11583": (1942, "İleri ölçme ve metroloji teknikleri"),
    "T11945": (1669, "Isı transferi mekanizmaları"),
    "T12581": (1915, "Mühendislik yapısal analiz yöntemleri katı mekanik"),
    "T13298": (1784, "Güneş enerjisi sistemleri ve teknolojileri"),
    "T13020": (1669, "Isı transferi ve matematiksel modelleme"),
    "T10188": (2037, "İleri talaşlı işleme ve optimizasyon makine ile işleme"),
    "T12080": (1948, "Enjeksiyon kalıplama süreci polimer teknolojisi"),
    "T13341": (2039, "Bant konveyör sistemleri paketleme ve taşımacılık"),
    "T12139": (1913, "İleri termodinamik sistemler ve motorlar"),
    "T10635": (2008, "Hidrolik kırılma ve rezervuar analizi petrol mühendisliği"),
    "T13213": (1915, "Mekanik hasar analizi ve simülasyon katı mekanik"),
    "T13312": (1942, "Mekanik ve termal özellik analizi"),
    "T11529": (1790, "Soğutma ve iklimlendirme teknolojileri tesisat teknolojisi"),
    "T12425": (1718, "Endüstriyel gaz emisyon kontrolü hava kirliliği ve gaz arıtma"),
    "T11362": (1855, "Membran ayırma ve gaz taşınımı ayırma teknolojileri"),
    "T11138": (1926, "Triboloji ve yağlama mühendisliği"),
    "T11557": (1870, "Yağlayıcılar ve katkı maddeleri petrokimya"),
    "T12371": (1764, "Elektrik kontak performansı cihaz performansı"),
    "T13045": (2028, "Endüstri mühendisliği ve teknolojileri"),
    "T10568": (1913, "Güç ve soğutma sistemlerinin ekserji analizi"),
    "T11774": (1854, "Adsorpsiyon ve soğutma sistemleri ayırma işlemleri"),
    "T12784": (147, "Modüler robotlar ve sürü zekası akıllı robotik"),
    "T13827": (1882, "Mekatronik eğitimi ve uygulamaları"),
    "T13715": (1889, "Enerji hattı denetim robotları saha robotiği"),
    # ---------- Management, Monitoring, Policy and Law
    "T12837": (2510, "Amerikan çevre ve bölge tarihi çevre tarihi"),
    "T12348": (1173, "Kırsal kalkınma ve tarım kırsal ve bölgesel coğrafya"),
    "T13801": (1621, "Kentsel ağaçlandırma peyzaj mimarlığı"),
    "T12922": (896, "İşletme ve ekonomik kalkınma sanayi ekonomisi"),
    "T13729": (1166, "Kore kentsel ve sosyal çalışmaları beşeri coğrafyada kent"),
    "T13920": (1590, "Kentsel planlama ve değerleme kentsel analiz ve geliştirme"),
    "T14408": (1589, "Kıyı yönetimi ve gelişimi kentsel alan yönetimi"),
    "T13654": (1594, "Kentsel planlama ve peyzaj tasarımı kentsel tasarım"),
    "T12883": (1716, "Sürdürülebilir kalkınma ve çevre yönetimi"),
    "T13082": (3012, "Su ve arazi yönetimi tarımsal su yönetimi"),
    "T13432": (1722, "Çevresel sürdürülebilirlik ve teknoloji temiz üretim"),
    "T10535": (2893, "Heyelan ve ilgili tehlikeler jeoloji"),
    "T12414": (1589, "Kıyı ve deniz yönetimi kentsel alan yönetimi"),
    "T12013": (1263, "Sürdürülebilir kalkınma ve çevre politikası"),
    "T12227": (1169, "Çevresel ve sosyal etki değerlendirmesi"),
    "T13756": (1078, "Uluslararası çevre hukuku ve politikaları çevre ve kaynaklar hukuku"),
    "T13058": (3055, "Toprak ve arazi uygunluk analizi toprak etüd ve haritalama"),
    "T14106": (1715, "Çevresel ve sediment kontrolü çevre kirliliği ve önlenmesi"),
    "T12165": (514, "Çevresel sürdürülebilirlik ve eğitim çevre eğitimi"),
    "T14341": (988, "Eğitim, teknoloji ve etik meslek etiği"),
    "T13933": (966, "Whitehead felsefesi 20. yüzyıl felsefesi"),
    "T12652": (1135, "Uluslararası deniz hukuku sorunları okyanus hukuku"),
    "T14372": (516, "Çatışma bölgelerinde çevre araştırması çevresel değerlendirme"),
    "T13438": (517, "Çevre koruma ve yönetimi doğal kaynak yönetimi"),
    "T14452": (1172, "Meksika sosyoekonomik ve çevresel dinamikleri kalkınma coğrafyası"),
    "T13967": (514, "Koruma, ekoloji ve yaban hayatı eğitimi çevre eğitimi"),
    "T13760": (913, "Finans, vergilendirme ve yönetişim kamu ekonomisi"),
    "T14019": (1383, "Sosyoekonomik ve demografik analiz sosyal demografi"),
    "T12467": (3036, "Mera yönetimi ve hayvancılık ekolojisi çayır-mera"),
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

    # Önceki partideki hatalı kaydı düzelt.
    for topic_id, (yaprak_id, gerekce) in DUZELTILEN_HATA.items():
        node = tax.require(yaprak_id)
        kayitlar[topic_id] |= {
            "yeni_leaf_id": yaprak_id,
            "yeni_leaf_tr": node.tr,
            "yeni_yol": " > ".join(node.path_tr[:-1]),
            "gerekce": gerekce,
        }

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
        ", (12) doğrulama turu 5: Philosophy / Mechanical Engineering / Management, Monitoring, Policy and Law."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} yeni düzeltme ({bos} zaten doğruymuş), toplam {len(kayitlar)}")


if __name__ == "__main__":
    main()
