"""Elle denetim, 4. parti: Epidemiology ve Pulmonary and Respiratory Medicine.

Bu iki subfield OpenAlex'te adının ima ettiği işi görmüyor: `Epidemiology`
altında epidemiyoloji yöntemi değil klinik hastalık konuları duruyor,
`Pulmonary and Respiratory Medicine` altında prostat kanserinden böbrek taşına
kadar solunumla ilgisiz konular var. İkisinin de tek bir UKOD L2'sine
kilitlenmesi bu yüzden en yıkıcı sonuçları veriyordu ("Multimorbidite" tek
başına 30'dan fazla konu topluyordu).

Mevcut eşleşmesi zaten doğru olanlar listeye alınmadı.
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
    # --- Epidemiology
    "T10351": (423, "Karaciğer hastalığı tanı ve tedavisi hepatoloji"),
    "T11290": (509, "Erken doğum ve koryoamniyonit kadın hastalıkları ve doğum"),
    "T10340": (504, "Hepatit B virüsü tıbbi viroloji"),
    "T10146": (326, "Serviks kanseri ve HPV jinekolojik onkoloji"),
    "T10167": (504, "İnfluenza virüsü tıbbi viroloji"),
    "T10300": (342, "Doğuştan kalp hastalıkları çocuk kardiyolojisi"),
    "T10227": (469, "Akut iskemik inme nörolojik hastalık"),
    "T11316": (498, "Mycobacterium araştırmaları tıbbi bakteriyoloji"),
    "T10043": (2145, "Madde kötüye kullanımı tedavisi madde bağımlılığı"),
    "T10658": (436, "Kemik kırıkları ortopedi"),
    "T10625": (504, "Herpesvirüs enfeksiyonları tıbbi viroloji"),
    "T12935": (2279, "Sağlık sistemleri ve halk sağlığı sağlık yönetimi"),
    "T10218": (447, "Sepsis tanı ve tedavisi yoğun bakım"),
    "T10890": (503, "Trypanosoma türleri tıbbi parazitoloji"),
    "T11243": (504, "Solunum yolu viral enfeksiyonları tıbbi viroloji"),
    "T10979": (2217, "Emzirme uygulamaları toplum çocuk sağlığı"),
    "T11253": (421, "Tırnak hastalıkları dermatoloji"),
    "T10654": (413, "Pnömoni ve solunum yolu enfeksiyonları solunum hastalıkları"),
    "T10416": (318, "Travmatik beyin hasarı beyin ve sinir cerrahisi"),
    "T10981": (504, "Sitomegalovirüs tıbbi viroloji"),
    "T11135": (504, "Viroloji ve viral hastalıklar tıbbi viroloji"),
    "T10381": (395, "Oftalmoloji ve görme bozukluğu göz hastalıkları"),
    "T11232": (445, "İdrar yolu enfeksiyonları üroloji"),
    "T11037": (502, "Mantar enfeksiyonları tıbbi mikoloji"),
    "T10528": (474, "Adipokinler ve metabolik hastalıklar metabolik tıp"),
    "T10587": (204, "Otofaji hücre ölümü ve proliferasyonu"),
    "T11551": (412, "İnfektif endokardit kardiyoloji"),
    "T11251": (318, "Meningiom ve schwannom beyin ve sinir cerrahisi"),
    "T11422": (328, "Yanık yaralanması plastik ve rekonstrüktif cerrahi"),
    "T12369": (502, "Pneumocystis pnömonisi tıbbi mikoloji"),
    "T11724": (441, "İnflamatuvar miyopatiler romatoloji"),
    "T11860": (2203, "HIV, madde kullanımı ve cinsel risk sosyal epidemiyoloji"),
    "T12328": (406, "Otoimmün ve inflamatuvar bozukluklar otoimmünite"),
    "T14078": (457, "Çoklu ve ikincil primer kanserler katı tümörler"),
    "T13569": (423, "Mikroskobik kolit gastroenteroloji"),
    "T12951": (498, "Burkholderia ve melioidoz tıbbi bakteriyoloji"),
    "T12569": (469, "Huzursuz bacak sendromu nörolojik hastalık"),
    # --- Pulmonary and Respiratory Medicine
    "T10143": (413, "KOAH solunum hastalıkları"),
    "T10549": (339, "Yenidoğan solunum sağlığı çocuk göğüs hastalıkları"),
    "T10322": (447, "Solunum desteği ve mekanik ventilasyon yoğun bakım"),
    "T10543": (445, "Prostat kanseri üroloji"),
    "T10202": (425, "Akciğer kanseri göğüs hastalıkları"),
    "T10417": (425, "Akciğer kanseri mutasyonları göğüs hastalıkları"),
    "T10816": (469, "Serebrovasküler ve karotis hastalıkları nörolojik"),
    "T10124": (445, "Prostat kanseri tanısı üroloji"),
    "T10518": (423, "Safra kesesi ve safra yolu hastalıkları gastroenteroloji"),
    "T11260": (433, "Trakea ve hava yolu bozuklukları kulak burun boğaz"),
    "T13759": (440, "Tıbbi görüntüleme ve patoloji radyoloji"),
    "T10728": (413, "Pulmoner hipertansiyon solunum hastalıkları"),
    "T10665": (413, "Kistik fibroz ağırlıklı olarak solunum tutulumlu"),
    "T10606": (445, "Böbrek taşı ve ürolitiazis üroloji"),
    "T10870": (425, "İnterstisyel akciğer hastalıkları göğüs hastalıkları"),
    "T11361": (443, "Dijital radyografi ve meme görüntüleme tanı radyografisi"),
    "T11176": (461, "Radyoterapi ve dozimetri"),
    "T11356": (425, "Plevral ve pulmoner hastalıklar göğüs hastalıkları"),
    "T11026": (427, "Mesleki ve çevresel akciğer hastalıkları iş ve meslek hastalıkları"),
    "T10697": (441, "Vaskülitler romatoloji"),
    "T10618": (327, "Aort hastalıkları kalp ve damar cerrahisi"),
    "T13176": (442, "Kış sporu yaralanmaları spor hekimliği"),
    "T11651": (385, "İnhalasyon ve solunum yoluyla ilaç taşınması ilaç dağıtım teknolojileri"),
    "T10983": (327, "Aort anevrizması onarımı kalp ve damar cerrahisi"),
    "T12067": (434, "Renal ve vasküler patolojiler nefroloji"),
    "T11967": (422, "Elektrolit ve hormonal bozukluklar endokrinoloji"),
    "T11297": (454, "Ferroptoz ve kanser prognozu kanser hücre biyolojisi"),
    "T11721": (411, "Kan özellikleri ve pıhtılaşma hematoloji"),
    "T12418": (413, "Solunum ve öksürük araştırmaları solunum hastalıkları"),
    "T10957": (431, "Fotodinamik tedavi klinik onkoloji"),
    "T11487": (2218, "Otomotiv ve insan yaralanma biyomekaniği yaralanmayı önleme"),
    "T11554": (327, "Vasküler girişimler kalp ve damar cerrahisi"),
    "T10990": (2213, "Enfeksiyon kontrolü ve havalandırma koruyucu sağlık hizmetleri"),
    "T12829": (458, "İleri meme kanseri tedavileri kemoterapi"),
    "T12333": (322, "Abdominal cerrahi gastroenteroloji cerrahisi"),
    "T13697": (322, "Biliyer ve gastrointestinal fistüller gastroenteroloji cerrahisi"),
    "T12018": (412, "Koroner arter anomalileri kardiyoloji"),
    "T12992": (457, "Metastaz ve karsinom olguları katı tümörler"),
    "T12198": (362, "Kanser tedavisinde ağız sağlığı oral tıp ve patoloji"),
    "T12419": (412, "Fonokardiyografi ve oskültasyon kardiyoloji"),
    "T12876": (434, "Potasyum bozuklukları nefroloji"),
    "T12818": (425, "Pnömotoraks ve amfizem göğüs hastalıkları"),
    "T12845": (411, "Methemoglobinemi ve tümör lizis sendromu hematoloji"),
    "T13657": (412, "Aort trombüsü ve emboli kardiyoloji"),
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
        "değiştirilmez. Partiler: (1) sim<0.50 olan 75 eşleşme, "
        "(2) Rheumatology/Dermatology/Nutrition/Hepatology/Oral Surgery, "
        "(3) Infectious Diseases/Health/Physiology, "
        "(4) Epidemiology/Pulmonary and Respiratory Medicine."
    )
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} yeni düzeltme, toplam {len(kayitlar)}")


if __name__ == "__main__":
    main()
