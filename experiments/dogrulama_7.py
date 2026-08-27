"""Doğrulama turu, 7. parti: Artificial Intelligence, Aerospace Engineering,
Computer Networks and Communications.

Üçünde de aynı desen: subfield tek bir UKOD L2'ye kilitlendiği için konular o
dalın birkaç yaprağına yığılmış. `Aerospace Engineering` altındaki "Uydu, Uzay
Aracı ve Füze Tasarımı" yaprağı parçacık hızlandırıcılarını, nükleer reaktör
fiziğini ve anten tasarımını topluyordu; `Artificial Intelligence`ın "Bilgi
Temsili ve Akıl Yürütme" yaprağı kuantum hesaplama ve kriptografiyi.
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
    # ---------- Artificial Intelligence
    "T10215": (3, "Semantik web ve ontolojiler bilgi modelleme ve ontolojiler"),
    "T10682": (1775, "Kuantum hesaplama algoritmaları kuantum mühendislik sistemleri"),
    "T10126": (167, "Mantık, programlama ve tip sistemleri programlama dilleri"),
    "T10764": (118, "Mahremiyet koruyucu teknolojiler veri ve bilgi gizliliği"),
    "T13559": (828, "Eğitim teknolojisi sistemleri"),
    "T10237": (111, "Kriptografi ve veri güvenliği bilgi güvenliği ve kriptoloji"),
    "T11273": (98, "Graf sinir ağları nöral ağlar"),
    "T12026": (99, "Açıklanabilir yapay zeka şaşırtmalı makine öğrenimi"),
    "T11574": (48, "Oyunlarda yapay zeka grafikler ve oyunlar"),
    "T10951": (115, "Kriptografik gerçeklemeler ve güvenlik kriptografi"),
    "T12260": (828, "Eğitim teknolojisi ve pedagoji"),
    "T12611": (98, "Sinir ağları ve rezervuar hesaplama nöral ağlar"),
    "T13062": (98, "Bilişsel hesaplama ve ağlar nöral ağlar"),
    "T13567": (828, "Eğitimde yapay zeka ve çoklu ortam"),
    "T13514": (3, "Deneyim temelli bilgi yönetimi bilgi modelleme ve ontolojiler"),
    "T12157": (2886, "Jeokimya ve jeolojik haritalama arama jeokimyası"),
    "T13650": (124, "Hesaplamalı fizik ve Python fizik bilimlerinde bilgi işleme"),
    "T13398": (144, "R ile veri analizi"),
    "T10711": (134, "Sensör ağlarında hedef takibi bilgi çıkarma ve füzyon"),
    "T13018": (2874, "Sismoloji ve deprem çalışmaları jeofizik"),
    "T11901": (1509, "Bayesçi yöntemler ve karışım modelleri istatistik"),
    "T11303": (1509, "Bayesçi modelleme ve nedensel çıkarım istatistik"),
    "T11307": (102, "Alan uyarlaması ve az örnekli öğrenme yarı ve denetimsiz öğrenme"),
    "T13702": (126, "Sağlıkta makine öğrenmesi sağlıkta bilgi işleme"),
    "T12535": (106, "Makine öğrenmesi ve veri sınıflandırma sınıflandırma algoritmaları"),
    "T12072": (104, "Makine öğrenmesi ve algoritmaları"),
    "T11612": (154, "Stokastik gradyan optimizasyonu memnuniyet ve optimizasyon"),
    "T14351": (1509, "İstatistiksel ve hesaplamalı modelleme"),
    "T12814": (1509, "Gauss süreçleri ve Bayesçi çıkarım"),
    "T12131": (1800, "Kablosuz sinyal modülasyon sınıflandırması sinyal işleme"),
    "T12676": (105, "Makine öğrenmesi ve aşırı öğrenme makineleri"),
    "T10020": (1775, "Kuantum bilgi ve kriptografi kuantum mühendislik sistemleri"),
    "T11975": (151, "Evrimsel algoritmalar evrimsel hesaplama"),
    "T10100": (154, "Metasezgisel optimizasyon algoritmaları"),
    "T11269": (61, "Algoritmalar ve veri sıkıştırma hesaplama teorisi"),
    "T11130": (115, "Kodlama teorisi ve kriptografi"),
    "T11902": (749, "Akıllı öğretim sistemleri öğretim teknolojileri"),
    "T10820": (149, "Bulanık mantık ve kontrol sistemleri bulanık hesaplama"),
    "T11276": (1784, "Güneş radyasyonu ve fotovoltaikler güneş enerjisi sistemleri"),
    "T11424": (168, "Hesaplamada güvenlik ve doğrulama resmi yöntemler"),
    "T14381": (2097, "Psikiyatri ve sinirbilim bilişsel sinirbilim"),
    "T13851": (1093, "Hukuk, yapay zeka ve fikri mülkiyet hukuk, bilim ve teknoloji"),
    "T13935": (1880, "Matematiksel kontrol sistemleri kontrol mühendisliği"),
    "T10320": (98, "Sinir ağları ve uygulamaları nöral ağlar"),
    "T10862": (455, "Kanser tespitinde yapay zeka kanser tanısı"),
    "T11512": (140, "Anomali tespiti veri madenciliği"),
    "T12128": (2695, "Hizmet etkileşimlerinde yapay zeka hizmet pazarlaması"),
    "T11689": (99, "Makine öğrenmesinde çekişmeli dayanıklılık"),
    "T10639": (166, "İleri yazılım mühendisliği metodolojileri otomatik yazılım mühendisliği"),
    "T11598": (116, "İnternet trafiği analizi ve güvenli e-oylama sistem ve ağ güvenliği"),
    "T10637": (102, "Kümeleme algoritmaları yarı ve denetimsiz öğrenme"),
    "T14175": (149, "Sezgisel bulanık sistem uygulamaları bulanık hesaplama"),
    "T13623": (571, "Dilbilim ve dil edinimi çocuğun dil edinimi"),
    "T10664": (150, "Duygu analizi ve görüş madenciliği doğal dil işleme"),
    "T12262": (150, "Nefret söylemi ve siber zorbalık tespiti doğal dil işleme"),
    "T11550": (150, "Metin ve belge sınıflandırma"),
    "T12380": (576, "Yazar atfı ve profilleme hesaplamalı dilbilim"),
    "T13629": (576, "Metin okunabilirliği ve sadeleştirme hesaplamalı dilbilim"),
    "T14335": (147, "Eğitsel robotik akıllı robotik"),
    "T12805": (2087, "Bilişsel bilim ve haritalama biliş"),
    "T14064": (2163, "Örgütsel ve çalışan performansı endüstriyel ve örgütsel psikoloji"),
    "T11652": (106, "Dengesiz veri sınıflandırma teknikleri"),
    "T12761": (132, "Veri akışı madenciliği akış ve sensör verileri"),
    # ---------- Aerospace Engineering
    "T11367": (1044, "Parçacık hızlandırıcıları ve demet dinamiği"),
    "T10597": (1979, "Nükleer reaktör fiziği nükleer mühendisliği"),
    "T10069": (1796, "Anten tasarımı ve analizi antenler ve yayılma"),
    "T12019": (1768, "Kalibrasyon ve ölçüm teknikleri elektronikte ölçme"),
    "T10655": (1801, "GNSS konumlandırma uydu haberleşmesi"),
    "T12042": (1801, "Uydu haberleşme sistemleri"),
    "T11946": (1796, "Anten tasarımı ve optimizasyonu"),
    "T10801": (2878, "Sentetik açıklıklı radar uygulamaları jeoinformatik"),
    "T11383": (1796, "İleri anten ve metayüzey teknolojileri"),
    "T10891": (1800, "Radar sistemleri ve sinyal işleme"),
    "T11133": (1888, "İHA uygulamaları ve optimizasyonu otonom araç sistemleri"),
    "T11038": (2878, "İleri SAR görüntüleme teknikleri jeoinformatik"),
    "T12699": (1755, "Elektromanyetik fırlatma ve tahrik mühendislik elektromanyetiği"),
    "T13121": (1796, "Radyo dalgası yayılımı antenler ve yayılma"),
    "T13638": (2088, "İnsan işitsel algısı duyusal süreçler ve algı"),
    "T11619": (1859, "Yanma ve detonasyon süreçleri"),
    "T10626": (1938, "Yüksek sıcaklık kaplama davranışları kaplama teknolojisi"),
    "T11008": (1671, "Jet akışlarında aerodinamik ve akustik aeroakustik"),
    "T12389": (20, "Kızılötesi hedef tespiti görüntü işleme"),
    "T10944": (1908, "Turbomakine performansı ve optimizasyonu akım makinaları"),
    "T12007": (1034, "Aerodinamikte plazma ve akış kontrolü plazma fiziği"),
    "T10680": (1788, "Rüzgar enerjisi araştırma ve geliştirme"),
    "T11489": (1600, "Hava trafik yönetimi ulaşım planlaması"),
    "T12081": (1668, "Aerodinamik ve akışkanlar dinamiği"),
    "T13855": (1880, "Havacılık ve kontrol sistemleri kontrol mühendisliği"),
    "T12158": (1880, "Güdüm ve kontrol sistemleri"),
    "T11096": (1671, "Aeroelastisite ve titreşim kontrolü akışkan-yapı etkileşimi"),
    "T13257": (1880, "Havacılık sistemlerinde ileri kontrol ve stabilizasyon"),
    "T10191": (1889, "Robotik ve sensör tabanlı konumlandırma saha robotiği"),
    "T11325": (1763, "Ataletsel sensör ve seyrüsefer elektronik algılayıcılar"),
    "T11170": (1911, "Biyomimetik uçuş ve tahrik biyomekanik"),
    "T13371": (1287, "Askeri savunma sistemleri analizi savunma çalışmaları"),
    "T10670": (1934, "Alüminyum alaşım mikroyapı özellikleri fiziksel metalurji"),
    "T12560": (1979, "Nükleer mühendislik termal-hidroliği"),
    # ---------- Computer Networks and Communications
    "T10715": (36, "Dağıtık ve paralel hesaplama sistemleri paralel ve dağıtık sistemler"),
    "T10080": (1798, "Enerji verimli kablosuz sensör ağları"),
    "T10317": (143, "İleri veritabanı sistemleri ve sorgular"),
    "T10772": (34, "Dağıtık sistemler ve hata toleransı güvenilir sistemler"),
    "T12203": (29, "Mobil ajan tabanlı ağ yönetimi ağ oluşturma ve iletişim"),
    "T11181": (141, "İleri veri depolama teknolojileri veri modelleri ve depolama"),
    "T10575": (1798, "Kablosuz haberleşme ağları"),
    "T10138": (29, "Ağ trafiği ve tıkanıklık kontrolü"),
    "T10246": (1795, "Mobil ad hoc ağlar ağ mühendisliği"),
    "T10249": (156, "Dağıtık kontrol çok ajanlı sistemler otonom ajanlar"),
    "T10796": (1798, "İşbirlikli haberleşme ve ağ kodlama"),
    "T10742": (31, "Eşler arası ağ teknolojileri dağıtılmış sistemler"),
    "T11596": (154, "Kısıt sağlama ve optimizasyon memnuniyet ve optimizasyon"),
    "T11478": (40, "Önbellekleme ve içerik dağıtımı uç nokta hesaplama"),
    "T14353": (132, "Veri analizi için kablosuz sensör ağları akış ve sensör verileri"),
    "T10579": (1798, "Bilişsel radyo ağları ve spektrum algılama"),
    "T11896": (1795, "Fırsatçı ve gecikmeye dayanıklı ağlar"),
    "T12288": (154, "Optimizasyon ve arama problemleri"),
    "T11321": (1802, "Hata düzeltme kodları veri iletişimleri"),
    "T11504": (116, "İleri kimlik doğrulama protokolleri sistem ve ağ güvenliği"),
    "T13748": (1509, "İleri istatistiksel modelleme teknikleri"),
    "T12879": (132, "Dağıtık sensör ağları ve tespit algoritmaları"),
    "T13553": (1802, "Bilgi yaşı optimizasyonu veri iletişimleri"),
    "T10400": (116, "Ağ güvenliği ve saldırı tespiti"),
    "T12564": (1763, "Sensör teknolojisi ve ölçüm sistemleri"),
    "T10273": (40, "Nesnelerin interneti ve uç/sis bilişim"),
    "T10714": (1795, "Yazılım tanımlı ağlar ve 5G ağ mühendisliği"),
    "T13836": (828, "Eğitim araştırması ve pedagojisi eğitim teknolojisi"),
    "T13983": (116, "Siber güvenlik ve bilgi sistemleri"),
    "T14455": (828, "Teknoloji ve eğitim sistemleri"),
    "T13693": (39, "Akıllı sistemler ve makine öğrenmesi siberfizik sistemler"),
    "T13807": (674, "Kültürel içgörüler ve dijital etkiler kültürel çalışmalar"),
    "T13745": (669, "Medya ve dijital iletişim yeni medya"),
    "T11187": (1561, "Doğrusal olmayan dinamikler ve örüntü oluşumu dinamik sistemler"),
    "T10829": (1761, "Ara bağlantı ağları ve sistemleri dijital işlemci mimarileri"),
    "T12801": (1798, "Bluetooth ve kablosuz haberleşme teknolojileri"),
    "T11347": (98, "Sinir ağı kararlılığı ve senkronizasyonu nöral ağlar"),
    "T12216": (29, "Ağ zaman senkronizasyon teknolojileri"),
    "T12127": (169, "Yazılım sistem performansı ve güvenilirliği yazılım kalitesi"),
    "T11158": (1795, "Kablosuz ağlar ve protokoller ağ mühendisliği"),
    "T11498": (116, "Kablosuz sensör ağlarında güvenlik"),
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
        ", (14) doğrulama turu 7: Artificial Intelligence / Aerospace Engineering / Computer Networks."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} yeni düzeltme ({bos} zaten doğruymuş), toplam {len(kayitlar)}")


if __name__ == "__main__":
    main()
