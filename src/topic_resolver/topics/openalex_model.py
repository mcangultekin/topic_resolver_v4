"""OpenAlex'in eğitilmiş sınıflandırıcısıyla topic bulma.

Model: `OpenAlex/bert-base-multilingual-cased-finetuned-openalex-topic-classification-title-abstract`
Başlık ve özetten 4521 sınıf üzerinde softmax üretir. OpenAlex'in üretimdeki
tam modeli buna atıf ve dergi girdilerini de ekler; onun ağırlıkları
yayınlanmadı ve atıf girdisi elimizde olmayan referans listesi gerektirir.

**Etiket -> topic id.** Model etiketleri `"3938: History of ..."` biçiminde;
baştaki sayı CWTS mikro-küme numarasıdır, OpenAlex topic id'si değil. İkisi
arasındaki bağ `T{küme + 10000}`. Bu, katalogla karşılaştırılarak doğrulandı:
model etiketlerinden 53'ü katalogda birebir geçiyor ve bunların 47'si tam bu
konuma düşüyor; komşu kaymalarda (+9999, +10001) tutan sayısı sıfır.

**Bastırılan sınıflar.** 4521 sınıfın 5'inin katalogda karşılığı yok. Bunlar
OpenAlex'in kendi üretim kodunda da özel olarak elenen/çok yüksek eşiğe
bağlanan kümeler — yayınlanan katalogdan çıkarılmışlar ama ağırlıklardan
çıkarılamamışlar.

**Eşik uygulanmaz.** OpenAlex üretimde küme başına elle ayarlanmış eşikler
(0.04 / 0.80 / 0.95) ve kümülatif kesme kuralları kullanıyor. Bunlar ağırlıklı
olarak İngilizce veriye göre kalibre edildi; Türkçe girdide skorlar belirgin
biçimde daha düşük çıktığı için buraya taşınmadı. Ham skorlar döndürülür,
eleme çağıran tarafın işidir.
"""

from __future__ import annotations

import functools
from dataclasses import dataclass

from ..catalog.openalex import OpenAlexCatalog, load_catalog
from .base import TopicPrediction
from .text import build_model_input

MODEL_NAME = (
    "OpenAlex/bert-base-multilingual-cased-finetuned-openalex-topic-classification-title-abstract"
)

#: Model etiketindeki CWTS küme numarasını OpenAlex topic id'sine taşıyan sabit.
CLUSTER_ID_OFFSET = 10_000

#: Modelin ürettiği ama katalogda karşılığı olmayan kümeler.
SUPPRESSED_TOPIC_IDS = frozenset({"T13241", "T12718", "T13686", "T13723", "T14377"})

#: Modelin eğitildiği token penceresi.
MAX_TOKENS = 512


def label_to_topic_id(label: str) -> str:
    """'3938: History of ...' -> 'T13938'."""
    cluster_id, _, _ = label.partition(":")
    return f"T{int(cluster_id.strip()) + CLUSTER_ID_OFFSET}"


@dataclass
class OpenAlexModelResolver:
    """İndirili OpenAlex sınıflandırıcısını `TopicResolver` arayüzüne bağlar.

    Model ve tokenizer ilk kullanımda yüklenir; örnek tekrar tekrar
    kullanılmak üzere tasarlandı (yükleme birkaç saniye sürüyor).
    """

    name: str = "openalex-model"
    catalog: OpenAlexCatalog | None = None

    def __post_init__(self) -> None:
        self._catalog = self.catalog or load_catalog()

    @functools.cached_property
    def _loaded(self):
        # Ağır bağımlılıklar yalnızca gerçekten model çalıştırılınca yüklensin.
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
        model.eval()

        # Etiket -> topic id eşlemesi sınıf indeksi sırasına göre bir kez kurulur.
        id2label = model.config.id2label
        topic_ids = [label_to_topic_id(id2label[i]) for i in range(len(id2label))]
        return torch, tokenizer, model, topic_ids

    def resolve(
        self, title: str | None, abstract: str | None, top_k: int = 5
    ) -> tuple[TopicPrediction, ...]:
        if top_k < 1:
            raise ValueError("top_k pozitif olmalı")

        text = build_model_input(title, abstract)
        if not text:
            return ()

        torch, tokenizer, model, topic_ids = self._loaded
        encoded = tokenizer(
            text, max_length=MAX_TOKENS, truncation=True, return_tensors="pt"
        )
        with torch.no_grad():
            scores = torch.softmax(model(**encoded).logits[0], dim=-1)

        # Bastırılan sınıflar ve katalogda bulunmayanlar elendiği için
        # istenen sayıda tahmin kalsın diye biraz fazlasını alıyoruz.
        take = min(top_k + len(SUPPRESSED_TOPIC_IDS), scores.shape[0])
        top_scores, top_indices = scores.topk(take)

        predictions = []
        for score, index in zip(top_scores.tolist(), top_indices.tolist()):
            topic_id = topic_ids[index]
            if topic_id in SUPPRESSED_TOPIC_IDS or topic_id not in self._catalog:
                continue
            predictions.append(TopicPrediction(topic_id=topic_id, score=score))
            if len(predictions) == top_k:
                break
        return tuple(predictions)
