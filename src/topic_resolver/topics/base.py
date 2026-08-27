"""Topic bulma aşamasının ortak sözleşmesi.

Farklı yöntemler (eğitilmiş sınıflandırıcı, gömlem tabanlı arama, karışım)
aynı arayüzü uygular ki aynı ölçüme sokulabilsinler. Skorların anlamı
yönteme göre değişir — softmax olasılığı ile cosine benzerliği aynı şey
değildir — bu yüzden skorlar yöntemler arasında doğrudan karşılaştırılmaz,
yalnızca kendi içinde sıralama için kullanılır.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class TopicPrediction:
    """Tek bir topic tahmini.

    `topic_id` her zaman kısa biçimdir ("T10001") ve OpenAlex kataloğunda
    bulunması garanti edilir.
    """

    topic_id: str
    score: float


@runtime_checkable
class TopicResolver(Protocol):
    """Başlık ve özetten OpenAlex topic'i öneren her yöntemin arayüzü."""

    name: str

    def resolve(self, title: str | None, abstract: str | None, top_k: int = 5) -> tuple[TopicPrediction, ...]:
        """Skoruna göre azalan sırada en fazla `top_k` tahmin döndürür.

        Girdi anlamlı bir metin taşımıyorsa boş demet döner — hata yükseltmez.
        """
        ...
