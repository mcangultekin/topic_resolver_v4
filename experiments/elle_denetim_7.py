"""Elle denetim, 7. parti: Electrical and Electronic Engineering.

Bu subfield tek bir L2'ye ("Elektrik Mühendisliği") kilitlendiği için 117
konunun tamamı o dalın 12 yaprağına sıkıştırılmıştı. Sonuç: kablosuz
haberleşme konuları "Elektrik Enerjisi Taşıma, Şebeke ve Sistemleri"ne, yarı
iletken cihazlar "Yüksek Gerilim"e, lazer teknolojileri "Aydınlatma"ya
düşüyordu.

Konular gerçek dallarına dağıtıldı: İletişim Mühendisliği, Elektronik ve
Sensörler, Nanoteknoloji, Malzeme Mühendisliği, Fizik, Bilgi İşleme.
Gerçekten elektrik güç sistemleriyle ilgili olanların mevcut eşleşmesi
korundu (listeye alınmadı).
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
    # --- haberleşme
    "T10125": (1798, "İleri kablosuz haberleşme teknikleri"),
    "T11458": (1798, "İleri kablosuz haberleşme teknolojileri"),
    "T11409": (1798, "Kablosuz ağ optimizasyonu"),
    "T10148": (1798, "MIMO sistem optimizasyonu kablosuz haberleşme"),
    "T10936": (1796, "Milimetrik dalga yayılımı antenler ve yayılma"),
    "T12024": (1798, "Ultra geniş bant haberleşme"),
    "T12791": (1798, "Tam çift yönlü kablosuz haberleşme"),
    "T10232": (1797, "Optik ağ teknolojileri fiber optik haberleşme"),
    "T10847": (1797, "İleri optik ağ teknolojileri fiber optik haberleşme"),
    "T10767": (1797, "İleri fotonik haberleşme sistemleri fiber optik haberleşme"),
    "T10851": (1797, "Optik kablosuz haberleşme"),
    "T12146": (1802, "Güç hattı haberleşmesi veri iletişimleri"),
    "T11797": (1800, "Graf teorisi ve CDMA sistemleri sinyal işleme"),
    "T13816": (1800, "İleri sinyal işleme teknikleri"),
    "T10651": (1795, "IPv6, mobilite ve ağ güvenliği ağ mühendisliği"),
    "T10761": (1795, "Araçlar arası ad hoc ağlar ağ mühendisliği"),
    "T12079": (1795, "Nesnelerin interneti ağları ve protokolleri ağ mühendisliği"),
    "T10326": (1801, "İç ve dış mekan konumlandırma uydu haberleşmesi"),
    "T10964": (116, "Kablosuz haberleşme güvenliği sistem ve ağ güvenliği"),
    "T13436": (1801, "Uzay teknolojisi ve uygulamaları uydu haberleşmesi"),
    # --- elektronik ve yarı iletken
    "T10472": (1779, "Yarı iletken malzeme ve cihazlar"),
    "T10558": (1776, "Yarı iletken cihaz ve devrelerdeki gelişmeler mikroelektronik"),
    "T10361": (1779, "Silisyum karbür yarı iletken teknolojileri"),
    "T10623": (1779, "İnce film transistör teknolojileri yarı iletkenler"),
    "T14117": (1764, "Tümdevre ve yarı iletken arıza analizi"),
    "T10363": (1778, "Düşük güçlü VLSI tasarımı sayısal tasarım"),
    "T11522": (1778, "VLSI ve FPGA tasarım teknikleri sayısal tasarım"),
    "T13292": (1772, "Gömülü sistemler ve FPGA uygulamaları"),
    "T13420": (1772, "Arduino ve nesnelerin interneti uygulamaları gömülü sistemler"),
    "T10187": (1777, "Radyo frekansı tümdevre tasarımı"),
    "T11248": (1777, "İleri güç yükselteci tasarımı radyo frekansı mühendisliği"),
    "T11417": (1759, "PLL ve VCO teknolojileri analog elektronik"),
    "T11527": (1776, "3B tümdevre ve TSV teknolojileri mikroelektronik"),
    "T10460": (1776, "Elektronik paketleme ve lehimleme mikroelektronik"),
    "T11005": (1764, "Elektronikte radyasyon etkileri cihaz performansı"),
    "T12495": (1764, "Elektronikte elektrostatik boşalma cihaz performansı"),
    "T10502": (1761, "İleri bellek ve sinirsel hesaplama dijital işlemci mimarileri"),
    "T10369": (1966, "İleri MEMS ve NEMS teknolojileri nanoelektromekanik sistemler"),
    "T11992": (1763, "CCD ve CMOS görüntü sensörleri elektronik algılayıcılar"),
    "T10461": (1763, "Gaz algılayan nanomalzemeler ve sensörler"),
    "T10212": (1763, "Elektrokimyasal sensörler ve biyosensörler"),
    "T12300": (1768, "İleri elektriksel ölçme teknikleri elektronikte ölçme"),
    "T14257": (1768, "İleri ölçme ve tespit yöntemleri elektronikte ölçme"),
    "T11607": (1768, "Mikrodalga ve dielektrik ölçme teknikleri"),
    "T10262": (1777, "Mikrodalga mühendisliği ve dalga kılavuzları"),
    "T12692": (1763, "Manyetik alan sensörü teknikleri elektronik algılayıcılar"),
    # --- optik ve fotonik
    "T12760": (1009, "Lazer tasarımı ve uygulamaları lazerler ve kuantum elektroniği"),
    "T11127": (1009, "Katıhal lazer teknolojileri"),
    "T14158": (1009, "Optik sistemler ve lazer teknolojisi"),
    "T11429": (1008, "Yarı iletken lazerler ve optik cihazlar fotonik"),
    "T10299": (1770, "Fotonik ve optik cihazlar"),
    "T10846": (1797, "Fotonik kristal ve fiber optik"),
    "T10205": (1763, "İleri fiber optik sensörler elektronik algılayıcılar"),
    "T10611": (1965, "Organik ışık yayan diyotlar moleküler ve organik elektronik"),
    "T10045": (1965, "Organik elektronik ve fotovoltaikler"),
    "T12510": (1933, "Manyeto-optik özellikler elektronik, optik ve manyetik malzemeler"),
    "T10752": (1010, "Terahertz teknolojisi ve uygulamaları terahertz fiziği"),
    # --- malzeme ve nano
    "T10018": (1935, "Batarya malzemelerindeki gelişmeler fonksiyonel malzemeler"),
    "T10281": (1935, "İleri batarya malzeme ve teknolojileri"),
    "T11690": (1935, "İleri batarya teknolojileri araştırması"),
    "T10409": (1857, "Yakıt hücreleri elektrokimyasal enerji depolama"),
    "T10247": (1971, "Perovskit malzemeler ve uygulamaları nanometroloji"),
    "T10590": (1929, "Kalkojenit yarı iletken ince filmler bileşik yarı iletkenler"),
    "T11637": (1929, "İleri yarı iletken dedektör ve malzemeler"),
    "T10913": (1965, "Moleküler bağlantılar ve nanoyapılar organik elektronik"),
    "T11523": (1973, "Nanomalzemeler ve baskı teknolojileri nanoüretim"),
    "T12808": (1933, "Ferroelektrik ve negatif kapasitans cihazlar"),
    "T12155": (1943, "Mikrodalga dielektrik seramik sentezi seramikler"),
    "T13251": (1942, "Malzemelerin elektriksel ve termal özellikleri karakterizasyon"),
    "T14382": (1938, "Elektroforetik biriktirme kaplama teknolojisi"),
    "T11200": (1938, "Elektrodepozisyon ve akımsız kaplama"),
    # --- fizik
    "T10781": (1034, "Plazma tanılama ve uygulamaları plazma fiziği"),
    "T10559": (1044, "Parçacık hızlandırıcılar ve serbest elektron lazerleri"),
    "T11263": (1755, "Elektromanyetik simülasyon ve sayısal yöntemler"),
    "T11851": (1755, "Elektromanyetik uyumluluk ve ölçüm"),
    "T11444": (1755, "Elektromanyetik uyumluluk ve gürültü bastırma"),
    "T12776": (1674, "Elektrohidrodinamik ve akışkanlar dinamiği çoklu fizik akışları"),
    "T12452": (1677, "Elektroıslatma ve mikroakışkan teknolojileri"),
    # --- diğer mühendislik / bilişim
    "T10768": (1997, "Elektrikli araçlar ve altyapı otomotiv mühendisliği"),
    "T12222": (39, "Nesnelerin interneti tabanlı akıllı ev siberfizik sistemler"),
    "T13918": (39, "İleri veri ve nesnelerin interneti teknolojileri"),
    "T12238": (32, "Yeşil bilişim ve sürdürülebilirlik enerji tasarruflu hesaplama"),
    "T11451": (1918, "İleri talaşlı imalat ve optimizasyon makine mühendisliğinde optimizasyon"),
    "T12163": (1718, "Aerosol filtrasyonu ve elektrostatik çöktürücüler gaz arıtma"),
    "T13046": (1723, "Elektrokinetik toprak arıtımı toprak kirliliği ve kontrolü"),
    "T11778": (1686, "Elektriksel ve biyoempedans tomografi biyomedikal görüntüleme"),
    "T10740": (1788, "Rüzgar türbini kontrol sistemleri rüzgar enerjisi sistemleri"),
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

    yeni = 0
    for topic_id, (yaprak_id, gerekce) in KARARLAR.items():
        if topic_id in kayitlar:
            raise SystemExit(f"{topic_id} önceki partide karara bağlanmış")
        topic = catalog.require(topic_id)
        node = tax.require(yaprak_id)
        if not node.is_leaf:
            raise SystemExit(f"{yaprak_id} yaprak değil: {node.tr}")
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

    mevcut["_aciklama"] = (
        "OpenAlex topic -> UKOD yaprak köprüsündeki elle düzeltmeler. "
        "data/raw/ukod_bridge_level3.json'un üzerine uygulanır; ham dosya "
        "değiştirilmez. Partiler: (1) sim<0.50, (2) Rheumatology/Dermatology/"
        "Nutrition/Hepatology/Oral Surgery, (3) Infectious Diseases/Health/"
        "Physiology, (4) Epidemiology/Pulmonary, (5) Neurology/Surgery, "
        "(6) Biomedical Engineering, (7) Electrical and Electronic Engineering."
    )
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} yeni düzeltme, toplam {len(kayitlar)}")


if __name__ == "__main__":
    main()
