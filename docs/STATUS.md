# Durum Dosyası — topic_resolver_v4

Bu dosya projenin **güncel** durumunu tutar. Yeni bir karar/adım olduğunda
burası güncellenir.

Son güncelleme: 2026-08-31

---

## 1. Bu proje ne

`başlık + özet -> OpenAlex topic (4516) -> dört paralel köprü` sistemi.
OpenAlex'in topic kataloğu tek ortak "kaynak" katman; ondan dört ayrı
sınıflandırma sistemine köprü kuruluyor:

- **UKOD** — Avustralya/Yeni Zelanda Araştırma Alanları Sınıflandırması
  (ANZSRC) çevirisi görünen 3 seviyeli Türkçe taksonomi (23 L1 / 230 L2 /
  2857 L3-yaprak)
- **WoS** — Web of Science Core Collection Subject Category (254, düz liste)
- **Scopus** — ASJC (All Science Journal Classification, 334, düz liste)
- **YÖK** — Ulusal Tez Merkezi konu tasnifi (194, düz liste)

Dördü de `scripts/arayuz.py`'de aynı ekranda, aynı sorgu için yan yana
gösteriliyor (`http://localhost:8767`).

---

## 2. Genel mimari (dört köprünün ortak kalıbı)

Her köprü iki katmandan oluşuyor:

1. **Taban katman** (`data/raw/<sistem>_bridge_level2.json`) — OpenAlex'in
   245 subfield'inin her biri, hedef sistemde tek bir kategoriye bağlanır.
   4516 topic'in tamamı kendi subfield'inden bu bağı miras alır. Bu yüzden
   her köprü **her zaman 4516/4516 kapsıyor**, boş kalan topic yok.
2. **Düzeltme katmanı** (`data/processed/<sistem>_bridge_duzeltmeleri*.json`)
   — bazı subfield'ler aslında hedef sistemde birden fazla kategoriye
   karşılık geliyor (örn. OpenAlex'in "Sociology and Political Science"
   subfield'i WoS'ta Sociology/Political Science/Law/History/... gibi 8+
   kategoriye dağılıyor). Bu subfield'lerin topic'leri tek tek elle
   incelenip doğru kategoriye atanıyor; taban katmanın üzerine biner.

