"""Doğrulama turu, 6. parti: Computational Mechanics, Analytical Chemistry ve
Sociology and Political Science'ın kalan iki yığını.

`Sociology and Political Science` v2'de zaten elle açılmıştı (224 konu, 87
yaprak) — burada yalnızca artakalan iki mıknatıs ele alındı: "Sosyal
Politikada Bölgesel Gelişme ve Küreselleşme" (23) ve "Yoksulluk, Kapsayıcılık
ve Refah" (15). İkisi de sosyolojinin farklı alt dallarına, bölge
çalışmalarına ve iktisada dağıldı.

Adı bir konu bütünlüğü ifade etmeyen konular (ör. "Diverse Scientific and
Engineering Research", "Extenics and Innovation Methods") listeye alınmadı:
hiçbir UKOD yaprağı doğru değil, mevcut hâlleri korundu.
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
    # ---------- Computational Mechanics
    "T10360": (1680, "Türbülanslı akışlar"),
    "T10553": (1859, "Yanma ve alev dinamiği enerji ve yakmada termal süreçler"),
    "T12166": (1065, "İyon-yüzey etkileşimleri yoğun maddenin yüzey özellikleri"),
    "T10615": (1876, "Granüler akış ve akışkan yataklar toz ve parçacık teknolojisi"),
    "T11694": (1670, "Akışkan dinamiği simülasyonları hesaplamalı akışkanlar dinamiği"),
    "T10500": (1800, "Seyrek ve sıkıştırmalı algılama sinyal işleme"),
    "T11751": (1670, "Lattice Boltzmann simülasyonları hesaplamalı yöntemler"),
    "T13951": (1668, "Akışkan dinamiği ve aerodinamik"),
    "T10719": (21, "3B şekil modelleme hesaplamalı görüntüleme"),
    "T12304": (1669, "Işınımla ısı transferi"),
    "T11382": (1669, "Akışkan dinamiği ve ısı transferi"),
    "T11233": (1800, "Uyarlamalı filtreleme sinyal işleme"),
    "T12540": (1854, "Siklon ayırıcılar ayırma işlemleri"),
    "T13965": (1944, "Lazer ve termal şekillendirme malzeme üretim teknolojileri"),
    "T12850": (1440, "Alan-akış fraksiyonlama separasyon bilimi"),
    "T12063": (1669, "Gözenekli ortamda ısı ve kütle transferi"),
    "T12567": (1669, "Süperkritik akışkanlarda ısı transferi"),
    "T10732": (1944, "Lazerle malzeme işleme"),
    "T13049": (1942, "Yüzey pürüzlülüğü ve optik ölçüm malzeme karakterizasyonu"),
    "T10173": (1670, "Hesaplamalı akışkanlar dinamiği ve aerodinamik"),
    "T14252": (1853, "Su ve atıksu arıtma"),
    # ---------- Analytical Chemistry
    "T13079": (3051, "Bitkilerde ağır metaller bitki besleme ve toprak verimliliği"),
    "T11630": (1870, "Petrol işleme ve analizi petrokimya"),
    "T13128": (1440, "Doğal ürünlerde kromatografi separasyon bilimi"),
    "T13325": (1436, "Boya analizi ve toksisitesi enstrümantal yöntemler"),
    "T11460": (377, "İlaçlarda analitik yöntemler eczacılıkta analitik kimya"),
    # ---------- Sociology: "Sosyal Politikada Bölgesel Gelişme ve Küreselleşme"
    "T11475": (1372, "Fransız kent ve toplum çalışmaları kent sosyolojisi"),
    "T13888": (1345, "Sosyal politikalar ve aile aile sosyolojisi"),
    "T13491": (1381, "Sosyal ve siyasal meseleler siyaset sosyolojisi"),
    "T13560": (1415, "MENA bölgesinde sosyoekonomik kalkınma Ortadoğu çalışmaları"),
    "T13915": (2215, "Brezilya'da halk sağlığı sağlığın sosyal belirleyicileri"),
    "T13103": (1415, "Orta Doğu siyaseti ve toplumu"),
    "T13692": (1365, "İtalya'da toplumsal sorunlar ve göç göç sosyolojisi"),
    "T11120": (1370, "Kâr amacı gütmeyen sektör ve gönüllülük iş ve örgüt sosyolojisi"),
    "T12785": (1426, "Hong Kong ve Tayvan siyaseti Uzakdoğu çalışmaları"),
    "T13228": (1409, "Asya'da sosyoekonomik kalkınma Asya toplumu çalışmaları"),
    "T13078": (1408, "Şili ve Latin Amerika'da siyasal dinamikler Amerika çalışmaları"),
    "T12609": (1408, "Latin Amerika sosyo-politik dinamikleri"),
    "T11239": (1385, "Sosyal sermaye ve ağlar sosyal teori"),
    "T13055": (2195, "Küresel güvenlik ve halk sağlığı başlıca küresel hastalık yükleri"),
    "T13428": (1288, "Anarşizm ve radikal siyaset siyasal akımlar"),
    "T14440": (1397, "Yaşam kalitesi ölçümü yaşam kalitesi sosyolojisi"),
    "T14476": (2271, "Ruh sağlığı ve iyi oluş ruh sağlığı hizmetleri"),
    "T13617": (1354, "Latin Amerika'da toplumsal cinsiyet ve şiddet cinsiyet sosyolojisi"),
    "T14383": (1372, "Küresel kalkınma ve kentleşme kent sosyolojisi"),
    "T13631": (2518, "Küresel tarih, siyaset ve ideoloji küresel ve dünya tarihi"),
    "T13835": (1359, "Eğitimsel, sosyal ve siyasal meseleler eğitim sosyolojisi"),
    "T14253": (1408, "Latin Amerika sosyal bilimi Amerika çalışmaları"),
    "T14077": (1350, "Sosyo-politik ve teknolojik meseleler bilim ve teknoloji sosyolojisi"),
    # ---------- Sociology: "Yoksulluk, Kapsayıcılık ve Refah"
    "T13456": (1357, "Din, toplum ve kalkınma din sosyolojisi"),
    "T11743": (894, "Politik ekonomi ve Marksizm"),
    "T13360": (1368, "Ekonomik ve sosyal meseleler iktisat sosyolojisi"),
    "T10446": (1363, "Gelir, yoksulluk ve eşitsizlik eşitsizlik sosyolojisi"),
    "T13035": (1114, "İnsan hakları ve kalkınma yurtiçi insan hakları hukuku"),
    "T13614": (1382, "Sosyal ve ekonomik dayanışma sosyal değişim"),
    "T11042": (1269, "Yolsuzluk ve ekonomik kalkınma kamu yönetimi"),
    "T12969": (1368, "Ekonomik ve sosyal kalkınma iktisat sosyolojisi"),
    "T14473": (1409, "Hindistan'da sosyal ve ekonomik kalkınma Asya toplumu çalışmaları"),
    "T13032": (2213, "COVID-19 önleme ve etkisi koruyucu sağlık hizmetleri"),
    "T12259": (2216, "Çevresel adalet ve sağlık eşitsizlikleri sağlıkta hakkaniyet"),
    "T12088": (1359, "Kuşaklararası ve eğitimsel eşitsizlik eğitim sosyolojisi"),
    "T13687": (885, "Ekstraktivizm ve sosyoekonomik meseleler doğal kaynaklar ekonomisi"),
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
        ", (13) doğrulama turu 6: Computational Mechanics / Analytical Chemistry / Sociology artık yığınları."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} yeni düzeltme ({bos} zaten doğruymuş), toplam {len(kayitlar)}")


if __name__ == "__main__":
    main()
