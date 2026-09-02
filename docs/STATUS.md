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

### 4.1 L3 çalışması checkpoint — 2026-08-31

Kullanıcı kararıyla yukarıdaki örneklemli/çoğunlukla otomatik plan terk
edildi: bu katman kritik olduğu için **4516 topic'in tamamı**, kendi L2'sinin
tam L3 aday listesi görülerek tek tek anlamsal incelemeden geçirilecek.
Gömlem yalnızca aday sıralama sinyalidir; nihai kararı otomatik vermez.

- `ukod_koprusu/build_l3_candidates.py` eklendi. Her topic için kesinleşmiş
  L2, `(Diğer)` hariç bütün spesifik L3 çocukları, E5-base skorları ve
  `(Diğer)` fallback'i üretiliyor.
- Üretilen `ukod_koprusu/l3_adaylari_gomlem.json`: 4516/4516 benzersiz
  topic, 2627 spesifik L3, topic'lerin kullandığı 179 L2. Aday sayısı topic
  başına 2–61, medyan 14. `(Diğer)` semantik sıralamaya katılmıyor.
- İlk tur kararları `ukod_koprusu/l3_review_batches/review_*.json`
  partilerinde tutuluyor. Şema ve inceleme kuralları aynı klasördeki
  `README.md` dosyasında.
- **Checkpoint: kaynak `records[0:1450]` tamamlandı ve doğrulandı.** Toplam
  1450/4516 kayıt, 16 parti: 1135 high, 312 medium, 3 low; 337 `(Diğer)`;
  499 gömlem top-1 dışı spesifik seçim.
- Devam noktası: **`records[1450:1550]`**. Yeni parti başlatmadan önce
  kullanıcıdan devam komutu bekleniyor.
- `ukod_koprusu/validate_l3_reviews.py` mevcut partileri kaynak adaylara
  karşı doğruluyor. `build_l3_bridge.py`, 4516 inceleme tamamlanmadan nihai
  köprü yazmayı reddediyor.
- İlk tur tamamlandıktan sonra `build_l3_second_review_queue.py`; bütün
  `(Diğer)`, medium/low, gömlem top-1 dışı kararlar ile her L2'den yaklaşık
  %10 yüksek-güven denetim örneğini bağımsız ikinci tura çıkaracak.
- Henüz canlı köprüye bağlanmadı; `bridge/ukod_lookup.py` hâlâ mevcut L2
  köprüsünü kullanıyor. Eski/devre dışı L3 dosyaları kullanılmadı.

### 4.2 L3 tamamlandı — 2026-09-01

UKOD L3 çalışması üç aşamalı inceleme ile tamamlandı ve canlı köprüye
bağlandı:

- İlk tur: 4516/4516 topic, kendi L2'sinin tam L3 aday havuzu üzerinden
  incelendi.
- Kör ikinci tur: `(Diğer)`, medium/low güven, gömlem top-1 dışı kararlar
  ve L2-katmanlı denetim örnekleri olmak üzere 3095/3095 kayıt bağımsız
  incelendi. İlk turla 1743 karar aynı kaldı; 1352 ayrışma oluştu.
- Üçüncü tur (adjudication): 1352/1352 ayrışma, iki kararın gerekçeleri ve
  tam aday listesi görülerek nihai seçime bağlandı.
- Nihai çıktı: `data/processed/ukod_bridge_level3_reviewed.json` — 4516
  topic; 1421 yalnız ilk tur, 1743 ilk+ikinci tur uzlaşısı, 1352
  adjudication kararı; 1230 `(Diğer)` yaprağı.
- `bridge/ukod_lookup.py` bu dosya varsa varsayılan olarak L3 yaprağını
  döndürür. Nihai dosya yoksa veya `duzeltmeleri_uygula=False` verilirse
  önceki L2 taban köprüsüne geri düşer.
