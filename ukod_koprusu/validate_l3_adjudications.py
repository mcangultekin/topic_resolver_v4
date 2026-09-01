"""UKOD L3 üçüncü-tur anlaşmazlık kararlarını doğrular."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = ROOT / "ukod_koprusu" / "l3_adjudication_input.json"
BATCH_DIR = ROOT / "ukod_koprusu" / "l3_adjudication_batches"
VALID_CONFIDENCE = {"high", "medium", "low"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--require-complete", action="store_true")
    args = parser.parse_args()
    source = json.loads(INPUT_PATH.read_text(encoding="utf-8"))["records"]
    by_topic = {record["topic_id"]: record["source"] for record in source}
    seen: set[str] = set()
    confidence: Counter[str] = Counter()

    for path in sorted(BATCH_DIR.glob("review_*.json")):
        reviews = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(reviews, list) or not reviews:
            raise SystemExit(f"{path.name}: boş veya dizi değil")
        for review in reviews:
            topic_id = review.get("topic_id")
            if topic_id not in by_topic:
                raise SystemExit(f"{path.name}: anlaşmazlık kuyruğunda olmayan topic: {topic_id!r}")
            if topic_id in seen:
                raise SystemExit(f"{path.name}: yinelenen topic: {topic_id}")
            seen.add(topic_id)
            record = by_topic[topic_id]
            ranks = {candidate["l3_id"]: candidate["sira"] for candidate in record["adaylar"]}
            selected = review.get("selected_l3_id")
            if selected == record["other"]["l3_id"]:
                rank = None
            elif selected in ranks:
                rank = ranks[selected]
            else:
                raise SystemExit(f"{path.name}: {topic_id} L2 aday havuzu dışındaki L3'ü seçiyor")
            if review.get("embedding_rank") != rank:
                raise SystemExit(f"{path.name}: {topic_id} embedding_rank uyuşmuyor")
            if review.get("confidence") not in VALID_CONFIDENCE:
                raise SystemExit(f"{path.name}: {topic_id} confidence geçersiz")
            if not str(review.get("reviewer", "")).strip() or not str(review.get("reason", "")).strip():
                raise SystemExit(f"{path.name}: {topic_id} reviewer veya reason boş")
            confidence[review["confidence"]] += 1

    if args.require_complete and len(seen) != len(source):
        raise SystemExit(f"adjudication eksik: {len(seen)}/{len(source)}")
    print(f"geçerli: {len(seen)}/{len(source)} kayıt, confidence={dict(confidence)}")


if __name__ == "__main__":
    main()
