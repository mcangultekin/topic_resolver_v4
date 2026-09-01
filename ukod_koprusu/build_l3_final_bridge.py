"""Üç inceleme katmanını nihai, 4516/4516 UKOD L3 köprüsünde birleştirir."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = ROOT / "ukod_koprusu" / "l3_adaylari_gomlem.json"
FIRST_DIR = ROOT / "ukod_koprusu" / "l3_review_batches"
SECOND_QUEUE = ROOT / "ukod_koprusu" / "l3_second_review_queue.json"
SECOND_DIR = ROOT / "ukod_koprusu" / "l3_second_review_batches"
ADJUDICATION_DIR = ROOT / "ukod_koprusu" / "l3_adjudication_batches"
OUT_PATH = ROOT / "data" / "processed" / "ukod_bridge_level3_reviewed.json"


def _load_reviews(directory: Path) -> dict[str, dict]:
    result: dict[str, dict] = {}
    for path in sorted(directory.glob("review_*.json")):
        for review in json.loads(path.read_text(encoding="utf-8")):
            topic_id = review["topic_id"]
            if topic_id in result:
                raise SystemExit(f"yinelenen inceleme: {topic_id} ({path.name})")
            result[topic_id] = review
    return result


def main() -> None:
    candidates = json.loads(CANDIDATES.read_text(encoding="utf-8"))["records"]
    first = _load_reviews(FIRST_DIR)
    if set(first) != {record["topic_id"] for record in candidates}:
        raise SystemExit("ilk tur 4516/4516 tamamlanmamış")

    second_queue = json.loads(SECOND_QUEUE.read_text(encoding="utf-8"))["records"]
    second_topics = {record["source"]["topic_id"] for record in second_queue}
    second = _load_reviews(SECOND_DIR)
    if set(second) != second_topics:
        raise SystemExit("ikinci tur 3095/3095 tamamlanmamış")
    adjudications = _load_reviews(ADJUDICATION_DIR)

    disagreements = {
        topic_id
        for topic_id in second_topics
        if first[topic_id]["selected_l3_id"] != second[topic_id]["selected_l3_id"]
    }
    if set(adjudications) != disagreements:
        raise SystemExit("adjudication kuyruğu anlaşmazlıklarla tam eşleşmiyor")

    mappings = []
    for record in candidates:
        topic_id = record["topic_id"]
        if topic_id in adjudications:
            decision, decision_stage = adjudications[topic_id], "adjudication"
        elif topic_id in second:
            decision, decision_stage = first[topic_id], "first_second_agreement"
        else:
            decision, decision_stage = first[topic_id], "first_only"

        selected = decision["selected_l3_id"]
        candidate_by_id = {candidate["l3_id"]: candidate for candidate in record["adaylar"]}
        if selected == record["other"]["l3_id"]:
            leaf = record["other"]
            is_other = True
        elif selected in candidate_by_id:
            leaf = candidate_by_id[selected]
            is_other = False
        else:
            raise SystemExit(f"{topic_id}: nihai seçim kendi L2 havuzunda değil")

        mappings.append(
            {
                "topic_id": topic_id,
                "topic_name": record["topic"],
                "l2_id": record["l2_id"],
                "l2_tr": record["l2_tr"],
                "l3_id": selected,
                "l3_tr": leaf["l3_tr"],
                "l3_en": leaf["l3_en"],
                "is_other": is_other,
                "confidence": decision["confidence"],
                "embedding_rank": decision["embedding_rank"],
                "reviewer": decision["reviewer"],
                "reason": decision["reason"],
                "decision_stage": decision_stage,
            }
        )

    payload = {
        "_meta": {
            "description": "OpenAlex 4516 topic -> UKOD L3 nihai köprüsü; ilk tur, kör ikinci tur ve anlaşmazlık adjudication'ı ile doğrulandı.",
            "topic_count": len(mappings),
            "first_only_count": sum(m["decision_stage"] == "first_only" for m in mappings),
            "first_second_agreement_count": sum(m["decision_stage"] == "first_second_agreement" for m in mappings),
            "adjudication_count": sum(m["decision_stage"] == "adjudication" for m in mappings),
            "other_count": sum(m["is_other"] for m in mappings),
        },
        "mappings": mappings,
    }
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"yazıldı: {OUT_PATH} ({len(mappings)} topic)")


if __name__ == "__main__":
    main()
