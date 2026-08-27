"""Elle denetim, 6. parti: Biomedical Engineering.

OpenAlex'in bu subfield'i biyomedikal mühendisliğiyle sınırlı değil — altında
süperiletken malzemeler, biyodizel üretimi, lignin kimyası, robot yürüyüşü ve
yüzey katalizi gibi konular var. Bu yüzden `subfield_havuzlari.py`'deki havuz
da (biyomedikal + biyomühendislik + kimya + makine) yetersiz kaldı; kararlar
taksonominin tamamı üzerinden verildi.

Gerçekten biyomedikal olan konularda `Biyomedikal Mühendisliği` L2'sinin
alt yaprakları (Biyomedikal Görüntüleme, Tıbbi Cihazlar, Doku Mühendisliği,
Biyomekanik Mühendisliği...) kullanıldı; geri kalanı ait olduğu mühendislik
ya da fizik dalına taşındı.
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
    # --- gerçekten biyomedikal olanlar
    "T10059": (1692, "Kemik doku mühendisliği malzemeleri doku mühendisliği"),
    "T13280": (1684, "Biyomedikal ve mühendislik eğitimi biyomedikal bilimler ve teknoloji"),
    "T10675": (1697, "Mekanik dolaşım destek cihazları tıbbi cihazlar"),
    "T11190": (1683, "Biyomedikal araştırmada 3B baskı biyofabrikasyon"),
    "T10782": (484, "Kanser teranostiği için nanoplatformlar nanoilaç"),
    "T12386": (1686, "İleri X-ışını ve BT görüntüleme biyomedikal görüntüleme"),
    "T10958": (1686, "Ultrason ve hipertermi uygulamaları biyomedikal görüntüleme"),
    "T11196": (1685, "Girişimsel olmayan yaşamsal bulgu izleme biyomedikal enstrümantasyon"),
    "T11018": (1690, "Alt ekstremite biyomekaniği biyomekanik mühendisliği"),
    "T11023": (1695, "Protez ve rehabilitasyon robotiği rehabilitasyon mühendisliği"),
    "T13752": (1690, "Mekanik ve biyomekanik çalışmaları biyomekanik mühendisliği"),
    "T12015": (1686, "Fotoakustik ve ultrasonik görüntüleme biyomedikal görüntüleme"),
    "T14510": (1686, "Tıbbi görüntüleme ve analiz biyomedikal görüntüleme"),
    "T11569": (1686, "Optik koherens tomografi biyomedikal görüntüleme"),
    "T11739": (1686, "Mikrodalga görüntüleme biyomedikal görüntüleme"),
    "T11932": (1685, "Kablosuz vücut alan ağları biyomedikal enstrümantasyon"),
    "T14189": (1697, "İntravenöz infüzyon teknolojisi tıbbi cihazlar"),
    "T11984": (449, "Anatomi ve tıbbi teknoloji anatomi"),
    "T11393": (1688, "Biyosensörler ve analitik tespit biyomedikal tanı"),
    "T11255": (1688, "Mikroakışkan ve biyoalgılama biyomedikal tanı"),
    "T12740": (1691, "Yürüyüş tanıma biyometri"),
    # --- enerji ve kimya mühendisliği
    "T10171": (1782, "Biyoyakıt üretimi biyokütle enerji sistemleri"),
    "T10088": (1782, "Termokimyasal biyokütle dönüşümü biyokütle enerji sistemleri"),
    "T10507": (1782, "Biyodizel üretimi biyokütle enerji sistemleri"),
    "T11009": (1862, "Biyokütle dönüşümü için kataliz katalitik aktivite"),
    "T11208": (1871, "Lignin ve odun kimyası polimer bilimi ve teknolojileri"),
    "T10402": (1865, "Faz dengeleri ve termodinamik kimyasal reaksiyon"),
    "T12285": (1862, "Yüzey kimyası ve kataliz katalitik aktivite"),
    "T11073": (1869, "Metal ekstraksiyonu ve biyoliç metalleme ve eniyileme"),
    "T12074": (1855, "Membran temelli iyon ayırma ayırma teknolojileri"),
    "T12706": (1872, "Süperkritik su süreçleri su arıtma süreçleri"),
    "T12078": (1715, "Nanomalzemelerle çevresel arıtım çevre kirliliği ve önlenmesi"),
    "T13820": (1873, "SAS yazılım uygulamaları süreç kontrolü ve simülasyonu"),
    # --- akışkanlar ve makine
    "T10104": (1677, "Nanoakışkan akışı ve ısı transferi mikro ve nanoakışkanlar"),
    "T10864": (1679, "Akışkan dinamiği ve karışım temel akışkanlar dinamiği"),
    "T10784": (1911, "Kas aktivasyonu ve elektromiyografi biyomekanik"),
    "T12677": (2185, "Spor dinamiği ve biyomekaniği spor biliminde biyomekanik"),
    "T10822": (1909, "Akustik dalga olguları akustik ve gürültü kontrolü"),
    "T11366": (1915, "Elastisite ve malzeme modellemesi katı mekanik"),
    "T11301": (1926, "İleri yüzey parlatma teknikleri triboloji"),
    "T13552": (1942, "İleri malzeme karakterizasyon teknikleri malzeme karakterizasyonu"),
    "T13267": (1924, "Mekanikte ileri teorik çalışmalar sayısal modelleme ve mekanik"),
    "T10879": (1889, "Robotik lokomosyon ve kontrol saha robotiği"),
    "T10868": (1882, "Yumuşak robotik mekatronik mühendisliği"),
    "T13722": (2032, "Ergonomi ve insan faktörleri üretim ve endüstri mühendisliği"),
    # --- elektronik, nano, malzeme, fizik
    "T11808": (1935, "Süperiletken malzemeler fonksiyonel malzemeler"),
    "T13418": (1770, "Fotokatot ve mikrokanal plakalar fotonik ve elektro-optik cihazlar"),
    "T11667": (1763, "İleri kimyasal sensör teknolojileri elektronik algılayıcılar"),
    "T10338": (1763, "İleri sensör ve enerji hasat malzemeleri elektronik algılayıcılar"),
    "T13928": (1763, "İleri sensör teknolojileri elektronik algılayıcılar"),
    "T10323": (1759, "Analog ve karma sinyal devre tasarımı analog elektronik"),
    "T11160": (1777, "Akustik dalga rezonatörü radyo frekansı mühendisliği"),
    "T10412": (1677, "Mikroakışkan ve kapiler elektroforez mikro ve nanoakışkanlar"),
    "T11407": (1677, "Mikroakışkan ve katalitik teknikler mikro ve nanoakışkanlar"),
    "T10295": (1969, "Plazmonik ve yüzey plazmonu nanofotonik"),
    "T12224": (1968, "Nanofabrikasyon ve litografi teknikleri"),
    "T14089": (1970, "Nanoteknoloji araştırma ve uygulamaları nanomalzemeler"),
    "T12627": (1970, "Grafen ve nanomalzeme uygulamaları nanomalzemeler"),
    "T11272": (1970, "Nanotel sentezi nanomalzemeler"),
    "T12405": (1970, "Manyetik nanoparçacık karakterizasyonu nanomalzemeler"),
    "T13232": (1973, "Lazer ablasyonla nanoparçacık sentezi nanoüretim"),
    "T11582": (1964, "Nanogözenek ve nanokanal taşınımı mikro ve nanosistemler"),
    "T13052": (1964, "Moleküler haberleşme ve nanoağlar mikro ve nanosistemler"),
    "T12050": (1007, "Optik polarizasyon ve elipsometri doğrusal olmayan optik ve spektroskopi"),
    "T11517": (1008, "İleri optik sistem tasarımı fotonik ve optoelektronik"),
    "T11788": (1007, "Doğrusal olmayan optik malzemeler"),
    "T12466": (1060, "Yakın alan optik mikroskopisi yoğun madde görüntüleme"),
    "T11608": (1933, "Dielektrik malzemeler ve aktüatörler elektronik, optik ve manyetik malzemeler"),
    "T12642": (1948, "Polimer temelli tarımsal iyileştirmeler polimer teknolojisi"),
    # --- diğer
    "T13362": (299, "Cıvık mantar ve miksomisetler mikrobiyoloji"),
    "T12391": (159, "Yapay bağışıklık sistemleri yapay yaşam ve karmaşık uyarlanabilir sistemler"),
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
        "(6) Biomedical Engineering."
    )
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} yeni düzeltme, toplam {len(kayitlar)}")


if __name__ == "__main__":
    main()
