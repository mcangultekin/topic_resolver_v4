# OpenAlex'in kendi konu sınıflandırma sistemi — kaynak incelemesi

`openalex_classification.md`'deki 8 bağlantının detaylı incelemesi.
Tarih: 2026-08-26. Bu dosya **OpenAlex'in ne yaptığının** kaydıdır;
bu projenin ne yapacağına dair bir karar değildir.

## 1. Taksonomi nasıl kuruldu (CWTS tarafı)

- Kaynak: OpenAlex 21 Kasım 2023 snapshot'ı, 2000–2023 arası **71M yayın**,
  **1.715 milyar atıf bağlantısı**.
- Yöntem: *extended direct citation approach* + **Leiden algoritması**
  (kelime/metin değil, **saf atıf ağı kümeleme**).
- 3 seviyeli hiyerarşi: **20 / 917 / 4521** küme. Her yayın her seviyede
  **tek** bir kümeye atanır (örtüşme yok).
- Hesaplama maliyeti: ~70 saat, 200GB RAM.
- Etiketleme: **GPT-3.5-Turbo**, her kümenin en çok atıf alan 250 yayınının
  başlıklarıyla besleniyor; çıktı: kısa etiket (≤3 kelime), uzun etiket
  (≤8 kelime), keywords, summary. Toplam maliyet ~50 USD.
- Sonra bu 4521 mikro-küme Scopus **ASJC** kategorilerine eşlenerek
  domain/field/subfield hiyerarşisi kuruluyor → OpenAlex'te yayınlanan
  **4 domain / 26 field / 252 subfield / 4516 topic**.
- Veri: Zenodo 10560276 (`classification_openalex_2023nov.zip`, 1.04 GB).
- Leiden Ranking'in kendi kullanımı farklı: 4521 mikro-alan → 284 OpenAlex
  L1 concept → 5 ana alan; oradaki eşleme "%20 örtüşme" kuralıyla ve
  kesirli (bir yayın birden fazla ana alana ait olabiliyor).

**Kritik nokta:** Taksonominin kendisi metinden değil, atıf ağından doğdu.
Etiketler kümeleme *sonrası* üretildi. Yani "konu" tanımı = "birbirine sık
atıf yapan yayın topluluğu".

## 2. Sınıflandırma modeli (OpenAlex tarafı, v1)

Repo: `ourresearch/openalex-topic-classification`, `v1/` altında.
Eğitim verisi = CWTS'in yukarıdaki etiketlemesi (yani model, atıf-kümeleme
etiketlerini metinden tahmin etmeyi öğreniyor — bir **damıtma/distillation**).

### 2.1 İki aşamalı mimari

**Aşama A — dil modeli (fine-tune):**
- Taban: `bert-base-multilingual-cased` (mBERT, 119547 token sözlük, 512 max).
- Girdi formatı (birebir):
  - `"<TITLE> {title}\n<ABSTRACT> {abstract}"`
  - sadece başlık: `"<TITLE> {title}"`
  - sadece abstract: `"<TITLE> NONE\n<ABSTRACT> {abstract}"`
  - abstract 30 karakterden kısaysa yok sayılıyor; 2500 karakterde kesiliyor.
- Çıktı: **4521 sınıf** softmax. Etiket metni = `"{cluster_id}: {long_label}"`.
- Eğitim: 4.3M train / ~240k val, batch 256, 20 epoch hedefi ama
  early stopping (patience=1) ile **8. epoch'ta durdu**.
  Adam + WarmUp, init_lr 6e-5, 500 warmup, PolynomialDecay, 335420 adım.
  `model.bert.embeddings.trainable = False` (embedding katmanı donduruldu).
- **Ölçülen doğruluk (model card, train accuracy):**
  epoch 0: 0.3839 → epoch 7: **0.4846**. Val loss 3.0660'ta dipliyor
  (epoch 6), sonra artıyor.
  → *Sadece başlık+abstract ile 4521 sınıfta top-1 ≈ %48.*
