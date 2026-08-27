# Durum Dosyası — topic_resolver_v4

Bu dosya projenin **güncel** durumunu tutar. Yeni bir karar/adım olduğunda
burası güncellenir.

Son güncelleme: 2026-08-26

---

## ⚠️ ÖNEMLİ: Bu proje sıfırdan başlıyor

**Önceki sürümlerde (`topic_resolver_v2`, `topic_resolver_v3`, `openalex_model_kopya`,
`extr`/v0/v1) söylenmiş/ölçülmüş/karar verilmiş HİÇBİR ŞEY bu proje için
doğru/geçerli/bağlayıcı kabul edilmeyecek.** Bu klasörler ayrı projeler,
ayrı kod tabanları, ayrı kararlar. Bu dosyanın ilerleyen bölümlerinde o
projelere yapılan referanslar (varsa) **sadece "orada şöyle bir şey
denenmiş" bilgisi** — doğrulanmış gerçek değil, tavsiye değil, başlangıç
noktası değil. Bu projede bir şeyin doğru/iyi/kazanan olup olmadığına karar
vermek için **burada, bu projenin kendi verisiyle, sıfırdan ölçülmesi**
gerekir. Önceki bir projede "X ölçüldü, Y kazandı" denmiş olması, bu projede
aynı sonucun çıkacağının garantisi değildir — farklı kod, farklı varsayımlar,
farklı hatalar içeriyor olabilir.

`topic_resolver_v2` hâlâ kendi başına, dokunulmadan çalışıyor (39/39 test
yeşil, arayüz doğrulandı, 2026-08-28 itibarıyla) — ama bu proje ondan
**bağımsız**, onun devamı ya da yükseltmesi değil.

---

## 1. Bu proje ne

Kullanıcı, bu sistemi **kendi kararlarıyla, baştan** kurmak istiyor.

---

## 2. Klasördeki dosyalar

**Kullanıcının koyduğu dosyalar:**
- `openalex_classification.md` — OpenAlex'in kendi resmi sınıflandırma
  sisteminin mimarisi üzerine araştırma notları
- `openalex_topics.csv` — OpenAlex'in 4516 topic'lik kataloğu, CSV formatında
- `UKOD_1.1_Konu_Listesi.xlsx` — UKOD taksonomisi, Excel formatında (kaynak
  belirsiz/kullanıcıya ait, `extr` projesindeki `nodes.json`'dan farklı/güncel
  olabilir — hangisinin esas alınacağı henüz netleşmedi)