- `tests/test_ukod_l3_bridge.py` eklendi; test paketi **28 passed**.
- `l3_review_batches/invalid_review_028`–`031` dosyaları denetimde
  reddedilen ara çıktılardır; `review_*.json` deseniyle yüklenmez ve nihai
  köprüde kullanılmaz.

### 4.3 L3 bağımsız denetim + 7 düzeltme — 2026-09-02

Codex'in L3 çalışması bittikten sonra Claude tarafından bağımsız kalite
denetimi yapıldı (yapısal bütünlük + içerik örneklemesi, WoS/YÖK'teki gibi
gerçek OpenAlex açıklamasına karşı çapraz kontrol):

- **Yapısal bütünlük:** kusursuz — 4516/4516, dangling referans yok, `_meta`
  istatistikleri içerikle tutarlı, testler yeşil.
- **Bulgu 1 (OpenAlex kaynaklı, düzeltilemez):** 13 L2'de `(Diğer)` oranı
  ≥%50 — kazıldığında sebebi OpenAlex'in kendi topic→subfield etiketlemesinin
  bazı kümelerde bozuk olması (örn. "SAS software applications and methods"
  adlı topic OpenAlex'te "Biomedical Engineering" subfield'ine etiketli ama
  içeriği plazma kataliz kimyası). L3 turu bunu doğru yönetmiş, zorlama
  yapmadan `(Diğer)`e düşürmüş — hata değil, veri tavanı.
- **Bulgu 2 (L2-kilitlenmesi, kısmen düzeltildi):** Bu oturumun daha erken
  bir aşamasında (subfield→L2 taban kararı) sadece 7 subfield topic
  seviyesinde bölünmüştü; geri kalanlar topluca tek L2'ye kilitlendi. Bu,
  bazı topic'lerin gerçek doğru kardeş-L2'ye hiç erişememesine yol açıyor
  (örn. "Law" subfield'inin 40 topic'i topluca "Hukuk" L2'sine kilitli, ama
  UKOD'da "Fikri Mülkiyet Hukuku" gibi özel yapraklar kardeş L2'lerde).
  Kapsamı tam taranmadı, düşük yüzlerce topic'i etkileyebilir.
- **Bulgu 3 (gerekçe kalitesi):** 205 kayıtta jenerik/kalıp gerekçe
  ("en iyi anlam uyumunu gösteriyor"), 3 ilk-tur grubunda (023, 024, 027)
  yoğunlaşmış. Bunlardan 103'ü hem `first_only` (ikinci tur hiç görmemiş)
  hem "yüksek güven" — yani hiç çapraz kontrol edilmemiş.
- **103 kayıt elle gözden geçirildi** (kullanıcıyla 50+53 gruplarında),
  gerçek OpenAlex açıklamasına karşı doğrulanarak. **7 gerçek hata** bulundu
  ve düzeltildi: T10759 (Translation Studies → Çeviribilim/Dil Çalışmaları,
  Bulgu 2 örneği), T11063 (Rough Sets and Fuzzy Logic → Hesaplamalı Mantık
  ve Biçimsel Diller), T12016 (Web Data Mining → Bilgi Modelleme, Yönetim ve
  Ontolojiler), T11008 (Aerodynamics and Acoustics in Jet Flows → Uzay
  Mühendisliği (Diğer), hiçbir aday akustiğe uygun değildi), T13842
  (Intellectual Property Law → Fikri Mülkiyet Hukuku, Bulgu 2 örneği),
  T11082 (Spacecraft Dynamics and Control → Uydu/Uzay Aracı Tasarımı,
  "Uçuş Dinamiği" atmosfer-içi uçuşu ifade ediyordu), T11133 (UAV
  Applications and Optimization → Uzay Mühendisliği (Diğer), konu
  kablosuz iletişim/ağdı, aviyonikle ilgisi yoktu).