Yöntem: subfield (ya da topic) metnini gömlem modeliyle
(`intfloat/multilingual-e5-base`) hedef listeye karşı embed edip top-K aday
çıkarmak, sonra **adaylara körü körüne güvenmeden** hedef listenin tamamına
bakarak elle doğrulamak — çünkü doğru cevap sık sık top-K'da hiç çıkmıyor
(WoS/YÖK/UKOD'da defalarca gözlemlendi). Büyük inceleme turları bir fork'a
(arka planda çalışan alt-ajan) yaptırılıp, sonra kullanıcıyla 30-50'şerlik
gruplar halinde birlikte gözden geçirildi.

---

## 3. Sistem sistem durum

### WoS — tamamlandı
- `wos_subject_categories/` — kaynak CSV, build script, gömlem/inceleme
  ara dosyaları
- Taban: 245 subfield → WoS kategorisi (elle hazırlanmış `SUBFIELD_TO_WOS`
  dict)
- Düzeltme: 407 topic elle doğrulandı (Sociology and Political Science 224,
  Political Science and IR 118, + Nuclear/Geography/Atomic-Optics gibi
  "temiz ama çok-kategorili" subfield'lerin 65 topic'i)
- `catalog/wos.py`, `bridge/wos_lookup.py`, `pipeline.py`/`arayuz.py`'ye
  bağlı, canlı

### Scopus — tamamlandı
- `scopus_subjects/` — kaynak CSV, build script
- Taban: OpenAlex subfield adları Scopus ASJC adlarıyla **doğrudan isim
  eşleşmesi** kuruyor (244/245 otomatik, OpenAlex'in subfield taksonomisi
  büyük ihtimalle Scopus ASJC'den türetilmiş) — WoS'taki gibi ağır elle
  inceleme gerekmedi
- Düzeltme: sadece 7 subfield'de field-bağlamlı istisna (Biochemistry/
  Genetics/Microbiology/Neurology/Pharmacology/Physiology/Archeology —
  aynı isim iki farklı OpenAlex field'inde tekrarlanıyor, Scopus'ta da
  "(medical)/(clinical)" gibi ayrı karşılıkları var), 107 topic etkilendi
- `catalog/scopus.py`, `bridge/scopus_lookup.py`, bağlı, canlı

### YÖK — tamamlandı
- `yok_tez_konulari/` — tez.yok.gov.tr'nin konu seçim sayfasından çekilen
  194 kategori (kod/tr/en), build script
- Taban: 245 subfield → YÖK kategorisi, gömlem + elle doğrulama (YÖK kaba
  bir liste olduğu için isim eşleşmesi yetersizdi, WoS gibi ağır iş oldu)
- Düzeltme: 342 topic elle doğrulandı (aynı iki büyük subfield, WoS'takiyle
  paralel)
- `catalog/yok.py`, `bridge/yok_lookup.py`, bağlı, canlı

### UKOD — L2 seviyesinde tamamlandı, L3 (yaprak) seviyesi bekliyor
**Önceki UKOD çalışması (bu projenin erken döneminden, `data/raw/
ukod_bridge_level3.json` + `data/processed/ukod_bridge_duzeltmeleri.json`)
tamamen terk edildi — kullanıcı isteğiyle sıfırdan, incelenmeden kuruldu.**
Eski dosyalar hâlâ diskte duruyor ama hiçbir kod onları kullanmıyor.

Yeni çalışma `ukod_koprusu/` klasöründe:

1. **Veri düzeltmeleri** (`data/raw/ukod_nodes.json` üzerinde, kaynağın
   kendisinde): eksik İngilizce çeviri (Sosyal Hizmetler → Social Work),
   yanlış İngilizce çeviri (Eğitimde Ölçme ve Değerlendirme'nin `en` alanı
   "Open and Distance Learning" yazıyordu, düzeltildi + 5 çocuk düğümün
   `path_en`'i de düzeltildi), kopya/yanlış isimli "(Diğer)" yaprağı
   (Senkrotronlar ve Hızlandırıcılar altında). Artık 230/230 L2'nin
   "(Diğer)" yaprağı var, L3 sayısı 2856'dan **2857**'ye çıktı
   (`catalog/ukod.py`'deki `EXPECTED_LEVEL_COUNTS` güncellendi).
2. **field↔L1, subfield↔L2, topic↔L3 karşılığı netleştirildi.** UKOD'un
   isimleri OpenAlex'le örtüşmüyor (Scopus gibi değil, WoS gibi) ama
   *yapısı* (23/230/2857) OpenAlex'in field/subfield/topic yapısına
   (26/245/4516) çok yakın — yani asıl iş subfield↔L2 seviyesinde, WoS'taki
   254 düz listeye göre çok daha isabetli yapılabildi.
3. **Taban katman** (`data/raw/ukod_bridge_level2.json`) — 245 subfield →
   L2, `ukod_koprusu/subfield_l2_reviewed.json`'dan (245/245 elle
   doğrulandı, 7 düzeltme).
4. **Düzeltme katmanı** (`data/processed/ukod_bridge_duzeltmeleri2.json`)
   — 7 büyük/karışık subfield'in topic seviyesinde bölünmesi: Sociology
   and Political Science (224), Education (137), Political Science and
   International Relations (118), Plant Science (90), Philosophy (49),
   History (44), Nuclear and High Energy Physics (13) = **675 topic**,
   tamamı elle doğrulandı (209 "belirsiz" işaretliydi, sadece 1 düzeltme
   gerekti — fork'un ilk turu çok kaliteliydi).
5. `bridge/ukod_lookup.py` (yeni, eski `bridge/lookup.py`'nin yerine)
   `pipeline.py`/`arayuz.py`'ye bağlandı, canlı çalışıyor.

**Eksik: L3 (yaprak) seviyesi.** Şu an her topic bir **L2** düğümüne kadar
iniyor, kendi L2'sinin altındaki spesifik L3 yaprağına değil. Yani UKOD
köprüsü, WoS/Scopus/YÖK'ten farklı olarak henüz "en spesifik" seviyede
değil — bir seviye daha kaba duruyor.

---

## 4. Sırada ne var: UKOD'un L3 (yaprak) seviyesi

Plan (kullanıcıyla konuşuldu, henüz uygulanmadı):

- 4516 topic'in her biri zaten bir L2'ye bağlı (yukarıdaki taban+düzeltme
  katmanlarından). Her L2'nin altında ortalama ~12 L3 yaprağı var
  (2857/230), bunlardan biri her zaman o L2'nin kendi "(Diğer)" yaprağı.
- Her topic'i **sadece kendi L2'sinin küçük aday havuzuna** (tam liste,
  ~12 öğe) karşı gömlemle eşleştirmek — WoS/YÖK'teki "top-5'te doğru cevap
  bile çıkmıyor" sorunu, aday havuzu bu kadar küçülünce büyük ölçüde
  ortadan kalkar.
- İyi bir eşleşme skoru varsa spesifik L3'e, düşükse (skor eşiği altında)
  o L2'nin "(Diğer)" yaprağına düşürmek.
- **4516'sını tek tek elle onaylamak ölçek olarak gerçekçi değil**
  (WoS/YÖK/UKOD'un topic-seviyesi turları toplasa bile ~2000 kaydı
  geçmiyordu, burada tek başına 4516 var) — bu yüzden çoğunlukla otomatik
  ilerlenecek, sadece düşük güvenli/sınırda kalan bir örneklem elle
  kontrol edilecek. Kesin eşik/örnekleme yöntemi henüz kararlaştırılmadı.

---

## 5. Bilinmesi gerekenler / dikkat noktaları

- Bu oturumdaki tüm WoS/Scopus/YÖK/UKOD işi, projenin **çok daha eski**
  (2026-08-26 tarihli, yukarıdaki eski bölümlerde anlatılan) OpenAlex↔UKOD
  taban sistemine ek olarak geldi — o eski sistemin doğrulanmamış model
  kalibrasyonu, eşik sorunları vb. hâlâ geçerli, bu dosyanın 6-9. eski
  bölümlerinde korunuyor (aşağıda).
- `data/raw/ukod_bridge_level3.json` ve `data/processed/
  ukod_bridge_duzeltmeleri.json` (eski UKOD köprüsü) hâlâ diskte duruyor
  ama artık hiçbir kod tarafından okunmuyor — silinmedi, sadece devre dışı.
  İstenirse temizlenebilir.
- WoS/Scopus/YÖK/UKOD çalışmasının hepsi `intfloat/multilingual-e5-base`
  gömlem modeliyle yapıldı, `.venv/bin/python` üzerinden.

---

## 6. Eski bölüm (2026-08-26 tarihli, OpenAlex↔UKOD taban sistemi) — hâlâ geçerli, değişmedi

Aşağıdaki bölümler bu dosyanın önceki halinden aynen korunuyor; yukarıdaki
dört-köprü çalışması bunun **üzerine eklendi**, yerine geçmedi.

### 6.1 Doğrulanan üç şey

1. **Model etiketi -> topic id eşlemesi: `T{küme + 10000}`.** İndirili modelin
   etiketleri CWTS mikro-küme numarası taşıyor. Eşleme kontrol testiyle kesin
   doğrulandı (47 birebir isim eşleşmesi tam bu konumda, komşu kaymalarda 0).
   Katalogtaki 4516 topic'in tamamının modelde karşılığı var; ters yönde 5
   fazla sınıf var ve bunlar OpenAlex'in kendi üretim kodunda da elenen çöp
   kümeler (T13241, T12718, T13686, T13723, T14377).
2. **`UKOD_1.1_Konu_Listesi.xlsx` ile `ukod_nodes.json` aynı veri.** Satır
   satır karşılaştırıldı: 3109 düğüm, aynı seviye dağılımı, tek fark 6 kayıttaki
   çift boşluk. Seçim yapmaya gerek yok. *(Not: `ukod_nodes.json` bu oturumda
   3 veri hatası için düzeltildi, bkz. yukarı §3.)*
3. **Türkçe tokenizasyonu iki kat parçalanıyor.** mBERT sözlüğünde Türkçe
   kelime başına ~2.6 token, İngilizce ~1.3. `diyabet` -> `di ##ya ##bet`.
   Aynı 512 token penceresine Türkçe özetin yarısı sığıyor.

### 6.2 Kurulan sistem (kod) — taban

    başlık + özet -> [OpenAlex modeli] -> topic -> [köprü] -> UKOD/WoS/Scopus/YÖK

- `src/topic_resolver/catalog/` — OpenAlex, UKOD, WoS, Scopus, YÖK okuyucuları
- `src/topic_resolver/topics/` — `TopicResolver` arayüzü + OpenAlex modeli
- `src/topic_resolver/bridge/` — dört köprü modülü
- `src/topic_resolver/pipeline.py` — hepsini birleştiren boru hattı
- `scripts/arayuz.py` — tarayıcı arayüzü
- `scripts/resolve.py` — komut satırı arayüzü

### 6.3 Bilerek yapılmayanlar

- **Eşik/eleme kuralları taşınmadı.** OpenAlex üretimde küme başına elle
  ayarlanmış eşikler kullanıyor (0.04 / 0.80 / 0.95 ve kümülatif kesme).
  Bunlar İngilizce ağırlıklı veriye göre kalibre edildi; Türkçede skorlar
  belirgin biçimde düşük çıktığı için taşınmadı. Ham skor döndürülüyor,
  kalibrasyon ölçüm verisi gelince yapılacak.

### 6.4 Ölçülmemiş — açık sorular

1. **Türkçe girdiyi modele vermeden önce İngilizceye çevirmek işe yarar mı?**
   En güçlü ipucu bu: 2.6'ya karşı 1.3 token/kelime, ve üç örnekte 0.10-0.28'e
   karşı 0.88 güven skoru. NLLB-200-600M yerelde indirili.
2. **OpenAlex modeli mi, gömlem tabanlı arama mı?** v2 kendi verisinde
   R@1 0.315 ölçmüştü (turkish-e5-large + EN indeks). OpenAlex'in kendi
   ölçümü İngilizcede top-1 ~0.48. Farklı veri, farklı ölçüm — aynı sette
   yan yana konmadan kıyaslanamaz.
3. **BGE-M3 gömlem tabanlı aramada nasıl davranır?** v2'nin denemediği bir
   aday, yerelde indirili.
4. Eşiklerin Türkçe için kalibrasyonu.
