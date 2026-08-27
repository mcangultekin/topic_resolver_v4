"""Modele giden metnin OpenAlex'in eğitim şablonuna uyduğunu doğrular."""

from topic_resolver.topics import text


def test_titles_and_abstracts_use_the_training_template():
    assert text.build_model_input("Başlık", "A" * 40) == f"<TITLE> Başlık\n<ABSTRACT> {'A' * 40}"


def test_missing_title_keeps_the_none_placeholder():
    """Model bu biçimi eğitim sırasında gördü; boş bırakmak dağılım dışına çıkar."""
    assert text.build_model_input(None, "A" * 40).startswith("<TITLE> NONE\n<ABSTRACT> ")


def test_short_abstracts_are_dropped():
    assert text.build_model_input("Başlık", "çok kısa") == "<TITLE> Başlık"


def test_abstract_is_truncated_to_the_training_limit():
    rendered = text.build_model_input(None, "A" * 5000)
    assert len(rendered.split("<ABSTRACT> ", 1)[1]) == text.MAX_ABSTRACT_LENGTH


def test_empty_input_yields_empty_string():
    assert text.build_model_input(None, None) == ""
    assert text.build_model_input("", "") == ""


def test_markup_is_stripped():
    assert text.clean_title("Tip 2 <i>diyabet</i> çalışması") == "Tip 2 diyabet çalışması"


def test_turkish_survives_the_script_filter():
    """Türkçe latin alfabesi kullanır; latin dışı filtresine takılmamalı."""
    title = "Çığır açan öğrenme şüphesiz İzmir'de gözlendi"
    assert text.clean_title(title) == title


def test_dominant_non_latin_script_is_rejected():
    assert text.clean_title("日本語のタイトルです") == ""
