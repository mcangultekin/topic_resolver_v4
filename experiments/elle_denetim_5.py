"""Elle denetim, 5. parti: Neurology ve Surgery.

`Neurology`de mevcut eşleşmelerin çoğu zaten doğruydu (hepsi "Nöroloji ve
Nöromüsküler Hastalıklar"a bakıyordu) — burada yalnızca o yaprağın yanlış
olduğu konular ele alındı: nöroşirurji girişimleri, periferik sinir konuları,
KBB'ye ait vestibüler bozukluklar, onkoloji ve bağımlılık konuları.

`Surgery`de ise mevcut eşleşmeler cerrahi alt dalları arasında rastgele
dağılmıştı (tüberküloz -> Jinekolojik Onkoloji Cerrahisi, kolesterol
metabolizması -> Organ Nakli). Cerrahi olmayan konular klinik dallara,
cerrahi olanlar doğru cerrahi alt dalına taşındı.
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
    # --- Neurology (yalnızca 469'un yanlış olduğu konular)
    "T12854": (2576, "Nörolojinin tarihsel çalışmaları tıp tarihi"),
    "T13735": (2576, "Tıp uygulamalarının tarihi tıp tarihi"),
    "T10542": (433, "Vestibüler ve işitsel bozukluklar kulak burun boğaz"),
    "T10706": (318, "Travmatik beyin hasarı beyin ve sinir cerrahisi"),
    "T10420": (318, "İntrakraniyal anevrizmalar beyin ve sinir cerrahisi"),
    "T11173": (318, "Nörofibromatozis ve schwannom beyin ve sinir cerrahisi"),
    "T12226": (340, "Nöroblastom çocuk hematolojisi ve onkolojisi"),
    "T12702": (318, "Beyin tümörü tespiti beyin ve sinir cerrahisi"),
    "T11763": (318, "İntraserebral ve subaraknoid kanama beyin ve sinir cerrahisi"),
    "T11402": (318, "Serebral vasküler malformasyonlar beyin ve sinir cerrahisi"),
    "T12622": (318, "Nöroşirurjik girişimler beyin ve sinir cerrahisi"),
    "T12212": (452, "Santral sinir sistemi lenfoması hematolojik tümör"),
    "T10614": (468, "Transkraniyal manyetik uyarım merkezi sinir sistemi"),
    "T11368": (420, "COVID-19'un uzun dönem etkileri bulaşıcı hastalık"),
    "T12494": (2145, "Alkolizm ve tiamin eksikliği madde bağımlılığı"),
    "T11872": (467, "Kan-beyin bariyeri hücresel sinir sistemi"),
    "T12301": (471, "Fasiyal sinir felci periferik sinir sistemi"),
    "T11735": (471, "Periferik nöropatiler periferik sinir sistemi"),
    # --- Surgery
    "T12930": (429, "Biyomedikal ve kimyasal araştırma klinik kimya"),
    "T10630": (436, "Ortopedik cerrahi ve rehabilitasyon ortopedi"),
    "T10189": (418, "Anestezi ve ağrı yönetimi anesteziyoloji"),
    "T10276": (423, "Helicobacter pylori gastroenteroloji"),
    "T10280": (436, "Omuz yaralanması ortopedi"),
    "T10839": (422, "Pankreas fonksiyonu ve diyabet endokrinoloji"),
    "T10512": (436, "Ortopedik implant ve artroplasti ortopedi"),
    "T10458": (445, "Mesane ve ürotelyal kanser üroloji"),
    "T10760": (423, "Pankreatit gastroenteroloji"),
    "T10394": (412, "Lipoproteinler ve kardiyovasküler sağlık kardiyoloji"),
    "T10926": (327, "Periferik arter hastalığı kalp ve damar cerrahisi"),
    "T10599": (328, "Rekonstrüktif ve mikrovasküler cerrahi plastik cerrahi"),
    "T10442": (436, "Diz yaralanmaları ve rekonstrüksiyon ortopedi"),
    "T10562": (436, "Total diz artroplastisi ortopedi"),
    "T11855": (423, "Gastrointestinal bozukluklar gastroenteroloji"),
    "T10619": (423, "Özofagus kanseri gastroenteroloji"),
    "T11658": (423, "Özofagus ve GİS patolojisi gastroenteroloji"),
    "T11189": (329, "Nakil yöntemleri ve sonuçları organ nakli"),
    "T10776": (318, "Spinal kırıklar ve fiksasyon beyin ve sinir cerrahisi"),
    "T11586": (320, "Konjenital diyafram hernisi çocuk cerrahisi"),
    "T11381": (420, "Bulaşıcı hastalıklar ve tüberküloz"),
    "T11035": (317, "Tükürük bezi tümörleri ağız, yüz ve çene cerrahisi"),
    "T10961": (323, "Herni onarımı genel cerrahi"),
    "T10569": (322, "Bariatrik cerrahi gastroenteroloji cerrahisi"),
    "T11069": (445, "Testis hastalıkları üroloji"),
    "T11509": (436, "Kalça ve femur kırıkları ortopedi"),
    "T11218": (436, "Kalça bozuklukları ortopedi"),
    "T11713": (446, "Genital sağlık ve hastalık venereoloji"),
    "T11293": (436, "Ortopedik enfeksiyonlar ortopedi"),
    "T11950": (412, "Kardiyovasküler senkop kardiyoloji"),
    "T11364": (423, "Kolanjiyokarsinom ve safra kesesi kanseri gastroenteroloji"),
    "T11054": (422, "Adrenal ve paraganglionik tümörler endokrinoloji"),
    "T12264": (1692, "Doku mühendisliği ve rejeneratif tıp"),
    "T13533": (426, "Tıbbi olgu sunumları iç hastalıkları"),
    "T11267": (323, "Abdominal travma genel cerrahi"),
    "T10980": (328, "Vasküler malformasyon ve hemanjiyom plastik cerrahi"),
    "T10916": (2282, "Cerrahi simülasyon ve eğitim tıp eğitimi"),
    "T11453": (327, "Venöz hastalıklar kalp ve damar cerrahisi"),
    "T12578": (420, "Tüberküloz tanı ve tedavisi bulaşıcı hastalık"),
    "T11951": (416, "Travma yönetimi acil tıp"),
    "T11030": (436, "Skolyoz ortopedi"),
    "T12518": (423, "Divertiküler hastalık gastroenteroloji"),
    "T11865": (322, "Anorektal hastalıklar gastroenteroloji cerrahisi"),
    "T12460": (320, "Çocuk hepatobiliyer hastalıkları çocuk cerrahisi"),
    "T11812": (433, "Burun cerrahisi ve hava yolu kulak burun boğaz"),
    "T12538": (423, "Eozinofilik özofajit gastroenteroloji"),
    "T12089": (322, "Bağırsak ve peritoneal yapışıklıklar gastroenteroloji cerrahisi"),
    "T11258": (328, "Meme implantı ve rekonstrüksiyon plastik cerrahi"),
    "T12154": (436, "Pelvis ve asetabulum yaralanmaları ortopedi"),
    "T11618": (474, "Kolesterol ve lipid metabolizması metabolik tıp"),
    "T11518": (318, "Servikal ve torasik miyelopati beyin ve sinir cerrahisi"),
    "T11866": (328, "Rekonstrüktif yüz cerrahisi plastik cerrahi"),
    "T12716": (320, "Konjenital anomaliler ve fetal cerrahi çocuk cerrahisi"),
    "T12150": (320, "Bağırsak malrotasyonu çocuk cerrahisi"),
    "T12459": (471, "Sinir yaralanması ve rehabilitasyonu periferik sinir sistemi"),
    "T11625": (327, "Abdominal vasküler durumlar kalp ve damar cerrahisi"),
    "T12117": (441, "Kas ve kompartman bozuklukları romatoloji"),
    "T11080": (2213, "Cerrahi alan enfeksiyonu önleme koruyucu sağlık hizmetleri"),
    "T11728": (422, "Tiroid ve paratiroid cerrahisi endokrinoloji"),
    "T12108": (457, "Metastatik kemik hastalığı katı tümörler"),
    "T12020": (323, "Cerrahi sonrası hızlandırılmış iyileşme genel cerrahi"),
    "T12064": (322, "İntraperitoneal ve apendiks malignansileri gastroenteroloji cerrahisi"),
    "T11785": (423, "Bulantı ve kusma yönetimi gastroenteroloji"),
    "T12342": (327, "Vasküler anomaliler ve girişimler kalp ve damar cerrahisi"),
    "T13110": (322, "Kolorektal ve anal karsinomlar gastroenteroloji cerrahisi"),
    "T12173": (328, "Vücut şekillendirme cerrahisi plastik cerrahi"),
    "T11892": (342, "Kawasaki hastalığı çocuk kardiyolojisi"),
    "T13248": (447, "Sağlık teknolojisi ve hasta izleme yoğun bakım"),
    "T12237": (320, "Konjenital gastrointestinal anomaliler çocuk cerrahisi"),
    "T12053": (323, "Minimal invaziv cerrahi genel cerrahi"),
    "T12769": (322, "Stoma bakımı gastroenteroloji cerrahisi"),
    "T13828": (1479, "Doğal ürünler ve biyolojik araştırma doğal ürün kimyası"),
    "T12631": (317, "Baş boyun anomalileri ağız, yüz ve çene cerrahisi"),
    "T12695": (445, "Üriner ve genital onkoloji üroloji"),
    "T12183": (320, "Teratom ve epidermoid kistler çocuk cerrahisi"),
    "T13878": (323, "Hematom olgu sunumları genel cerrahi"),
    "T12654": (329, "Ksenotransplantasyon organ nakli"),
    "T12476": (418, "İntraoperatif nöromonitörizasyon anesteziyoloji"),
    "T12426": (411, "Lenfatik bozukluklar hematoloji"),
    "T12453": (327, "Enfeksiyöz aort ve damar durumları kalp ve damar cerrahisi"),
    "T13323": (318, "Spinal hematomlar beyin ve sinir cerrahisi"),
    "T12830": (324, "Pektus deformitesi göğüs cerrahisi"),
    "T14486": (412, "Kardiyovasküler nöropeptidler ve oksidatif stres kardiyoloji"),
    "T14020": (426, "Genel tıbbi araştırma ve tedaviler iç hastalıkları"),
    "T11700": (447, "Hemodinamik izleme ve tedavi yoğun bakım"),
    "T11669": (317, "Baş boyun cerrahi onkolojisi ağız, yüz ve çene cerrahisi"),
    "T11562": (317, "Yüz travması ve kırık yönetimi ağız, yüz ve çene cerrahisi"),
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
        "değiştirilmez. Partiler: (1) sim<0.50, (2) Rheumatology/Dermatology/"
        "Nutrition/Hepatology/Oral Surgery, (3) Infectious Diseases/Health/"
        "Physiology, (4) Epidemiology/Pulmonary, (5) Neurology/Surgery."
    )
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} yeni düzeltme, toplam {len(kayitlar)}")


if __name__ == "__main__":
    main()
