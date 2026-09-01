"""UKOD L3 incelemesi için her topic'in kendi L2 aday havuzunu üretir.

Bu dosya nihai karar vermez. ``intfloat/multilingual-e5-base`` yalnızca
adayları sıralar; her kaydın altında, bağlı olduğu L2'nin ``(Diğer)`` hariç
tüm L3 çocukları eksiksiz tutulur. ``(Diğer)`` yaprağı semantik yarışmaya
katılmaz ve inceleme sırasında bilinçli bir geri dönüş seçeneği olarak
ayrıca kaydedilir.

Çıktı: ``ukod_koprusu/l3_adaylari_gomlem.json``
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from topic_resolver.bridge.ukod_lookup import load_ukod_bridge  # noqa: E402
from topic_resolver.catalog.openalex import Topic, load_catalog  # noqa: E402
from topic_resolver.catalog.ukod import UkodNode, load_taxonomy  # noqa: E402
from topic_resolver.embed.e5 import DEFAULT_MODEL, embed_texts  # noqa: E402

OUT_PATH = ROOT / "ukod_koprusu" / "l3_adaylari_gomlem.json"


def _is_other(node: UkodNode) -> bool:
    return node.tr.rstrip().endswith("(Diğer)")


def _topic_text(topic: Topic) -> str:
    """OpenAlex topic'inin mevcut bütün anlamsal ipuçlarını kullanır."""
    parts = [
        topic.display_name,
        topic.description,
        f"Keywords: {', '.join(topic.keywords)}" if topic.keywords else "",
        f"Subfield: {topic.subfield.display_name}",
        f"Field: {topic.field.display_name}",
    ]
    return ". ".join(part.strip(" .") for part in parts if part).strip()


def _leaf_text(leaf: UkodNode, by_id: dict[int, UkodNode]) -> str:
    l2 = by_id[leaf.parent_id]  # type: ignore[index]
    l1 = by_id[l2.parent_id]  # type: ignore[index]
    en_path = " > ".join(part for part in (l1.en, l2.en, leaf.en) if part)
    tr_path = " > ".join((l1.tr, l2.tr, leaf.tr))
    return f"{en_path}. Turkish classification: {tr_path}"


def main() -> None:
    catalog = load_catalog()
    taxonomy = load_taxonomy()
    bridge = load_ukod_bridge()
    by_id = {node.node_id: node for node in taxonomy}

    children: dict[int, list[UkodNode]] = defaultdict(list)
    for node in taxonomy:
        if node.level == 3:
            assert node.parent_id is not None
            children[node.parent_id].append(node)

    other_by_l2: dict[int, UkodNode] = {}
    specific_leaves: list[UkodNode] = []
    for l2 in (node for node in taxonomy if node.level == 2):
        pool = children[l2.node_id]
        others = [node for node in pool if _is_other(node)]
        if len(others) != 1:
            raise SystemExit(f"L2 {l2.node_id} için tam bir (Diğer) yaprağı bekleniyordu: {len(others)}")
        other_by_l2[l2.node_id] = others[0]
        specific_leaves.extend(node for node in pool if not _is_other(node))

    topic_texts = [_topic_text(topic) for topic in catalog]
    leaf_texts = [_leaf_text(leaf, by_id) for leaf in specific_leaves]
    print(f"{len(topic_texts)} topic ve {len(leaf_texts)} spesifik L3 gömülüyor...")
    topic_vecs = embed_texts(topic_texts, prefix="query: ", max_length=256)
    leaf_vecs = embed_texts(leaf_texts, prefix="passage: ", max_length=256)
    leaf_index = {leaf.node_id: i for i, leaf in enumerate(specific_leaves)}

    records = []
    for topic_index, topic in enumerate(catalog):
        l2 = bridge.node_for(topic.topic_id)
        if l2 is None or l2.level != 2:
            raise SystemExit(f"{topic.topic_id} için geçerli L2 yok: {l2}")

        pool = [node for node in children[l2.node_id] if not _is_other(node)]
        scored = sorted(
            (
                (float(topic_vecs[topic_index] @ leaf_vecs[leaf_index[leaf.node_id]]), leaf)
                for leaf in pool
            ),
            reverse=True,
            key=lambda item: item[0],
        )
        candidates = [
            {
                "l3_id": leaf.node_id,
                "l3_tr": leaf.tr,
                "l3_en": leaf.en,
                "skor": round(score, 6),
                "sira": rank,
            }
            for rank, (score, leaf) in enumerate(scored, start=1)
        ]
        top_score = scored[0][0]
        second_score = scored[1][0] if len(scored) > 1 else None
        other = other_by_l2[l2.node_id]
        records.append(
            {
                "topic_id": topic.topic_id,
                "topic": topic.display_name,
                "description": topic.description,
                "keywords": list(topic.keywords),
                "field": topic.field.display_name,
                "subfield": topic.subfield.display_name,
                "works_count": topic.works_count,
                "l2_id": l2.node_id,
                "l2_tr": l2.tr,
                "l2_en": l2.en,
                "other": {"l3_id": other.node_id, "l3_tr": other.tr, "l3_en": other.en},
                "top_score": round(top_score, 6),
                "margin": round(top_score - second_score, 6) if second_score is not None else None,
                "adaylar": candidates,
            }
        )

    payload = {
        "_meta": {
            "model": DEFAULT_MODEL,
            "topic_count": len(records),
            "specific_l3_count": len(specific_leaves),
            "candidate_policy": "Kendi L2'sindeki (Diğer) hariç tüm L3 çocukları; tam liste.",
            "decision_policy": "Gömlem yalnızca sıralama sinyalidir; nihai karar değildir.",
        },
        "records": records,
    }
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"yazıldı: {OUT_PATH} ({len(records)} topic)")


if __name__ == "__main__":
    main()