- Düzeltilen kayıtlar `decision_stage: "manual_audit_correction"` ile
  işaretlendi, `_meta` güncellendi. Testler yeniden çalıştırıldı: **28
  passed**, yapısal doğrulama (L3→L2 ebeveyn tutarlılığı, `is_other`
  tutarlılığı) tekrar 0 hata verdi.

### 4.4 L3 ek turlar: kalan first_only + L2 taban kilitlenmesi taraması — 2026-09-02

§4.3'ün ardından denetim iki koldan genişletildi:

**A) Kalan 1318 first_only kayıt (103'ün dışındakiler), 200'erlik 6 grup
halinde tamamı gözden geçirildi** (gerçek OpenAlex açıklamasına karşı
çapraz kontrol). **0 gerçek hata bulundu.** Onlarca "şüpheli görünen" seçim
derinlemesine incelendi; büyük kısmı konu **başlığının** yanıltıcı olduğu
ama gerçek **açıklamanın** seçilen L3 ile tam örtüştüğü durumlardı (OpenAlex
kendi topic isimlendirmesinde tutarsız — Bulgu 1'in bir uzantısı, bkz.
"Flannery O'Connor and Thomas Merton" adlı topic'in aslında iş dünyası barış
inşası hakkında olması gibi örnekler).

**B) Bulgu 2'nin (subfield→L2 taban kilitlenmesi) sistematik taraması
başladı.** 245 subfield'in taban kararından 158'i hiç "belirsiz"
işaretlenmemişti (ilk turda hiç sorgulanmadı) — bunlar 50'şerlik gruplarla
tarandı, gerçek OpenAlex içeriğine karşı doğrulanarak. **3 subfield'de
sistemik hata bulundu:**

