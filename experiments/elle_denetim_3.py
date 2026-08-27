"""Elle denetim, 3. parti: Infectious Diseases, Health, Physiology.

Yöntem 2. parti ile aynı: havuz düzeltmesi doğru yaprağı erişilebilir kılıyor,
seçim elle yapılıyor. Mevcut eşleşmesi zaten savunulabilir olan topic'ler
listeye alınmadı (ör. "Adenosine and Purinergic Signaling" -> Sinyal İletimi).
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
    # --- Infectious Diseases
    "T10038": (420, "Tüberküloz bulaşıcı hastalık"),
    "T10082": (446, "HIV/AIDS cinsel yolla bulaşan hastalık"),
    "T10118": (504, "SARS-CoV-2 tıbbi viroloji"),
    "T10195": (498, "Stafilokokta antimikrobiyal direnç tıbbi bakteriyoloji"),
    "T10150": (502, "Antifungal direnç tıbbi mikoloji"),
    "T10041": (420, "COVID-19 klinik çalışmaları bulaşıcı hastalık"),
    "T10976": (504, "Viral gastroenterit tıbbi viroloji"),
    "T11288": (498, "Clostridium türleri tıbbi bakteriyoloji"),
    "T10526": (446, "HIV/AIDS ilaç geliştirme cinsel yolla bulaşan hastalık"),
    "T12047": (504, "Viral enfeksiyonlar ve vektörler tıbbi viroloji"),
    "T12107": (420, "Cüzzam bulaşıcı hastalık"),
    "T11702": (503, "Paraziter hastalıklar tıbbi parazitoloji"),
    "T11581": (504, "Viral salgınlar tıbbi viroloji"),
    "T11000": (2213, "Sağlık kurumlarında enfeksiyon kontrolü koruyucu sağlık hizmeti"),
    "T12116": (421, "Deri hastalıkları ve infestasyonları dermatoloji"),
    "T11754": (430, "SARS-CoV-2 tespiti ve testi klinik mikrobiyoloji"),
    "T12297": (433, "Otolaringoloji ve enfeksiyonlar kulak burun boğaz"),
    "T13201": (420, "Enfeksiyöz ensefalitler bulaşıcı hastalık"),
    "T12914": (420, "Bulaşıcı hastalık olgu sunumları bulaşıcı hastalık"),
    # --- Health (OpenAlex'te muğlak bir subfield; konular sağlıkla sınırlı değil)
    "T10380": (2218, "Partner ve aile içi şiddet yaralanmayı önleme"),
    "T10235": (2216, "Sağlık eşitsizlikleri sağlıkta hakkaniyet"),
    "T10509": (2132, "Din, maneviyat ve psikoloji din psikolojisi"),
    "T10348": (2216, "Yerli halkların sağlığı ve hakları sağlıkta hakkaniyet"),
    "T14226": (1109, "Göç, ırkçılık ve insan hakları göç ve mülteci hukuku"),
    "T12027": (2214, "Sağlık eğitiminde sosyal medya sağlığın geliştirilmesi"),
    "T14265": (2198, "Sosyal ve davranışsal çalışmalar davranışsal epidemiyoloji"),
    "T13633": (2215, "Halk sağlığı ve sosyal eşitsizlikler sağlığın sosyal belirleyicileri"),
    "T13974": (2284, "Sağlık, eğitim ve yaşlanma yaşlı bakımı"),
    "T13635": (940, "Felsefe ve eğitim pedagojisi eğitim felsefesi"),
    "T14168": (2219, "İş sağlığı ve küresel adalet çevre sağlığı"),
    "T13524": (1202, "Venezuela göçü ve toplum demografideki göç"),
    # --- Physiology
    "T12267": (474, "Diyet ve metabolizma metabolik tıp"),
    "T10051": (413, "Astım ve solunum hastalıkları"),
    "T10397": (424, "Yaşlanmada beslenme ve sağlık geriatri"),
    "T11457": (474, "Yağ dokusu ve metabolizma metabolik tıp"),
    "T10086": (469, "Alzheimer nörolojik hastalık"),
    "T10155": (494, "Nitrik oksit ve endotelin damar fizyolojisi; sistem fizyolojisi"),
    "T11505": (2989, "Sucul türlerde üreme biyolojisi su ürünleri"),
    "T10196": (417, "Ağrı mekanizmaları ve tedavisi"),
    "T10352": (2181, "Fiziksel aktivite ve sağlık"),
    "T10863": (433, "Ses ve konuşma bozuklukları kulak burun boğaz"),
    "T13417": (983, "Biyomedikal etik ve düzenleme biyoetik"),
    "T12005": (493, "Uzay uçuşunun biyolojiye etkisi insan biyofiziği"),
    "T13551": (3068, "Hayvanlarda biyokimyasal etkiler veteriner biyokimya"),
    "T10945": (444, "Lizozomal depo hastalıkları tıbbi genetik"),
    "T11521": (362, "Tükürük bezi hastalıkları oral tıp ve patoloji"),
    "T11109": (494, "Termoregülasyon sistem fizyolojisi"),
    "T12279": (2183, "Vücut kompozisyonu ölçümü kinantropometri"),
    "T12976": (1048, "Manyetik ve elektromanyetik etkiler biyofizik"),
    "T13044": (493, "Biyoalan etkileri ve biyofizik insan biyofiziği"),
    "T12745": (307, "Diyetin sağlığa etkileri beslenme bilimi"),
    "T11909": (411, "Histiyositik bozukluklar hematoloji"),
    "T14344": (469, "Hıçkırık refleks yayı nörolojik"),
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
            raise SystemExit(f"{yaprak_id} yaprak değil")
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
        "değiştirilmez. 1. parti: sim < 0.50 olan 75 eşleşme. 2. parti: "
        "Rheumatology, Dermatology, Nutrition and Dietetics, Hepatology, Oral Surgery. "
        "3. parti: Infectious Diseases, Health, Physiology."
    )
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} yeni düzeltme, toplam {len(kayitlar)}")


if __name__ == "__main__":
    main()
