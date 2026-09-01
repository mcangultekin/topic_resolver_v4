# UKOD L3 ikinci inceleme partileri

Kaynak: `../l3_second_review_input.json`. Bu dosya ilk tur kararını
**bilinçli olarak içermez**. İnceleyen; topic, açıklama, anahtar kelimeler ve
kendi L2'sinin tam L3 aday listesi üzerinden bağımsız karar verir.

Her çıktı, kaynak sırayı koruyan bir JSON dizisi olmalıdır:

```json
[
  {
    "topic_id": "T12345",
    "selected_l3_id": 123,
    "confidence": "high",
    "embedding_rank": 1,
    "reviewer": "agent-or-human-name",
    "reason": "Kısa, konuya özgü gerekçe"
  }
]
```

- Seçim, `source.adaylar` içindeki bir L3 veya `source.other.l3_id` olmalı.
- `(Diğer)` için `embedding_rank` değeri `null` olmalı.
- `confidence`: `high`, `medium`, `low`.
- İlk turu görmek, tahmin etmek veya onunla uzlaşmaya çalışmak yoktur; gerçek
  semantik karar verilir. Karşılaştırma daha sonra merkezî olarak yapılır.
