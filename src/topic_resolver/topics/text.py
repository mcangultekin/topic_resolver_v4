"""OpenAlex modelinin beklediği girdi metnini üreten hazırlık adımları.

Model `bert-base-multilingual-cased` üzerinde şu şablonla eğitildi:

    "<TITLE> {başlık}\\n<ABSTRACT> {özet}"

Şablon ve eşikler (özet için 30 karakter alt sınırı, 2500 karakter üst sınırı)
OpenAlex'in üretim kodundan (`predictor.py`) birebir alındı; değiştirilirse
model eğitim dağılımının dışına çıkar.

HTML/MathML temizliği OpenAlex'te ~60 zincirlenmiş `str.replace` çağrısıyla
yapılıyor. Burada aynı işi genel bir etiket temizliğiyle yapıyoruz: aynı
girdilerde aynı sonucu verir, ayrıca listede olmayan etiketleri de temizler.
"""

from __future__ import annotations

import re
import unicodedata

#: Gömlem sözlüğünün iyi kapsamadığı, OpenAlex'in eledigi yazı sistemleri.
NON_LATIN_SCRIPTS = frozenset(
    {
        "HIRAGANA", "CJK", "KATAKANA", "ARABIC", "HANGUL", "THAI",
        "DEVANAGARI", "BENGALI", "THAANA", "GUJARATI", "CYRILLIC",
    }
)

#: Bir metnin latin dışı sayılmaması için gereken en az latin karakter sayısı.
MIN_LATIN_CHARACTERS = 20

#: Özetin kullanılabilmesi için gereken en az karakter sayısı.
MIN_ABSTRACT_LENGTH = 30

#: Modele verilen özetin üst sınırı.
MAX_ABSTRACT_LENGTH = 2500

_TAG = re.compile(r"<[^>]{0,200}>")
_MALFORMED = re.compile(r">/?[ib]<")
_WHITESPACE = re.compile(r"\s+")


def _scripts(text: str) -> tuple[set[str], int]:
    """Metindeki latin dışı yazı sistemlerini ve latin karakter sayısını verir."""
    scripts: set[str] = set()
    latin = 0
    for char in text.replace(".", "").replace(" ", ""):
        try:
            script = unicodedata.name(char).split(" ", 1)[0]
        except ValueError:
            scripts.add("UNK")
            continue
        if script == "LATIN":
            latin += 1
        else:
            scripts.add(script)
    return scripts, latin


def is_usable_script(text: str) -> bool:
    """Metin modelin başa çıkabildiği bir yazı sisteminde mi?

    Türkçe latin alfabesi kullandığı için bu kontrolden her zaman geçer.
    """
    scripts, latin = _scripts(str(text))
    if not scripts & NON_LATIN_SCRIPTS:
        return True
    return latin > MIN_LATIN_CHARACTERS


def strip_non_latin(text: str) -> str:
    """Latin dışı yazı sistemlerine ait karakterleri atar."""
    kept = []
    for char in text:
        try:
            script = unicodedata.name(char).split(" ", 1)[0]
        except ValueError:
            continue
        if script not in NON_LATIN_SCRIPTS:
            kept.append(char)
    return "".join(kept)


def strip_markup(text: str) -> str:
    """HTML/MathML etiketlerini ve bozuk etiket artıklarını temizler."""
    if "<" not in text and ">" not in text:
        return text
    text = _TAG.sub(" ", text)
    text = _MALFORMED.sub(" ", text)
    return _WHITESPACE.sub(" ", text).strip()


def clean_title(title: str | None) -> str:
    """Başlığı modele hazır hale getirir; kullanılamazsa boş dize döner."""
    if not isinstance(title, str) or not title.strip():
        return ""
    if not is_usable_script(title):
        return ""
    return strip_markup(strip_non_latin(title)).strip()


def clean_abstract(abstract: str | None) -> str | None:
    """Özeti modele hazır hale getirir; kullanılamazsa None döner.

    30 karakterden kısa özetler OpenAlex'te olduğu gibi yok sayılır — bu
    uzunlukta bir metin konu sinyali taşımaktan çok gürültü ekliyor.
    """
    if not isinstance(abstract, str):
        return None
    text = strip_markup(abstract).strip()
    if len(text) <= MIN_ABSTRACT_LENGTH:
        return None
    text = text[:MAX_ABSTRACT_LENGTH]
    if not is_usable_script(text):
        return None
    return strip_non_latin(text).strip()


def build_model_input(title: str | None, abstract: str | None) -> str:
    """Başlık ve özeti modelin eğitildiği şablona yerleştirir.

    Başlık yoksa ama özet varsa OpenAlex'in kullandığı `<TITLE> NONE` biçimi
    korunur — model bu durumu eğitim sırasında gördü. İkisi de yoksa boş dize
    döner ve çağıran taraf tahmin üretmez.
    """
    clean_t = clean_title(title)
    clean_a = clean_abstract(abstract)

    if clean_t and clean_a:
        return f"<TITLE> {clean_t}\n<ABSTRACT> {clean_a}"
    if clean_t:
        return f"<TITLE> {clean_t}"
    if clean_a:
        return f"<TITLE> NONE\n<ABSTRACT> {clean_a}"
    return ""
