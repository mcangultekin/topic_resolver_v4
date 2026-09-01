"""İlk ve kör ikinci L3 incelemelerini karşılaştırır.

Uyuşmayan kayıtlar otomatik çözülmez. Bu script onları, iki kararın da
gerekçesi ve güveni korunarak üçüncü/adjudication turuna çıkarır.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUEUE_PATH = ROOT / "ukod_koprusu" / "l3_second_review_queue.json"
BATCH_DIR = ROOT / "ukod_koprusu" / "l3_second_review_batches"
OUT_PATH = ROOT / "ukod_koprusu" / "l3_second_review_disagreements.json"


def main() -> None:
    queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))["records"]
    queue_by_topic = {record["source"]["topic_id"]: record for record in queue}
    second: dict[str, dict] = {}
    for path in sorted(BATCH_DIR.glob("review_*.json")):
        for review in json.loads(path.read_text(encoding="utf-8")):
            if review["topic_id"] in second:
                raise SystemExit(f"yinelenen ikinci tur topic: {review['topic_id']}")
            second[review["topic_id"]] = review

    agreements = 0
    disagreements = []
    for topic_id, second_review in second.items():
        record = queue_by_topic[topic_id]
        first_review = record["first_review"]
        if first_review["selected_l3_id"] == second_review["selected_l3_id"]:
            agreements += 1
            continue
        disagreements.append(
            {
                "topic_id": topic_id,
                "selection_reasons": record["selection_reasons"],
                "source": record["source"],
                "first_review": first_review,
                "second_review": second_review,
            }
        )

    payload = {
        "_meta": {
            "second_reviewed_count": len(second),
            "agreement_count": agreements,
            "disagreement_count": len(disagreements),
            "agreement_rate": round(agreements / len(second), 6) if second else None,
        },
        "disagreements": disagreements,
    }
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"ikinci tur: {len(second)}; uyum: {agreements}; anlaşmazlık: {len(disagreements)}")
    print(f"yazıldı: {OUT_PATH}")


if __name__ == "__main__":
    main()
