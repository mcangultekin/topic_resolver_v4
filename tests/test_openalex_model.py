"""Model etiketlerinin katalog id'lerine doğru taşındığını doğrular."""

import pytest

from topic_resolver.catalog.openalex import load_catalog
from topic_resolver.topics import openalex_model as om


def test_cluster_label_maps_to_topic_id():
    assert om.label_to_topic_id("3938: History of International Humanitarianism") == "T13938"
    assert om.label_to_topic_id("1: Something") == "T10001"


def test_suppressed_topics_are_absent_from_the_catalog():
    """Bastırılan 5 sınıf, katalogda karşılığı olmayanların tam kümesi olmalı."""
    catalog = load_catalog()
    assert all(topic_id not in catalog for topic_id in om.SUPPRESSED_TOPIC_IDS)


@pytest.mark.slow
def test_model_predicts_a_plausible_topic():
    resolver = om.OpenAlexModelResolver()
    predictions = resolver.resolve(
        "From Louvain to Leiden: guaranteeing well-connected communities",
        "Community detection is often used to understand the structure of large and complex "
        "networks. We introduce the Leiden algorithm, which yields communities that are "
        "guaranteed to be connected.",
        top_k=3,
    )
    assert predictions
    assert predictions[0].topic_id == "T10064"
    assert predictions[0].score > 0.5
    assert list(predictions) == sorted(predictions, key=lambda p: -p.score)


@pytest.mark.slow
def test_unusable_input_returns_nothing():
    assert om.OpenAlexModelResolver().resolve(None, None) == ()
