# Klasör yapısı — ne nereye

Kurulum tarihi: 2026-08-26. Bu dosya **yerleşimi** anlatır; hangi yöntemin
kullanılacağına dair bir karar içermez (o kararlar `STATUS.md`'de).

## Tasarımın dayandığı tek varsayım

Boru hattı üç aşamalı ve **aşamalar birbirinden bağımsız değiştirilebilir**:

```
başlık + abstract  ──►  [1] topic bulma  ──►  OpenAlex topic (T-id)
                                                     │
                                                     ▼
                                              [2] köprü  ──►  UKOD yaprağı
```

Aşama [1] için birden fazla yöntem (indirili OpenAlex modeli, gömlem tabanlı
arama, ikisinin karışımı) yan yana durabilsin ve **aynı ölçümle**
karşılaştırılabilsin diye ortak bir arayüzün arkasına konuyor. Aynısı gömlem
modelleri için de geçerli — model adı bir parametre, kod değil.

Her şey **offline** çalışır: ağ isteği yok, modeller HF önbelleğinden gelir.

## Dizinler

| Dizin | Ne var | Kural |
|---|---|---|
| `data/raw/` | Kaynak veri | **Asla elle düzenlenmez, üretilmez.** Dışarıdan geldiği hâliyle durur. |
| `data/processed/` | Türetilmiş veri | Koddan yeniden üretilebilir olmalı. Silinse kayıp olmamalı. |
| `data/eval/` | Değerlendirme setleri | Ölçümün zemini. Kullanıcı sağlayacak. |
| `src/topic_resolver/` | Kütüphane kodu | Yan etkisiz, import edilebilir. Yol sabiti gömülmez. |
| `src/topic_resolver/catalog/` | OpenAlex + UKOD kataloglarını okuma | |
| `src/topic_resolver/topics/` | **Aşama [1]** — takılabilir topic bulucular | Ortak arayüz: `(başlık, abstract) -> [(T-id, skor)]` |
| `src/topic_resolver/embed/` | Gömlem sağlayıcıları + vektör önbelleği | Model adı parametre. |
| `src/topic_resolver/bridge/` | **Aşama [2]** — hazır köprüyü uygulama | Çalışma anında sadece sözlük araması. |
| `src/topic_resolver/bridge/build/` | Köprüyü yeniden üretme | Tek seferlik/çevrimdışı; canlı yolda çalışmaz. |
| `experiments/` | A/B denemeleri, tek seferlik scriptler | Dağınık olabilir, kütüphane buradan import etmez. |
| `eval/` | Ölçüm koşumları | `eval/raporlar/` çıktıları tutar. |
| `scripts/` | Çalıştırılabilir girişler (CLI, arayüz) | İnce olmalı; mantık `src/`'de. |
| `tests/` | Testler | |
| `artifacts/` | Gömlem önbellekleri vb. | **Repoya girmez** (.gitignore). Yeniden üretilebilir. |
| `docs/kaynaklar/` | Dış kaynak notları | |

## data/raw/ içeriği ve doğrulanmış durumu

- `openalex_topics.json` / `openalex_topics.csv` — 4516 topic, aynı içeriğin
  iki formatı. Alanlar: display_name, description, 10 keyword, wikipedia,
  subfield/field/domain, siblings.
- `ukod_nodes.json` — 3109 düğüm (23 L1 / 230 L2 / 2856 L3-yaprak).
- `UKOD_1.1_Konu_Listesi.xlsx` — yukarıdakinin kaynağı.
  **Doğrulandı (2026-08-26): ikisi birebir aynı veri.** Satır sayısı, seviye
  dağılımı, her satırın TR/EN metni aynı; tek fark 6 kayıttaki çift boşluk.
  `ukod_nodes.json` ayrıca `parent_id`/`path_tr`/`path_en` türetiyor.
- `ukod_bridge_level1.json` — OpenAlex field (26) → UKOD L1 (23), elle.
- `ukod_bridge_level2.json` — subfield (252) → UKOD L2 (230), daraltılmış
  havuzdan elle.
- `ukod_bridge_level3.json` — topic (4516) → UKOD yaprak, **4516/4516 kapsama**,
  fallback yok. Yalnızca **905 farklı yaprak** kullanılıyor (2856'nın %32'si).
  `topic_resolver_v2`'den olduğu gibi alındı; burada yeniden doğrulanmadı.

## Bilinen, ölçülmemiş sorunlar

Bunlar gözlem; hiçbiri bu projede ölçülmedi.

1. **Köprünün aday havuzu hatası.** Adım 3'ün havuzu Adım 2'nin seçtiği tek
   bir UKOD L2'sinin çocuklarıyla sınırlı. Bir topic OpenAlex'te beklenmedik
   bir subfield altındaysa doğru yaprak havuzda hiç bulunmuyor
   (ör. `Archaeological Research and Protection` → "Space and Planetary
   Science" subfield'i → "Hava Kirliliği Süreçleri"). Gömlem modelini
   değiştirmek bu sınıf hatayı çözmez.
2. **Türkçede düşük güven.** İndirili mBERT modeli İngilizce örnekte 0.88,
   Türkçe iki örnekte 0.28 ve 0.10 top-1 skoru verdi (3 örnek, anekdot).
3. **5 çöp sınıf.** Model 4521 sınıf üretiyor, katalogda 4516 var. Fazla olan
   T13241, T12718, T13686, T13723, T14377 — OpenAlex'in kendi üretim kodunda
   bastırdığı kümeler. Bizde de bastırılmalı.
