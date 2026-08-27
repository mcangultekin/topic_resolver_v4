"""sim < 0.50 olan 75 köprü eşleşmesi için elle verilmiş düzeltme kararları.

Her karar, `zayif_eslesme_adaylari.py` çıktısındaki kısıtsız arama sonuçları
ve UKOD taksonomisinin ilgili alt dalları incelenerek verildi.

Ortak teşhis: bu 75 vakanın hemen hepsinde OpenAlex'in kendi subfield ataması
yanıltıcı ("Paraquat toksisitesi" -> Surgery, "İntihal" -> Safety Research,
"Tarım ekonomisi" -> Safety Research). Köprünün 2. adımı o subfield'e
kilitlendiği için doğru yaprak aday havuzuna hiç girmemiş.

Karar biçimi: (indeks, yaprak_id, gerekçe). `None` yaprak_id = mevcut eşleşme
korunuyor.

Yeni bir yığılma yaratmamak için, jenerik onkoloji yaprakları yerine mümkün
olduğunca organ/uzmanlık yaprağı seçildi (böbrek kanseri -> Üroloji gibi).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from topic_resolver.catalog.ukod import load_taxonomy

KARARLAR: list[tuple[int, int | None, str]] = [
    (0, 384, "Paraquat zehirlenmesi bir toksikoloji konusu; 'Organ Nakli' alakasız"),
    (1, 819, "İntihal/araştırma bütünlüğü yükseköğretim kalite konusu"),
    (2, 445, "Böbrek hücreli karsinom üroloji alanı"),
    (3, 1492, "Parmak izi tespiti adli kimya"),
    (4, 1504, "Meta-analiz/sistematik derleme biyoistatistik yöntemi"),
    (5, 169, "Açık kaynak yazılım geliştirme süreçleri yazılım mühendisliği"),
    (6, 1479, "Nar bileşenleri ve biyoaktif fenolikler doğal ürün kimyası"),
    (7, 919, "Kanserin mali yükü sağlık ekonomisi"),
    (8, 458, "Kemoterapi sonrası bilişsel bozukluk doğrudan kemoterapi yan etkisi"),
    (9, 509, "Dış gebelik kadın hastalıkları ve doğum"),
    (10, 461, "Beyin metastazında radyocerrahi/tüm beyin ışınlaması radyoterapi"),
    (11, 457, "Nöroendokrin tümörler katı tümör"),
    (12, 716, "Gözlemciler arası uyum/kappa ölçme teorisi konusu"),
    (13, 457, "Yumuşak doku tümörleri katı tümör"),
    (14, 72, "Web erişilebilirliği ve engelli kullanıcı deneyimi erişilebilir bilgi işlem"),
    (15, 406, "IgG4 ilişkili hastalık otoimmün bir tablo"),
    (16, 417, "Miyofasyal ağrı sendromu ağrı konusu"),
    (17, 411, "Heparine bağlı trombositopeni hematoloji"),
    (18, 421, "Dövme/piercing komplikasyonları dermatoloji"),
    (19, 1479, "Çay polifenolleri/kateşinler doğal ürün kimyası"),
    (20, 434, "Bitkisel kaynaklı nefrotoksisite nefroloji"),
    (21, 469, "Moyamoya serebrovasküler/nörolojik hastalık"),
    (22, 2648, "İşyeri maneviyatı ve liderlik çalışma hayatı kalitesi"),
    (23, 2996, "Tarım ekonomisi ve politikaları doğrudan tarım politikası"),
    (24, 2931, "Listeria gıda güvenliğinde gıda mikrobiyolojisi"),
    (25, 503, "Amip enfeksiyonları tıbbi parazitoloji"),
    (26, 2282, "Sağlıkta simülasyon temelli eğitim tıp eğitimi"),
    (27, 362, "HIV'in ağız bulguları oral tıp ve patoloji"),
    (28, 421, "Kutanöz lenfoproliferatif hastalıklar dermatoloji"),
    (29, 1798, "OFDM/PAPR ve 5G dalga biçimi kablosuz haberleşme"),
    (30, 446, "Sifiliz cinsel yolla bulaşan hastalık"),
    (31, 1456, "Karboran/boron kümeleri biyoinorganik kimya"),
    (32, 444, "Tuberoskleroz kompleksi genetik hastalık"),
    (33, 3081, "Veteriner onkoloji veteriner patoloji alanı"),
    (34, 1250, "Ateşli silah şiddeti güvenlik/kriminoloji konusu"),
    (35, 2736, "Sanal kaytarma örgütsel davranış"),
    (36, 509, "Gestasyonel trofoblastik hastalık kadın hastalıkları ve doğum"),
    (37, 436, "Klavikula kırıkları ve omuz yaralanmaları ortopedi"),
    (38, 440, "Omental enfarkt/epiploik apandisit BT tanısı radyoloji"),
    (39, 1479, "Honokiol/Magnolia bileşikleri doğal ürün kimyası"),
    (40, 422, "Tiroid nodülü ve kanseri endokrinoloji"),
    (41, 423, "Hepatit C gastroenteroloji ve hepatoloji"),
    (42, 2214, "Sigara bırakma ve tütün kontrolü sağlığın geliştirilmesi"),
    (43, 2213, "Aşı tereddüdü ve kapsayıcılığı koruyucu sağlık hizmetleri"),
    (44, 70, "Yapay zeka etiği ve algoritmik önyargı doğrudan bu yaprağın konusu"),
    (45, 421, "Kemoterapiye bağlı deri toksisitesi dermatoloji"),
    (46, 434, "Akut böbrek hasarı nefroloji"),
    (47, 423, "Mide kanseri yönetimi gastroenteroloji"),
    (48, 406, "Sistemik lupus eritematozus otoimmünite"),
    (49, 1968, "Elektron demeti litografisi ve nanofabrikasyon"),
    (50, 425, "Sarkoidoz ağırlıklı olarak akciğer tutulumlu; göğüs hastalıkları"),
    (51, 422, "Menopoz ve hormon tedavisi endokrinoloji"),
    (52, 423, "Silymarin ve mantar zehirlenmesinde karaciğer koruması hepatoloji"),
    (53, 476, "Moleküler hidrojenin antioksidan etkisi tıbbi biyokimya-inorganik"),
    (54, 411, "Hipereozinofilik sendrom hematoloji"),
    (55, 421, "Melanom dışı deri kanseri dermatoloji"),
    (56, 538, "İklim değişikliğinin tarıma etkisi iklim etkileri ve uyum"),
    (57, 423, "Hepatoselüler karsinom hepatoloji"),
    (58, 1262, "Latin Amerika'da bilim-teknoloji-üniversite ilişkisi bilim politikası"),
    (59, 425, "Obstrüktif uyku apnesi göğüs hastalıkları"),
    (60, 1859, "Kimyasal döngü yakma ve termokimyasal süreçler kimya mühendisliği"),
    (61, 2178, "Dövüş sanatları beden eğitimi ve spor pedagojisi"),
    (62, 429, "Referans aralıkları ve laboratuvar kalite kontrolü klinik kimya"),
    (63, 421, "Hiperhidroz tedavisi dermatoloji"),
    (64, 2626, "Borsa tahmini finansal öngörü ve modelleme"),
    (65, 411, "Lenfadenopati ayırıcı tanısı hematoloji"),
    (66, 457, "Sarkomlar katı tümör"),
    (67, 469, "Migren ve baş ağrısı nörolojik hastalık"),
    (68, 1562, "Gri sistem teorisi sistem teorisinin matematiği"),
    (69, 307, "Fruktan/inülin/prebiyotikler beslenme bilimi"),
    (70, 2243, "Kas-iskelet ağrısı ve rehabilitasyon fiziksel tıp ve rehabilitasyon"),
    (71, 335, "Parvovirüs B19 çocuk bulaşıcı hastalıkları"),
    (72, 427, "Antineoplastik ilaçlara mesleki maruziyet iş ve meslek hastalıkları"),
    (73, 452, "Kronik lenfositik lösemi hematolojik tümör"),
    (74, None, "Konu OpenAlex'te de anlamsız bir küme ('Diverse scientific research "
                "topics'); hiçbir UKOD yaprağı doğru değil, mevcut hali korundu"),
]


def main() -> None:
    tax = load_taxonomy()
    adaylar = json.loads((ROOT / "data/processed/zayif_eslesme_adaylari.json").read_text("utf-8"))
    if len(KARARLAR) != len(adaylar):
        raise SystemExit(f"{len(adaylar)} aday var ama {len(KARARLAR)} karar verilmiş")

    kayitlar = []
    for indeks, yaprak_id, gerekce in KARARLAR:
        aday = adaylar[indeks]
        if yaprak_id is None:
            continue
        node = tax.require(yaprak_id)
        if not node.is_leaf:
            raise SystemExit(f"[{indeks}] {yaprak_id} yaprak değil")
        kayitlar.append({
            "topic_id": aday["topic_id"],
            "topic_name": aday["topic_name"],
            "eski_leaf_id": aday["mevcut"]["leaf_id"],
            "eski_leaf_tr": aday["mevcut"]["leaf_tr"],
            "yeni_leaf_id": yaprak_id,
            "yeni_leaf_tr": node.tr,
            "yeni_yol": " > ".join(node.path_tr[:-1]),
            "gerekce": gerekce,
        })

    hedef = ROOT / "data/processed/ukod_bridge_duzeltmeleri.json"
    hedef.write_text(json.dumps({
        "_aciklama": (
            "OpenAlex topic -> UKOD yaprak köprüsündeki elle düzeltmeler. "
            "data/raw/ukod_bridge_level3.json'un üzerine uygulanır; ham dosya "
            "değiştirilmez. Kapsam: sim < 0.50 olan 75 eşleşme (2026-08-27)."
        ),
        "duzeltmeler": kayitlar,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(kayitlar)} düzeltme yazıldı, {len(KARARLAR)-len(kayitlar)} eşleşme korundu")
    print(f"-> {hedef}")


if __name__ == "__main__":
    main()
