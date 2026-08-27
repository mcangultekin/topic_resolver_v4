"""Köprünün kapsamını ve devraldığı sınırlamaları kayıt altına alır."""

from topic_resolver.bridge.lookup import load_bridge
from topic_resolver.catalog.openalex import load_catalog


def test_every_topic_reaches_a_ukod_leaf():
    bridge, catalog = load_bridge(), load_catalog()
    assert len(bridge) == len(catalog)
    assert all(bridge.leaf_for(topic.topic_id) is not None for topic in catalog)


def test_bridge_only_ever_produces_a_subset_of_leaves():
    """Yaprakların çoğu bu köprüyle hâlâ üretilemez.

    Sabit bir sayı iddia edilmiyor — elle denetim ilerledikçe artıyor. İddia
    yapısal: kapsama hâlâ eksik ve elle düzeltmeler onu tek yönde büyütüyor.
    """
    from topic_resolver.catalog.ukod import load_taxonomy

    erisilebilir = load_bridge().reachable_leaf_ids()
    toplam = len(load_taxonomy().leaves())
    assert 900 <= len(erisilebilir) < toplam


def test_bridge_targets_are_leaves():
    bridge = load_bridge()
    assert all(bridge.taxonomy.require(entry.leaf_id).is_leaf for entry in bridge.entries.values())


def test_corrected_table_is_the_default():
    """Denetim bittiğine göre çalışan sistem düzeltilmiş köprüyü kullanmalı."""
    bridge = load_bridge()
    assert sum(entry.duzeltildi for entry in bridge.entries.values()) == 3560


def test_raw_table_is_still_reachable():
    """Karşılaştırma için devralınan ham tablo yüklenebilir olmalı."""
    bridge = load_bridge(duzeltmeleri_uygula=False)
    assert not any(entry.duzeltildi for entry in bridge.entries.values())
    assert len(bridge.reachable_leaf_ids()) == 905


def test_corrections_are_applied_when_requested():
    """Ham tablo değişmeden düzeltmelerin bindirildiğini doğrular."""
    import json

    from topic_resolver.paths import UKOD_BRIDGE_DUZELTMELERI, UKOD_BRIDGE_LEVEL3

    ham = {
        m["topic_id"].rsplit("/", 1)[-1]: m["ukod_leaf_id"]
        for m in json.loads(UKOD_BRIDGE_LEVEL3.read_text("utf-8"))["mappings"]
    }
    duzeltmeler = json.loads(UKOD_BRIDGE_DUZELTMELERI.read_text("utf-8"))["duzeltmeler"]
    bridge = load_bridge()

    for kayit in duzeltmeler:
        topic_id = kayit["topic_id"]
        entry = bridge.entry_for(topic_id)
        assert entry is not None and entry.duzeltildi
        assert entry.leaf_id == kayit["yeni_leaf_id"]
        # Ham dosya hâlâ eski değeri taşıyor olmalı.
        assert ham[topic_id] == kayit["eski_leaf_id"]


def test_corrections_do_not_change_coverage():
    """Düzeltmeler eşleşme sayısını değiştirmemeli, sadece hedefini."""
    assert len(load_bridge()) == 4516


def test_corrected_entries_have_no_meaningful_similarity():
    """Elle seçilen kayıtlarda gömlem benzerliği anlamsızdır."""
    import math

    bridge = load_bridge()
    assert all(
        math.isnan(entry.similarity)
        for entry in bridge.entries.values()
        if entry.duzeltildi
    )


def test_corrections_actually_change_something():
    """Bir düzeltme kaydı hedefi gerçekten değiştirmeli.

    Elle denetim sırasında mevcut eşleşmenin zaten doğru olduğu ortaya çıkarsa
    kayıt `onaylananlar` listesine gider; `duzeltmeler` içinde kalan bir
    no-op, karar sayısını yanıltıcı biçimde şişirir.
    """
    import json

    from topic_resolver.paths import UKOD_BRIDGE_DUZELTMELERI, UKOD_BRIDGE_LEVEL3

    ham = {
        m["topic_id"].rsplit("/", 1)[-1]: m["ukod_leaf_id"]
        for m in json.loads(UKOD_BRIDGE_LEVEL3.read_text("utf-8"))["mappings"]
    }
    payload = json.loads(UKOD_BRIDGE_DUZELTMELERI.read_text("utf-8"))
    for kayit in payload["duzeltmeler"]:
        assert kayit["yeni_leaf_id"] != ham[kayit["topic_id"]], kayit["topic_id"]


def test_corrections_never_target_catch_all_leaves():
    """Elle seçimde "(Diğer)" torba yapraklarına düşülmemeli."""
    import json

    from topic_resolver.paths import UKOD_BRIDGE_DUZELTMELERI

    payload = json.loads(UKOD_BRIDGE_DUZELTMELERI.read_text("utf-8"))
    for kayit in payload["duzeltmeler"]:
        assert not kayit["yeni_leaf_tr"].rstrip().endswith("(Diğer)"), kayit["topic_id"]
