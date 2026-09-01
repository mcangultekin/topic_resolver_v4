"""Nihai, incelemeyle doğrulanmış UKOD L3 köprüsü sözleşmesi."""

from topic_resolver.bridge.ukod_lookup import load_ukod_bridge
from topic_resolver.catalog.openalex import load_catalog


def test_default_ukod_bridge_reaches_a_leaf_for_every_topic():
    bridge = load_ukod_bridge()
    catalog = load_catalog()
    assert len(bridge) == len(catalog) == 4516
    assert all((node := bridge.node_for(topic.topic_id)) is not None and node.is_leaf for topic in catalog)


def test_default_ukod_bridge_leaf_belongs_to_recorded_l2():
    bridge = load_ukod_bridge()
    for entry in bridge.entries.values():
        leaf = bridge.node_for(entry.topic_id)
        assert leaf is not None
        assert leaf.parent_id == entry.l2_id
