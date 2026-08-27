"""Ham veri dosyalarının beklenen sözleşmeyi taşıdığını doğrular."""

from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.catalog.ukod import load_taxonomy


def test_openalex_catalog_has_every_topic():
    catalog = load_catalog()
    assert len(catalog) == 4516
    assert catalog.require("T10001").subfield.display_name == "Geophysics"


def test_topic_ids_are_short_form():
    """Köprü ve model etiketleri kısa biçimle karşılaştırılıyor."""
    catalog = load_catalog()
    assert all(topic.topic_id.startswith("T") and "/" not in topic.topic_id for topic in catalog)


def test_ukod_levels_match_the_published_taxonomy():
    taxonomy = load_taxonomy()
    assert len(taxonomy) == 3109
    assert len(taxonomy.leaves()) == 2856


def test_ukod_paths_reach_the_root():
    taxonomy = load_taxonomy()
    leaf = taxonomy.require(2055)
    assert len(leaf.path_tr) == 3
    assert leaf.path_tr[0] == "Mühendislik"