**Ben ekledim (sadece ham veri, kod değil):**
- `data/raw/openalex_topics.json` — aynı katalog, JSON formatında (CSV'nin
  yanına, `topic_resolver_v2/data/raw/`'dan kopya, 2026-08 taze snapshot)
- `data/raw/ukod_nodes.json` — UKOD taksonomisinin `extr` projesindeki
  parse edilmiş hali (23 L1 / 230 L2 / 2856 L3-yaprak; id, level, tr, en,
  parent_id, path_tr, path_en alanları) — kullanıcının xlsx'iyle çakışabilir,
  hangisi kullanılacak netleşince biri elenebilir
- `data/eval/gold_dergipark_545.jsonl` — 545 gerçek DergiPark makalesi,
  hem TR hem EN başlık/abstract (`abstract_tr`, `abstract_en`), gerçek UKOD
  etiketleriyle (`gold_ids`, `gold_labels`, `gold_levels`, `gold_branches`) —
  `extr` projesinden kopya, değerlendirme/test için hazır

Bu dosyaların hiçbiri "doğru/kesin veri" anlamına gelmiyor — sadece ham
malzeme. İçerikleri de bu projede yeniden doğrulanmadan güvenilmemeli.

---

## 3. Yapılanlar

**Kaynak incelemesi (2026-08-26).** `docs/kaynaklar/openalex_classification.md`
içindeki 8 bağlantı incelendi, bulgular `docs/OPENALEX_REFERANS.md`'de.

**Doğrulanan üç şey:**

1. **Model etiketi -> topic id eşlemesi: `T{küme + 10000}`.** İndirili modelin
   etiketleri CWTS mikro-küme numarası taşıyor. Eşleme kontrol testiyle kesin
   doğrulandı (47 birebir isim eşleşmesi tam bu konumda, komşu kaymalarda 0).
   Katalogtaki 4516 topic'in tamamının modelde karşılığı var; ters yönde 5
   fazla sınıf var ve bunlar OpenAlex'in kendi üretim kodunda da elenen çöp
   kümeler (T13241, T12718, T13686, T13723, T14377).
2. **`UKOD_1.1_Konu_Listesi.xlsx` ile `ukod_nodes.json` aynı veri.** Satır
   satır karşılaştırıldı: 3109 düğüm, aynı seviye dağılımı, tek fark 6 kayıttaki
   çift boşluk. Seçim yapmaya gerek yok.
3. **Türkçe tokenizasyonu iki kat parçalanıyor.** mBERT sözlüğünde Türkçe
   kelime başına ~2.6 token, İngilizce ~1.3. `diyabet` -> `di ##ya ##bet`.
   Aynı 512 token penceresine Türkçe özetin yarısı sığıyor.

**Kurulan sistem (kod).** Uçtan uca çalışan taban:

    başlık + özet -> [OpenAlex modeli] -> topic -> [köprü] -> UKOD yaprağı

- `src/topic_resolver/catalog/` — OpenAlex (4516) ve UKOD (3109) okuyucuları
- `src/topic_resolver/topics/` — `TopicResolver` arayüzü + OpenAlex modeli
- `src/topic_resolver/bridge/` — v2'den devralınan köprü (4516/4516 kapsama)
- `src/topic_resolver/pipeline.py` — ikisini birleştiren boru hattı
- `scripts/resolve.py` — komut satırı arayüzü
- 19 test yeşil (2'si modeli yüklüyor, `-m "not slow"` ile atlanabilir)

Yerleşim ve gerekçeler: `docs/MIMARI.md`.

**Bilerek yapılmayanlar:**

- **Eşik/eleme kuralları taşınmadı.** OpenAlex üretimde küme başına elle
  ayarlanmış eşikler kullanıyor (0.04 / 0.80 / 0.95 ve kümülatif kesme).
  Bunlar İngilizce ağırlıklı veriye göre kalibre edildi; Türkçede skorlar
  belirgin biçimde düşük çıktığı için taşınmadı. Ham skor döndürülüyor,
  kalibrasyon ölçüm verisi gelince yapılacak.
- **Köprü yeniden doğrulanmadı.** v2'den olduğu gibi alındı.

---

## 4. Ölçülmemiş — açık sorular

Hiçbiri bu projede ölçülmedi; ölçüm seti gelmeden ilerlenemez.

1. **Türkçe girdiyi modele vermeden önce İngilizceye çevirmek işe yarar mı?**
   En güçlü ipucu bu: 2.6'ya karşı 1.3 token/kelime, ve üç örnekte 0.10-0.28'e
   karşı 0.88 güven skoru. NLLB-200-600M yerelde indirili.
2. **OpenAlex modeli mi, gömlem tabanlı arama mı?** v2 kendi verisinde
   R@1 0.315 ölçmüştü (turkish-e5-large + EN indeks). OpenAlex'in kendi
   ölçümü İngilizcede top-1 ~0.48. Farklı veri, farklı ölçüm — aynı sette
   yan yana konmadan kıyaslanamaz.
3. **BGE-M3 gömlem tabanlı aramada nasıl davranır?** v2'nin denemediği bir
   aday, yerelde indirili.
4. **Köprünün 905 yaprak tavanı ne kadar zarar veriyor?**
5. Eşiklerin Türkçe için kalibrasyonu.

---

## 5. Sırada ne var

**Ölçüm setini bekliyoruz.** Yukarıdaki soruların hiçbiri onsuz cevaplanamaz.
