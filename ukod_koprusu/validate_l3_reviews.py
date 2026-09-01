"""UKOD L3 elle inceleme partilerini kaynak aday dosyasına karşı doğrular.

Tamamlanan partiler tek tek denetlenebilir. ``--require-complete`` verildiğinde
4516 topic'in tamamının tam bir kez incelenmiş olması da zorunlu tutulur.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = ROOT / "ukod_koprusu" / "l3_adaylari_gomlem.json"
BATCH_DIR = ROOT / "ukod_koprusu" / "l3_review_batches"
VALID_CONFIDENCE = {"high", "medium", "low"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--require-complete", action="store_true")
    args = parser.parse_args()

    source = json.loads(CANDIDATES.read_text(encoding="utf-8"))["records"]
    by_topic = {record["topic_id"]: record for record in source}
    seen: list[str] = []

    paths = sorted(BATCH_DIR.glob("review_*.json"))
    if not paths:
        raise SystemExit("doğrulanacak review_*.json partisi yok")

    confidence = Counter()
    other_count = 0
    off_top1 = 0
    for path in paths:
        reviews = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(reviews, list) or not reviews:
            raise SystemExit(f"{path.name}: boş veya dizi değil")
        for review in reviews:
            topic_id = review.get("topic_id")
            if topic_id not in by_topic:
                raise SystemExit(f"{path.name}: bilinmeyen topic_id {topic_id!r}")
            if topic_id in seen:
                raise SystemExit(f"{path.name}: topic ikinci kez incelenmiş: {topic_id}")
            seen.append(topic_id)

            source_record = by_topic[topic_id]
            candidate_ranks = {item["l3_id"]: item["sira"] for item in source_record["adaylar"]}
            other_id = source_record["other"]["l3_id"]
            selected = review.get("selected_l3_id")
            if selected == other_id:
                expected_rank = None
                other_count += 1
            elif selected in candidate_ranks:
                expected_rank = candidate_ranks[selected]
                off_top1 += expected_rank != 1
            else:
                raise SystemExit(
                    f"{path.name}: {topic_id} seçimi kendi L2 aday havuzunda değil: {selected}"
                )
            if review.get("embedding_rank") != expected_rank:
                raise SystemExit(
                    f"{path.name}: {topic_id} embedding_rank yanlış; "
                    f"{expected_rank!r} bekleniyordu, {review.get('embedding_rank')!r} bulundu"
                )
            if review.get("confidence") not in VALID_CONFIDENCE:
                raise SystemExit(f"{path.name}: {topic_id} confidence geçersiz")
            if not str(review.get("reviewer", "")).strip():
                raise SystemExit(f"{path.name}: {topic_id} reviewer boş")
            if not str(review.get("reason", "")).strip():
                raise SystemExit(f"{path.name}: {topic_id} reason boş")
            confidence[review["confidence"]] += 1

    if args.require_complete and len(seen) != len(source):
        missing = [record["topic_id"] for record in source if record["topic_id"] not in set(seen)]
        raise SystemExit(f"inceleme eksik: {len(seen)}/{len(source)}; ilk eksikler: {missing[:10]}")

    print(f"geçerli: {len(seen)}/{len(source)} kayıt, {len(paths)} parti")
    print(f"confidence={dict(confidence)}, other={other_count}, top1_dışı={off_top1}")


if __name__ == "__main__":
    main()
