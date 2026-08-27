"""Doğrulama turu, 13. parti: Sociology and Political Science (kalan 188).

Bu subfield v2'de zaten elle açılmıştı (224 konu, 87 yaprak) ve kalan
eşleşmelerin bir kısmı doğru. Burada yanlış olanlar düzeltiliyor, doğru
olanlar `onaylananlar`a yazılıyor.

Subfield'in kendisi OpenAlex'te bir konu bütünlüğü taşımıyor: altında
Kanada kimliği, Kamboçya tarihi, dang humması kontrolü ve Delphi tekniği
bir arada. Bu yüzden kararlar taksonominin tamamı üzerinden verildi.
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
    "T12109": (1359, "Brezilya'da ırk, kimlik ve eğitim eğitim sosyolojisi"),
    "T13306": (778, "Coğrafya ve eğitim yöntemleri coğrafya eğitimi"),
    "T11506": (1398, "Çocuk hakları ve katılımı çocuk sosyolojisi"),
    "T13843": (1354, "Afrika'da cinsellik ve LGBTQ+ cinsiyet sosyolojisi"),
    "T13119": (1385, "Felsefe ve sosyal teori"),
    "T13014": (1283, "Barış ve insan hakları eğitimi barış çalışmaları"),
    "T13783": (1371, "Feminizm ve kesişimsellik kadın araştırmaları"),
    "T14342": (1347, "Askeri, güvenlik ve eğitim çalışmaları askeri sosyoloji"),
    "T12219": (2434, "Kanada kimliği ve tarihi çağdaş Amerika tarihi"),
    "T13914": (1374, "Avrupa kültürel ve ulusal kimliği kültür sosyolojisi"),
    "T10652": (1366, "Irksal ve etnik kimlik göç ve çokkültürlülük"),
    "T13576": (2437, "Kıbrıs tarihi ve siyaseti çağdaş Avrupa tarihi"),
    "T13982": (1384, "Toplumsal hareketler ve kültürel kimlik"),
    "T14005": (2437, "Doğu Avrupa komünizmi ve reformları"),
    "T11256": (2436, "Asya çalışmaları ve tarihi çağdaş Asya tarihi"),
    "T13337": (2436, "Kore yarımadası tarihsel ve siyasi çalışmaları"),
    "T13162": (1329, "Afrika çalışmaları ve etnografya etnoloji"),
    "T13525": (2436, "Kamboçya tarihi ve toplumu"),
    "T13764": (1290, "Siyaset teorisi ve Gramsci siyasal teori"),
    "T14038": (1364, "Gençlik, siyaset ve toplum gençlik sosyolojisi"),
    "T10747": (2719, "Afet yönetimi ve dayanıklılık"),
    "T13634": (1298, "Orta Doğu ve Ruanda çatışmaları uyuşmazlık çözümü"),
    "T10070": (1298, "Siyasal çatışma ve yönetişim uyuşmazlık çözümü"),
    "T12936": (1283, "Kolombiya'da çatışma ve barış barış çalışmaları"),
    "T12656": (539, "İklim değişikliği, uyum ve göç insan adaptasyonu"),
    "T12263": (1283, "Barış inşası ve uluslararası güvenlik"),
    "T13620": (1283, "Barış ve çatışma çözümü eğitimi"),
    "T10314": (2141, "Sosyal ve gruplar arası psikoloji"),
    "T11024": (5, "Bilgi sistemleri kuramları bilgi sistemleri felsefesi"),
    "T13212": (2437, "Alman sosyal bilimleri ve tarihi"),
    "T13534": (1365, "Göç, kimlik ve sağlık göç sosyolojisi"),
    "T10216": (1365, "Göç, mülteciler ve entegrasyon"),
    "T14062": (2514, "Göç ve sürgün çalışmaları göç tarihi"),
    "T14142": (1367, "Çokkültürlü sosyo-hukuki çalışmalar hukuk sosyolojisi"),
    "T13135": (1384, "Komünizm, protestolar ve toplumsal hareketler"),
    "T13554": (2434, "Brezilya kültür tarihi ve siyaseti"),
    "T12903": (1374, "Küreselleşme ve kültürel kimlik"),
    "T13043": (1364, "Gençlik kültürü ve toplumsal dinamikler"),
    "T12397": (973, "Eleştirel teori ve felsefe kıta felsefesi"),
    "T14300": (943, "Hukuk ve sosyal felsefe hukuk felsefesi"),
    "T12839": (1385, "Emile Durkheim ve sosyoloji sosyal teori"),
    "T13017": (1385, "Zygmunt Bauman sosyolojisi sosyal teori"),
    "T12337": (2437, "İtalyan faşizmi ve savaş sonrası toplum"),
    "T12375": (2434, "Küba tarihi ve toplumu"),
    "T10722": (1352, "İş-aile dengesi çalışma sosyolojisi"),
    "T12311": (939, "Siyasal teoloji ve egemenlik din felsefesi"),
    "T12295": (973, "Foucault, iktidar ve etik kıta felsefesi"),
    "T12503": (1353, "Yenilenebilir enerjinin toplumsal kabulü çevre sosyolojisi"),
    "T13059": (1357, "Din, ekoloji ve etik din sosyolojisi"),
    "T13132": (1353, "Hidroelektrik ve yerinden edilme çevre sosyolojisi"),
    "T13469": (1353, "Çevresel, ekolojik ve kültürel çalışmalar"),
    "T13051": (1388, "Nitel karşılaştırmalı analiz niteliksel yöntemler"),
    "T11981": (1388, "Nitel araştırma yöntemleri ve etiği"),
    "T12679": (1388, "Odak grupları ve nitel yöntemler"),
    "T12807": (2708, "Tüketici davranışı ve piyasa dinamikleri"),
    "T12988": (1359, "Brezilya'da sosyoloji ve eğitim"),
    "T14140": (1363, "Elit sosyolojisi ve küresel kapitalizm eşitsizlik sosyolojisi"),
    "T13881": (1385, "Norbert Elias sosyolojisi sosyal teori"),
    "T13098": (2715, "Kongre ve fuar yönetimi etkinlik pazarlaması"),
    "T14053": (503, "Dang humması ve sivrisinek kontrolü tıbbi parazitoloji"),
    "T13969": (2859, "Sel ve çevresel etki yüzey suyu hidrolojisi"),
    "T12443": (1389, "Delphi tekniği sosyolojik metodoloji"),
    "T12953": (1385, "Sosyolojide eleştirel realizm sosyal teori"),
    "T12730": (1385, "Weber, Simmel ve sosyolojik teori"),
    "T13841": (2141, "Toplumsal etki psikolojisi sosyal psikoloji"),
    "T12525": (2518, "Avustralya tarihi ve toplumu küresel ve dünya tarihi"),
    "T13802": (2436, "Vietnam tarihi ve kültürü"),
    "T12686": (2437, "Orta Avrupa ulusal tarihi"),
    "T11859": (759, "Eğitimci yetiştirme ve tarihsel pedagoji öğretmen eğitimi"),
    "T11384": (1359, "Eğitimde eleştirel ırk teorisi eğitim sosyolojisi"),
    "T11147": (654, "Yanlış bilgi ve etkileri kitle iletişimi"),
    "T13589": (630, "Edebi ve kültürel çalışmalar karşılaştırmalı edebiyat"),
    "T13707": (638, "Edebiyat, dil ve retorik stilistik ve metinsel analiz"),
    "T14238": (2511, "Tarihsel toplumsal cinsiyet ve feminizm cinsiyet tarihi"),
    "T11944": (1388, "Katılımcı görsel araştırma yöntemleri"),
    "T11350": (1354, "Seks işçiliği cinsiyet sosyolojisi"),
    "T13632": (1346, "Evlilik ve cinsel ilişkiler aile ve ilişkiler sosyolojisi"),
    "T12892": (2141, "Toplumsal güç ve statü dinamikleri sosyal psikoloji"),
    "T13441": (2585, "Osmanlı İmparatorluğu tarihi ve toplumu Osmanlı tarihi"),
    "T14210": (579, "Tarihsel ve dilbilimsel çalışmalar tarihsel dilbilim"),
    "T14235": (580, "Dilbilimsel, kültürel ve edebi çalışmalar toplumsal dilbilim"),
    "T10349": (874, "Göç ve emek dinamikleri göç ekonomisi"),
    "T12693": (1366, "Göç, etnisite ve ekonomi"),
    "T11645": (1372, "Kent, mahalle ve ayrışma kent sosyolojisi"),
    "T12143": (1372, "Yer bağlılığı ve kent çalışmaları"),
    "T12432": (1263, "Arktik ve Rusya politika çalışmaları çevre politikası"),
    "T14337": (3096, "Dini, felsefi ve eğitsel çalışmalar karşılaştırmalı dini araştırmalar"),
    "T12987": (1357, "Latin Amerika'da din ve toplum din sosyolojisi"),
    "T14348": (1345, "Evlilik ve aile dinamikleri aile sosyolojisi"),
    "T14080": (1385, "Felsefe, sosyoloji ve siyaset teorisi sosyal teori"),
    "T14167": (2708, "Gıda ve sağlıkta tüketici davranışı"),
    "T12651": (2708, "Helal ürünler ve tüketici davranışı"),
    "T11695": (2432, "Güney Afrika tarihi ve kültürü"),
    "T12635": (2432, "Afrika çalışmaları ve sosyopolitik meseleler"),
    "T11696": (1298, "Çatışma yönetimi ve müzakere uyuşmazlık çözümü"),
    "T13947": (577, "Medya söylemi ve toplumsal analiz söylem dilbilimi"),
    "T14000": (674, "Kültürel, sosyal ve medya çalışmaları"),
    "T14141": (2515, "Sömürge tarihi ve postkolonyal çalışmalar"),
    "T13581": (1329, "Yeni Kaledonya yerli çalışmaları etnoloji"),
    "T10893": (978, "Çin tarihi ve felsefesi Uzakdoğu felsefesi"),
    "T11776": (603, "İrlanda ve Britanya çalışmaları"),
    "T11203": (3097, "Yahudi ve Orta Doğu çalışmaları"),
    "T11197": (48, "Dijital oyunlar ve medya grafikler ve oyunlar"),
    "T13823": (3096, "Dini ve teolojik çalışmalar"),
    "T10609": (2692, "Dijital pazarlama ve sosyal medya"),
    "T13376": (1087, "Ceza hukuku ve politikası"),
    "T14281": (2631, "İslami finans ve iletişim"),
    "T10355": (2161, "Teknolojinin ergenlere etkisi çocuk ve ergen gelişimi"),
    "T13537": (2437, "Alman hukuki ve siyasi çalışmaları"),
    "T13003": (1172, "Bölgesel kalkınma ve çevre kalkınma coğrafyası"),
    "T13521": (2161, "Gençleri etkileyen psikososyal faktörler"),
    "T12720": (657, "Çoklu ortam iletişimi ve teknolojisi medya teknolojileri"),
    "T11712": (1345, "Kuşaklararası aile dinamikleri aile sosyolojisi"),
    "T13747": (2441, "Rusya'da sosyopolitik dinamikler çağdaş Rusya tarihi"),
    "T14110": (3103, "İslami çalışmalar ve radikalizm İslam mezhepleri"),
    "T13073": (1366, "Çin'in etnik azınlıkları göç ve çokkültürlülük"),
    "T13613": (2215, "Sağlık, eğitim ve kültür sağlığın sosyal belirleyicileri"),
    "T13574": (1345, "Hastalıkta aile desteği aile sosyolojisi"),
    "T13900": (2437, "Çağdaş ve tarihsel Yunan çalışmaları"),
    "T11539": (1387, "Anket metodolojisi niceliksel yöntemler"),
    "T10927": (116, "Erişim denetimi ve güven sistem ve ağ güvenliği"),
    "T14201": (87, "Veri analizi ve arşivleme dijital küratörlük"),
    "T12194": (2216, "Sağlık hizmetinde kültürel yetkinlik sağlıkta hakkaniyet"),
    "T12948": (829, "Eğitim ve sporda kapsayıcılık kapsayıcı eğitim"),
    "T13416": (741, "Eğitim kuramı ve program çalışmaları program geliştirme"),
    "T14043": (2576, "Tarihsel ve modern epidemiyoloji tıp tarihi"),
    "T13455": (632, "Dekadans, edebiyat ve toplum modern ve postmodern edebiyat"),
    "T13320": (616, "Ukrayna kültür ve dil çalışmaları Slav dilleri"),
}

ONAYLAR: list[str] = [
    "T10259", "T12714", "T12970", "T13698", "T11895", "T13824", "T13311",
    "T13610", "T10153", "T13550", "T14023", "T14422", "T13401", "T14176",
    "T13787", "T13660", "T13994", "T14350", "T14084", "T12231", "T11488",
    "T13622", "T10055", "T13136", "T11507", "T13109", "T11474", "T13296",
    "T11755", "T10574", "T13605", "T14389", "T13724", "T13728", "T14111",
    "T12765", "T12573", "T10318", "T10994", "T11647", "T11573", "T13076",
    "T12284", "T13718", "T13582", "T11838", "T11045", "T12700", "T13659",
    "T12501", "T11252", "T14352", "T14288", "T14490", "T14202", "T14504",
    "T14073",
]

HEDEF = ROOT / "data/processed/ukod_bridge_duzeltmeleri.json"


def main() -> None:
    catalog, tax = load_catalog(), load_taxonomy()
    ham = {
        m["topic_id"].rsplit("/", 1)[-1]: m
        for m in json.loads((ROOT / "data/raw/ukod_bridge_level3.json").read_text("utf-8"))["mappings"]
    }
    mevcut = json.loads(HEDEF.read_text("utf-8"))
    kayitlar = {k["topic_id"]: k for k in mevcut["duzeltmeler"]}
    onaylar = {k["topic_id"]: k for k in mevcut.get("onaylananlar", ())}

    yeni = bos = atlanan = 0
    for topic_id, (yaprak_id, gerekce) in KARARLAR.items():
        if topic_id in kayitlar or topic_id in onaylar:
            atlanan += 1
            continue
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

    onay_yeni = 0
    for topic_id in ONAYLAR:
        if topic_id in kayitlar or topic_id in onaylar:
            continue
        leaf_id = ham[topic_id]["ukod_leaf_id"]
        onaylar[topic_id] = {
            "topic_id": topic_id, "topic_name": catalog.require(topic_id).display_name,
            "leaf_id": leaf_id, "leaf_tr": tax.require(leaf_id).tr,
        }
        onay_yeni += 1

    mevcut["_aciklama"] = mevcut["_aciklama"].rstrip(".") + \
        ", (20) doğrulama turu 13: Sociology and Political Science kalanı."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    mevcut["onaylananlar"] = sorted(onaylar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} düzeltme ({bos} zaten doğru, {atlanan} atlandı) | {onay_yeni} onay")
    print(f"toplam {len(kayitlar)} düzeltme + {len(onaylar)} onay = {len(kayitlar)+len(onaylar)}")


if __name__ == "__main__":
    main()