- Yayında: `OpenAlex/bert-base-multilingual-cased-finetuned-openalex-topic-classification-title-abstract`

**Aşama B — tam model (atıf + dergi eklenir):**
- mBERT'in **son hidden state'i** (512×768) alınır, `GlobalAveragePooling1D`
  ile 768'e indirilir (CLS değil, ortalama pooling). LM **donuk** (trainable=False).
- `citation_0` (16 uzunluk): yayının **doğrudan referansları** arasından
  "gold citation" olanların id'leri.
- `citation_1` (128 uzunluk): referansların referansları (2. seviye), level_0
  ile birleştirilmiş.
- "Gold citation" tanımı: bir kümedeki yayınlar arasında en çok atıf alan
  yayınlar; `within_clust_per = num_citations/total_citations > 0.05` filtresi
  ve küme başına boyuta bağlı bir kota.
- Her iki atıf girdisi ortak bir `Embedding(dim=256, mask_zero=True)`
  tablosundan geçip ayrı ayrı ortalama-pooling'leniyor.
- `journal_emb` (384): dergi adının `all-MiniLM-L6-v2` gömülmesi.
- Concat (768+256+256+384=1664) → Dense2048+Dropout .20+LayerNorm
  → Dense1024+… → Dense512+… → **Dense(4521, sigmoid)**.
- Kayıp: `CategoricalFocalCrossentropy`. Optimizer: AdamW. Batch **2048**.
  Son katman prior-bias init (`-log((1-p)/p)`, p=1/4521).
- **Ölçülen doğruluk:** kullanılan checkpoint `08-0.909-0.5003.keras`
  → epoch 8, val_loss 0.909, **val_categorical_accuracy ≈ 0.50**.
  → *Atıf + dergi eklemek top-1'i ~%48'den ~%50'ye taşımış.*

### 2.2 Üretimdeki çıkarım (predictor.py)

- Model top-3 döndürüyor (`tf.math.top_k(k=3)`).
- Sonra **elle yazılmış kural yığını** (`get_final_ids_and_scores_bad`):
  belirli kötü kümeler (13241, 12705, 13003, 12718, 14377, 13686, 13723,
  13064, 13537, 11893, 13459) için özel eşikler — 0.04 genel eşik,
  bazıları için 0.80/0.95, "Frontmatter" başlığı atılıyor vb.
- `last_pred_check`: skor > 0.9 varsa sadece onlar; 2 tahmin varsa ikincisi
  birincinin yarısından küçükse atılıyor; 3+ için kümülatif ortalamanın
  0.85'inin altına düşünce kesiliyor. **Sonuç: işe göre 1–3 konu.**
- **Latin-dışı alfabe filtresi:** HIRAGANA/CJK/KATAKANA/ARABIC/HANGUL/THAI/
  DEVANAGARI/BENGALI/THAANA/GUJARATI/CYRILLIC baskınsa (ve 20'den az latin
  karakter varsa) iş **hiç sınıflandırılmıyor**. Türkçe latin olduğu için
  bu filtreden etkilenmez.
- **Dikkat / muhtemel bug:** `get_journal_emb()` üretimde pratikte **her
  zaman `np.zeros(384)` dönüyor** (tüm dallar sıfır vektör üretiyor,
  non-latin dalı hariç). Yani deploy edilen modelde dergi sinyali fiilen ölü.
- OpenAlex kendi dokümanında: işlerin **~%12'si hiç konu almıyor**
  (yetersiz metadata).

## 3. Keywords sistemi (ayrı repo, `ourresearch/openalex-keywords`)

