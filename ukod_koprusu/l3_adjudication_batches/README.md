# UKOD L3 anlaşmazlık çözüm partileri

Kaynak: `../l3_adjudication_input.json`. Her kayıt ilk ve kör ikinci
incelemenin farklı L3 kararını içerir. İnceleyen, topic bağlamını ve kendi
L2'sinin tam aday havuzunu yeniden okur; ardından ilk karar, ikinci karar,
başka bir spesifik L3 veya `(Diğer)` arasında bağımsız nihai seçim yapar.

Çıktı JSON dizisi:

```json
[
  {
    "topic_id": "T12345",
    "selected_l3_id": 123,
    "confidence": "high",
    "embedding_rank": 1,
    "reviewer": "agent-or-human-name",
    "reason": "İki karar arasındaki ayrımı açıklayan kısa gerekçe"
  }
]
```

- Seçim `source.adaylar` içinden veya `source.other.l3_id` olmalı.
- `(Diğer)` için `embedding_rank: null`.
- İlk ya da ikinci seçim otomatik üstün değildir; konu bağlamı belirleyicidir.
- `confidence`: `high`, `medium`, `low`.