- **"Classics"** (5 topic) → yanlışlıkla "Eskiçağ Tarihi"ne kilitliydi,
  gerçek içerik Bizans/Ortaçağ/Rönesans (UKOD'da tam isim eşleşen "Bizans
  Tarihi" yaprağı bulundu).
- **"Fuel Technology"** (1 topic) → "Petrol Mühendisliği"ne kilitliydi,
  içerik kömür sanayii ("Maden Mühendisliği > Kömür" doğru).
- **"Orthopedics and Sports Medicine"** (7 topic, 2'si etkilendi) →
  topluca "Egzersiz ve Spor Bilimleri"ne kilitliydi, 2 topic saf
  ortopedik/tıbbi içerikti, spor bağlamı yoktu ("Klinik Tıp Bilimleri >
  Ortopedi" doğru).

Kullanıcının **"Law" (40 topic) ve "Architecture" (4 topic)** subfield'lerini
özellikle işaret etmesi üzerine bu ikisi ayrıca derinlemesine tarandı —
**10 ek hata** bulundu: Architecture'da 1 (Engineering Education yanlışlıkla
Mimarlık'a düşmüştü), Law'da 9 — çoğu kardeş L2'lerdeki tam isim eşleşen
özel yapraklara (Sözleşme Hukuku, Avrupa Birliği Hukuku, Mülkiyet Hukuku,
Hayvan Hakları, Çevre Hukuku, Anayasa Hukuku vb.) taşındı. Kullanıcı ayrıca
kendi okuduğu bir makaleden (**T12652 "International Maritime Law Issues"**,
UNCLOS/deniz hukuku) bir hata buldu — "Management, Monitoring, Policy and
Law" subfield'inin (34 topic) "Çevre Yönetimi"ne kilitlenmesinden
kaynaklanıyordu; aynı subfield'de 1 topic daha (T13756, uluslararası çevre
hukuku) aynı sebeple yanlıştı, ikisi de "Çevre ve Kaynaklar Hukuku"/
"Uluslararası ve Karşılaştırmalı Hukuk" kardeş L2'lerine taşındı. Subfield'in
kalan 32 topic'i gerçekten çevre yönetimi konusu, doğru yerdeydi.

**Toplam bu turda: 15 subfield taban kararı incelendi (158'in tamamı) + 2
büyük subfield (Law, Architecture) + 1 subfield kullanıcı bulgusuyla
(Management, Monitoring, Policy and Law) derinlemesine tarandı. 20 ek
düzeltme yapıldı** (5+1+2 taban taramasından, 10 Law/Architecture'dan, 2
Management/Monitoring/Policy/Law'dan). Testler her adımda yeniden koşuldu,
hep yeşil.

**Toplam elle düzeltme sayısı (§4.3+4.4 birlikte): 27** — `_meta.
manual_audit_correction_count`. `other_count`: 1218.

**Hâlâ sistematik taranmamış:**
- 158'in dışındaki 87 "belirsiz" işaretli subfield kararı (bunlardan 7'si
  §4.1'de düzeltilmişti, kalan ~80'i incelenmedi).
- 7 topic-seviyesi bölünmüş subfield dışındaki ~236 subfield'in her biri
  için "Law/Architecture/Management-Monitoring-Policy-Law" türü gizli
  kilitlenme riski — sadece kullanıcının işaret ettiği ve rastgele
  seçilenler tarandı, tam tarama yapılmadı. Çok topic'i olan (>15) ve
  "(Diğer)" oranı orta-yüksek olan subfield'ler öncelikli risk grubu.

---

### 4.5 Aynı hatanın diğer köprülere sızması: YÖK + WoS düzeltmesi — 2026-09-02

§4.4'te UKOD için düzeltilen T12652/T13756 (Management, Monitoring, Policy
and Law subfield'inin kilitlenmesi) hatasının **diğer üç köprüde de var olup
olmadığı** kontrol edildi — kullanıcı gerçek dünyada, sisteme kendi verdiği
bir makaleyi (Doğu Akdeniz deniz hukuku, MEIS Adası) sorgulayarak YÖK
tarafında da aynı hatayı bağımsız olarak buldu ("0.432 Çevre Mühendisliği"
demiş).

Dört köprü tek tek kontrol edildi:

- **UKOD**: zaten §4.4'te düzeltilmişti.
- **YÖK**: **hatalı** — her iki topic de kod 36 "Çevre Mühendisliği"ne
  kilitliydi. `data/processed/yok_bridge_duzeltmeleri.json`'a 2 yeni kayıt
  eklenerek kod 93 "Hukuk"a düzeltildi (toplam düzeltme 342 → 344).
- **Scopus**: **doğru** — ASJC kategorisi zaten subfield ile birebir aynı
  isimde ("Management, Monitoring, Policy and Law"), kilitlenme riski yok.
  Düzeltme gerekmedi.
- **WoS**: **hatalı** — `SUBFIELD_TO_WOS` taban sözlüğünde aynı subfield
  "Environmental Studies"e kilitliydi, oysa WoS'ta bağımsız bir "Law"
  kategorisi zaten var. `data/processed/wos_bridge_duzeltmeleri.json`'a 2
  yeni kayıt eklenerek "Law"a düzeltildi (toplam düzeltme 407 → 409).

Her iki düzeltme de `load_yok_bridge()` / `load_wos_bridge()` ile doğrulandı
ve tam test paketi (`pytest tests/ -q`) 28/28 yeşil kaldı.

**Çıkarım:** "subfield→hedef kategori taban kilitlenmesi" deseni tek bir
köprüye özgü değil — aynı taban mantığını kullanan tüm köprülerde (UKOD,
YÖK, WoS) tekrarlanabilir; sadece hedef taksonomi subfield ile birebir aynı
isimde bir kategori barındırdığında (Scopus'ta olduğu gibi) risksiz kalıyor.
§4.4'teki "hâlâ sistematik taranmamış" notu bu üç köprü için de geçerli hale
geldi — ileride sistematik tarama yapılırsa dördünün birlikte kontrol
edilmesi gerekir.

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