- **v1:** KeyBERT + `all-MiniLM-L6-v2`, sadece **başlık** (test etmişler,
  başlık+abstract'tan **başlık tek başına daha iyi** çıkmış), ≤4 kelime,
  skor eşiği. Konudan bağımsız, serbest anahtar kelime çıkarımı.
- **v2 (güncel):** Önce konular atanıyor (≤3), o konuların keyword havuzu
  alınıyor (≤30), **BGE-M3** gömlemesiyle başlık/abstract'a benzerlik
  hesaplanıp eşik üstü ilk 5 keyword seçiliyor. 26000+ keyword.
- Kendi itirafları: konu başına sadece 10 keyword olması ciddi bir kısıt.

**Bu bizim için ilginç olan kısım:** v2, "adayları hiyerarşiden daralt,
sonra gömlem benzerliğiyle sırala" desenini kullanıyor — sınıflandırıcı
eğitmeden çalışan tek parça bu.

## 4. Elimizdeki veriyle ilgili somut bulgular

- `data/raw/openalex_topics.json` = 4516 topic; alanlar: `id`, `display_name`,
  `description`, `keywords` (10 adet), `ids.wikipedia`, `subfield`, `field`,
  `domain`, `siblings`. `openalex_topics.csv` aynı içerik, düz.
- Resmî Google Sheet katalogu da çekilebiliyor (gviz CSV export) ve
  aynı 4516 satır; kolonlar: topic_id, topic_name, subfield_id/name,
  field_id/name, domain_id/name, keywords, summary, wikipedia_url.
- **Eşleme problemi:** HF'deki hazır modelin etiketleri CWTS **mikro-küme
  id'leri** (1..4521) ve CWTS'in ürettiği *long_label*'lar. OpenAlex
  kataloğundaki `display_name`'lerle **birebir eşleşmiyor**: 4516'ya karşı
  4521 etiketten yalnızca **50 tanesi** metin olarak aynı.
  → Hazır HF modeli kullanılacaksa `cluster_id → OpenAlex T-id` çapraz
  tablosu gerekiyor; bu tablo ne repoda ne resmî sheet'te yayınlanmış.
  Muhtemel yollar: Zenodo 10560276 (CWTS etiket+keyword dosyası) üzerinden
  keyword/summary eşleştirmesi, ya da Zenodo 10568402'deki
  `gold_to_id_mapping_dict.pkl` / `target_vocab.pkl` artefaktları.
- `data/raw/ukod_nodes.json` = **3109 düğüm** (23 L1 / 230 L2 / 2856 L3).
- **`data/eval/gold_dergipark_545.jsonl` DOSYASI YOK.** STATUS.md var diyor
  ama `data/eval/` boş (sadece `.DS_Store`). Değerlendirme verisi elde yok.

## 5. Kaynak listesi ve ne işe yaradığı

| Bağlantı | İçerik |
|---|---|
| ourresearch/openalex-topic-classification | Model kodu, notebook'lar, deploy (predictor.py) — **ağırlıklar repoda yok** |
| ourresearch/openalex-keywords | KeyBERT (v1) ve BGE-M3 benzerlik (v2) keyword sistemi |
| help.openalex.org/data/topics | 4/26/252/4516 hiyerarşisi, iş başına ≤3 konu, ~%12 konusuz |
| help.openalex.org/data/keywords | Keyword sisteminin kullanıcı dokümanı |
| Google Groups duyurusu | Sadece duyuru; metrik/kısıt yok |
| CWTSLeiden/CWTS-OpenAlex-databases | OpenAlex → MS SQL ETL; sınıflandırma DB'si BigQuery'de de var |
| ourresearch/openalex-docs | Genel API dokümanı |
| open.leidenranking.com/information/fields | 4521 / 284 / 5 seviyeli Leiden şeması, kesirli atama |
| (ek) Zenodo 10560276 | CWTS etiketli veri, 1.04 GB |
| (ek) Zenodo 10568402 | Eğitim verisi (3.07 GB) + model artefaktları (741 MB) |
| (ek) HuggingFace OpenAlex/bert-...-title-abstract | Başlık+abstract-only model, 4521 sınıf, top-1 ≈ %48 |
