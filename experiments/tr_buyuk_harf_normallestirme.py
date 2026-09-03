"""BÜYÜK HARFLİ Türkçe başlıkların model tahminini bozması — gözlem + aday çözüm.

**Bu, kullanıcı tarafından istenmeden yapılmış bir deneydi; üretim koduna
(`src/topic_resolver/topics/text.py`) hiç girmemeli, buradan import
edilmemeli.** Karar verilmeden önce elde durup bulguyu kaybetmemek için
buraya kondu.

## Gözlem

`bert-base-multilingual-cased` büyük/küçük harf ayırt ediyor; eğitim verisi
(makale başlıkları) neredeyse hiç TAMAMEN BÜYÜK HARF değil. Böyle bir girdi
verildiğinde tokenizasyon eğitim dağılımının dışına çıkıyor. Ölçüldü:

    "Türkiye'de fizyoterapi ve rehabilitasyon ..."   -> top1 0.210 (T14106)
    "TÜRKİYE'DE FİZYOTERAPİ VE REHABİLİTASYON ..."   -> top1 0.036 (T11759, farklı konu)

## Aday çözüm ve neden basit `.lower()` yetmiyor

Python'un `str.lower()`'ı Türkçe nokta kuralını bilmiyor: `'İ'.lower()` ->
`'i̇'` (bileşik noktalı, yanlış), `'I'.lower()` -> `'i'` (olması gereken
`'ı'`). Bu bozulma da aynı derecede zarar veriyor — ölçüldü, aşağıda.
Bu yüzden çevirmeden önce bu iki harf Türkçe kuralına göre elle eşleniyor.

    naif .lower()   -> top1 0.187, "Linguistics and Cultural Studies" (alakasız)
    tr-aware lower  -> top1 0.226 (T14106, normal yazımla aynı konu)

## Açık kalan sorular (karar verilmeden entegre edilmemeli)

- Eşik (%90) ve minimum harf sayısı (10) keyfi seçildi, ölçüm setiyle
  kalibre edilmedi.
- Yalnızca bu tek örnekle doğrulandı — genel bir istatistik yok.
- Başlık tamamen büyük harfliyken küçük harfe çevirmek bilgi kaybettiriyor
  olabilir (özel isimlerin büyük harfle başladığı bilgisi gidiyor);
  alternatif olarak gerçek "title case" (ilk harf büyük, gerisi küçük)
  denenmedi.
"""

from __future__ import annotations

_TR_UPPER_TO_LOWER = str.maketrans({"İ": "i", "I": "ı"})
_SHOUTING_THRESHOLD = 0.9
_MIN_LETTERS_FOR_SHOUTING_CHECK = 10


def is_shouting(text: str) -> bool:
    """Metnin harflerinin ezici çoğunluğu büyük mü?"""
    letters = [char for char in text if char.isalpha()]
    if len(letters) < _MIN_LETTERS_FOR_SHOUTING_CHECK:
        return False
    upper = sum(1 for char in letters if char.isupper())
    return upper / len(letters) >= _SHOUTING_THRESHOLD


def normalize_shouting(text: str) -> str:
    """Tamamen büyük harfli metni Türkçe kurallarına göre küçük harfe çevirir."""
    if not is_shouting(text):
        return text
    return text.translate(_TR_UPPER_TO_LOWER).lower()


if __name__ == "__main__":
    import os
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

    from topic_resolver.topics.openalex_model import OpenAlexModelResolver

    resolver = OpenAlexModelResolver()
    baslik = (
        "TÜRKİYE'DE FİZYOTERAPİ VE REHABİLİTASYON ALANINDA, ÖĞRENCİ, AKADEMİSYEN VE "
        "KLİNİSYEN BAKIŞ AÇISIYLA KANITA DAYALI UYGULAMANIN YERİ: PİLOT ÇALIŞMA"
    )
    for etiket, metin in [("ham (BÜYÜK)", baslik), ("normalleştirilmiş", normalize_shouting(baslik))]:
        print(f"--- {etiket} ---")
        for p in resolver.resolve(metin, None, top_k=5):
            topic = resolver._catalog.require(p.topic_id)
            print(f"  {p.score:.3f}  {p.topic_id}  {topic.display_name}")
