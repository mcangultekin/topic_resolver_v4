"""Doğrulama turu, 4. parti: Political Science and International Relations,
Communication, Environmental Engineering.

`Political Science and International Relations` altındaki 45 konu tek bir
"Uluslararası İlişkilerde Siyaset" yaprağına yığılmıştı: anayasa hukuku,
kamu yönetimi, seçim sistemleri, su yönetişimi ve Hannah Arendt felsefesi
aynı yerdeydi. Bunlar Siyaset Bilimi, Kamu Yönetimi, Hukuk ve Uluslararası
İlişkiler'in doğru alt yapraklarına dağıtıldı.

`Uluslararası Hukuk` yaprağındaki 22 konunun çoğu da uluslararası hukuk
değil, iç hukuk ya da hukuk tarihiydi.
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
    # ---------- Political Science and IR: "Uluslararası İlişkilerde Siyaset" yığını
    "T13445": (1107, "Amerikan anayasa hukuku ve siyaseti anayasa hukuku"),
    "T13459": (1269, "Kamu yönetimi ve siyasal analiz"),
    "T13379": (1366, "Çokkültürlülük, göç ve toplumsal cinsiyet göç ve çokkültürlülük"),
    "T10443": (1318, "Sosyal politika ve reform çalışmaları"),
    "T10289": (1410, "Avrupa Birliği politikası ve yönetişimi"),
    "T13158": (2459, "Birleşik Krallık ve ABD siyasi-iktisadi tarihi Avrupa iktisat tarihi"),
    "T13993": (1179, "Tarihsel jeopolitik dinamikler siyasi coğrafya"),
    "T10108": (1284, "Seçim sistemleri ve siyasal katılım karşılaştırmalı siyasi hareketler"),
    "T12550": (1415, "Afganistan, Pakistan ve Orta Doğu çatışmaları Ortadoğu çalışmaları"),
    "T10718": (1290, "Siyaset felsefesi ve etiği siyasal teori"),
    "T13352": (1408, "Latin Amerika'da uluslararası ilişkiler Amerika çalışmaları"),
    "T11076": (1250, "Polislik uygulamaları polis ve iç güvenlik araştırmaları"),
    "T12619": (1285, "Siyasal sistemler ve yönetişim karşılaştırmalı siyasi kurumlar"),
    "T13564": (827, "Eğitim ve kamu politikası eğitim politikası"),
    "T10053": (1421, "Uluslararası ilişkiler ve dış politika kuramları"),
    "T11783": (1295, "Türkiye'nin siyaseti ve toplumu Türk siyasal hayatı"),
    "T12248": (1266, "Su yönetişimi ve altyapı iklim ve su politikaları"),
    "T13653": (1285, "Commonwealth ve federalizm karşılaştırmalı siyasi kurumlar"),
    "T13086": (1417, "Sovyet sonrası jeopolitik Türk dünyası dışı bölgesel çalışma"),
    "T10777": (1408, "Latin Amerika'da siyaset ve toplum Amerika çalışmaları"),
    "T11461": (1278, "Yerel yönetim maliyesi ve ademi merkeziyet yerel yönetimler"),
    "T13655": (1408, "Kanada politikası ve yönetişimi Amerika çalışmaları"),
    "T10953": (9, "E-devlet ve kamu hizmetleri"),
    "T13196": (1290, "Siyasal teori ve etki siyasal teori ve siyaset felsefesi"),
    "T14181": (816, "Akademik özgürlük ve siyaset yükseköğretim politikaları"),
    "T14302": (1412, "Avrupa siyaseti ve güvenliği Avrupa çalışmaları"),
    "T13721": (1291, "Siyaset bilimi araştırma ve eğitimi metodoloji"),
    "T12902": (1268, "Kamu politikası ve yönetişim"),
    "T12687": (1269, "Gelişmekte olan ülkelerde kamu yönetimi"),
    "T13684": (1408, "Latin Amerika'da siyasal dinamikler Amerika çalışmaları"),
    "T14282": (1427, "Güvenlik, siyaset ve dijital dönüşüm güvenlik çalışmaları"),
    "T14349": (1297, "Küresel siyasi ve ekonomik ilişkiler uluslararası siyaset"),
    "T13291": (1290, "Siyasal teori ve demokrasi"),
    "T13988": (1269, "Kamu yönetimi ve yönetişim"),
    "T13476": (1284, "Endonezya seçim siyaseti ve katılım"),
    "T12210": (1268, "Politika transferi ve öğrenme kamu politikası"),
    "T12723": (1290, "Hannah Arendt'in siyaset felsefesi"),
    "T13826": (1409, "Bangladeş siyaseti ve kalkınması Asya toplumu çalışmaları"),
    "T13995": (1288, "Küreselleşme ve siyasal ideolojiler siyasal akımlar"),
    "T14443": (1297, "COVID-19, jeopolitik ve göç uluslararası siyaset"),
    # ---------- "Uluslararası Hukuk" yığınından çıkanlar
    "T12633": (1134, "Hukuki olgu incelemeleri ve düzenlemeler karşılaştırmalı hukuk"),
    "T13710": (1133, "Avrupa ve uluslararası hukuk çalışmaları Avrupa Birliği hukuku"),
    "T10749": (1138, "Uluslararası hukuk ve insan hakları"),
    "T12669": (1134, "Karşılaştırmalı uluslararası hukuk çalışmaları"),
    "T12767": (1143, "Kanunlar ihtilafı ve yargı yetkisi yasa çatışmaları"),
    "T13763": (2582, "Tarihsel hukuk çalışmaları hukuk tarihi"),
    "T13075": (1104, "Hukuk sistemleri ve yargısal süreçler medeni usul"),
    "T14515": (1142, "Uluslararası hukuk ve havacılık uzay ve havacılık hukuku"),
    "T13739": (2566, "Ortaçağ ve erken modern adalet hukuk ve adalet tarihi"),
    "T12156": (1141, "Dünya Ticaret Örgütü hukuku uluslararası ticaret hukuku"),
    "T12986": (1110, "İdare hukuku ve yönetişim"),
    "T14291": (1134, "Endonezya hukuk ve düzenleme çalışmaları karşılaştırmalı hukuk"),
    "T13897": (2567, "Tarihsel iktisadi ve hukuki düşünce iktisadi düşünce tarihi"),
    "T12939": (1134, "Polonya hukuku ve hukuk sistemi karşılaştırmalı hukuk"),
    "T13501": (1089, "Türkiye'de hukuki sorunlar hukuk reformu"),
    "T13643": (1093, "Hukukta yapay zeka hukuk, bilim ve teknoloji"),
    "T13271": (1344, "Ukrayna hukuk ve adli çalışmaları adli sosyal bilimler"),
    "T13875": (1089, "Hukuk çalışmaları ve reformları"),
    "T14171": (1094, "Eğitim, hukuk ve toplum sosyo-yasal araştırmalar"),
    "T14457": (1119, "Fikri mülkiyet hakları ve medya"),
    "T14492": (1137, "Savaş, hukuk ve adalet uluslararası ceza hukuku"),
    "T13942": (1138, "Uluslararası insan hakları ve üreme hukuku"),
    # ---------- diğer küçük gruplardaki yanlışlar
    "T12764": (1412, "Polonya tarihsel ve kültürel çalışmaları Avrupa çalışmaları"),
    "T14200": (1378, "Tıbbi, sosyokültürel ve biyopolitik çalışmalar sağlık sosyolojisi"),
    "T14417": (1417, "Orta Asya eğitim ve kültürü Türk dünyası çalışmaları"),
    "T10546": (818, "Yükseköğretim yönetişimi ve gelişimi"),
    "T13186": (1414, "Rusya ve Sovyet politik ekonomisi küreselleşme dışı"),
    "T11300": (827, "Küresel eğitim politikaları ve reformları"),
    "T13773": (1126, "Uluslararası çalışma ve istihdam hukuku iş hukuku"),
    "T14209": (2202, "Halk sağlığı ve iş hekimliği mesleki epidemiyoloji"),
    "T13762": (1352, "Eğitim ve çalışma ilişkileri çalışma sosyolojisi"),
    "T12332": (1134, "Karşılaştırmalı anayasa içtihadı karşılaştırmalı hukuk"),
    "T14487": (792, "Bilim ve fen eğitimi"),
    "T14003": (1126, "İş hukuku ve çalışma dinamikleri"),
    "T14188": (1134, "Latin Amerika hukuk ve ekonomi çalışmaları"),
    "T14338": (2646, "Liderlik, insan kaynakları ve küresel ilişkiler"),
    "T14032": (2520, "Tarih ve uluslararası ilişkiler uluslararası tarih"),
    "T12645": (2437, "Avrupa tarihi ve siyaseti çağdaş Avrupa tarihi"),
    "T14441": (2513, "Din, teoloji ve tarih dinler tarihi"),
    "T12690": (1410, "Sınır ötesi işbirliği ve bütünleşme Avrupa Birliği"),
    "T13549": (1114, "Azınlık hakları ve diller yurtiçi insan hakları hukuku"),
    "T14336": (3007, "Arazi kullanımı ve yönetimi tarım arazisi yönetimi"),
    "T13556": (2520, "Tarihsel etki ve diplomasi uluslararası tarih"),
    "T13754": (2437, "Orta Avrupa ve Rusya tarihi çağdaş Avrupa tarihi"),
    "T11070": (2441, "Sovyet ve Rusya tarihi çağdaş Rusya tarihi"),
    "T13210": (2448 + 1, "Tarihsel Türk çalışmaları genel Türk tarihi"),
    "T11971": (2435, "Dünya savaşları tarihi çağdaş askeri tarih"),
    "T13494": (2435, "Askeri tarih ve strateji"),
    "T13369": (1428, "Avrupa ve Rusya jeopolitik askeri stratejileri savaş çalışmaları"),
    "T12221": (116, "Siber güvenlik ve siber savaş sistem ve ağ güvenliği"),
    "T13572": (1427, "Alman güvenlik ve savunma politikaları güvenlik çalışmaları"),
    "T13726": (1262, "Uluslararası bilim ve diplomasi bilim ve teknoloji politikası"),
    "T14036": (626, "Edebi ve felsefi çalışmalar edebi teori"),
    "T14133": (1419, "Sınır güvenliği ve uluslararası ilişkiler uluslararası güvenlik"),
    "T13120": (1419, "Nükleer meseleler ve savunma uluslararası güvenlik"),
    "T13504": (2432, "Afrika tarihi ve kültürü çağdaş Afrika tarihi"),
    "T14219": (1172, "Yerel ekonomik kalkınma ve planlama kalkınma coğrafyası"),
    "T11397": (1288, "Popülizm ve sağ hareketler siyasal akımlar"),
    "T13998": (2576, "Tarih, tıp ve liderlik tıp tarihi"),
    "T10794": (2517, "İslami çalışmalar ve tarih İslam tarihi"),
    "T12961": (1172, "Bölgesel kalkınma ve politika kalkınma coğrafyası"),
    "T12921": (1137, "Avrupa ceza adaleti ve veri koruma uluslararası ceza hukuku"),
    "T13948": (1371, "Toplumsal cinsiyet ve kadın hakları kadın araştırmaları"),
    # ---------- Communication
    "T10133": (647, "Medya ve iletişim çalışmaları iletişim çalışmaları"),
    "T13496": (704, "Reklam ve iletişim çalışmaları"),
    "T13799": (647, "Medya ve iletişim çalışmaları"),
    "T13716": (647, "İletişim çalışmaları ve medya"),
    "T10907": (658, "Uluslararası öğrenci ve gurbetçi sorunları kültürlerarası iletişim"),
    "T13795": (580, "Dil, iletişim ve dilbilim çalışmaları toplumsal dilbilim"),
    "T13959": (578, "Küfür, örtmece ve çokdillilik sözlükbilim ve anlambilim"),
    "T10557": (662, "Sosyal medya ve siyaset sosyal medya çalışmaları"),
    "T12478": (749, "Eğitimde vikiler öğretim teknolojileri"),
    "T13321": (659, "Radyo, podcast ve dijital medya radyo programcılığı"),
    "T12942": (674, "Kültürel çalışmalar ve postmodernizm"),
    "T12028": (3, "Bilgi yönetimi ve paylaşımı bilgi modelleme ve ontolojiler"),
    "T13979": (647, "İletişim ve COVID-19 etkisi iletişim çalışmaları"),
    "T13317": (656, "Medya, iletişim ve eğitim medya okuryazarlığı"),
    # ---------- Environmental Engineering
    "T11312": (3010, "Toprak nemi ve uzaktan algılama tarımsal hidroloji"),
    "T12838": (1784, "Fotovoltaik sistemler ve sürdürülebilirlik güneş enerjisi sistemleri"),
    "T11164": (2878, "Uzaktan algılama ve LiDAR jeoinformatik"),
    "T12120": (2823, "Hava kalitesi izleme ve tahmini hava kirliliği süreçleri"),
    "T12126": (1735, "Deniz taşımacılığı emisyonları deniz mühendisliği"),
    "T13517": (2036, "Çevresel ve endüstriyel güvenlik imalat güvenliği"),
    "T12643": (1724, "Sürdürülebilirlik ve ekolojik sistem analizi yaşam döngüsü değerlendirmesi"),
    "T10766": (1166, "Kentsel ısı adası azaltımı beşeri coğrafyada kent"),
    "T10770": (3055, "Toprak jeoistatistiği ve haritalama toprak etüd ve haritalama"),
    "T11119": (2856, "Kentsel yağmur suyu yönetimi kentsel hidroloji"),
    "T11231": (1858, "Mikrobiyal yakıt hücreleri elektrokimyasal teknolojiler"),
    "T12247": (1868, "İnşaat malzemelerinde mikrobiyal uygulamalar malzeme bilimi"),
    "T13148": (1718, "Çevresel ve hava kalitesi yönetimi hava kirliliği ve gaz arıtma"),
    "T10894": (2858, "Yeraltı suyu akışı ve kirlenmesi yeraltı suyu hidrolojisi"),
    "T11302": (1861, "CO2 tutulumu ve jeolojik etkileşimler karbon yakalama mühendisliği"),
    "T12543": (2858, "Yeraltı suyu ve havza analizi yeraltı suyu hidrolojisi"),
    "T11490": (2859, "Yapay zeka ile hidrolojik tahmin yüzey suyu hidrolojisi"),
    "T11371": (1668, "Rüzgar ve hava akışı çalışmaları aerodinamik"),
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
        ", (11) doğrulama turu 4: Political Science and IR / Communication / Environmental Engineering."
    mevcut["duzeltmeler"] = sorted(kayitlar.values(), key=lambda k: k["topic_id"])
    HEDEF.write_text(json.dumps(mevcut, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{yeni} yeni düzeltme ({bos} zaten doğruymuş), toplam {len(kayitlar)}")


if __name__ == "__main__":
    main()
