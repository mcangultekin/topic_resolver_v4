# UKOD L3 inceleme partileri

Kaynak dosya: `../l3_adaylari_gomlem.json`.

Her topic için yalnızca kendi kesinleşmiş L2 düğümünün altındaki tam L3
listesi değerlendirilir. Gömlem sırası yardımcı sinyaldir; karar değildir.
İnceleyen kişi/ajan topic adı, açıklaması, anahtar kelimeleri ve adayların
tamamını okuyarak seçim yapar. Hiçbir spesifik yaprak konuyu yeterince iyi
karşılamıyorsa kaydın `other.l3_id` değeri seçilir.

Her parti bir JSON dizisidir ve kaynak dosyadaki sırayı korur:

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

Kurallar:

- `confidence`: `high`, `medium` veya `low`.
- `(Diğer)` seçildiyse `embedding_rank` değeri `null` olur.
- Seçim, kaydın `adaylar` listesindeki bir L3 veya o kaydın `other` yaprağı
  olmak zorundadır.
- `medium` ve `low` kayıtlar ikinci incelemeye girer.
- Gömlemde ilk sırada olmayan seçimler de ikinci incelemeye girer.
- Gerekçe kısa ama semantik ayrımı denetlenebilir kılacak kadar somut olur.
