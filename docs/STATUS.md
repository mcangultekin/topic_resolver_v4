# Durum Dosyası — topic_resolver_v4

Bu dosya projenin **güncel** durumunu tutar. Yeni bir karar/adım olduğunda
burası güncellenir.

Son güncelleme: 2026-08-28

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

## 3. Sırada ne var

Henüz netleşmedi — mimari, yöntem, hiçbir teknik karar verilmedi. Kullanıcı
yönü belirleyecek.
