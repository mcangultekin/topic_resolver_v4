"""Tamamlanmış L3 inceleme partilerinden çalışan UKOD köprüsünü üretir.

Eksik, yinelenmiş veya kendi L2 aday havuzunun dışına çıkan tek bir kayıt
varsa çıktı yazılmaz. Böylece kısmi inceleme yanlışlıkla canlı sisteme
bağlanamaz.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = ROOT / "ukod_koprusu" / "l3_adaylari_gomlem.json"
BATCH_DIR = ROOT / "ukod_koprusu" / "l3_review_batches"
OUT_PATH = ROOT / "data" / "processed" / "ukod_bridge_level3_reviewed.json"
VALID_CONFIDENCE = {"high", "medium", "low"}


def main() -> None:
    source = json.loads(CANDIDATES.read_text(encoding="utf-8"))["records"]
    source_by_topic = {record["topic_id"]: record for record in source}

    reviews: dict[str, dict] = {}
    review_paths = sorted(BATCH_DIR.glob("review_*.json"))
    for path in review_paths:
        for review in json.loads(path.read_text(encoding="utf-8")):
            topic_id = review.get("topic_id")
            if topic_id not in source_by_topic:
                raise SystemExit(f"{path.name}: bilinmeyen topic: {topic_id!r}")
            if topic_id in reviews:
                raise SystemExit(f"{path.name}: yinelenen topic: {topic_id}")
            reviews[topic_id] = review

    missing = [record["topic_id"] for record in source if record["topic_id"] not in reviews]
    if missing:
        raise SystemExit(f"L3 köprüsü yazılmadı; {len(missing)} inceleme eksik. İlk kayıtlar: {missing[:10]}")

    mappings = []
    for record in source:
        review = reviews[record["topic_id"]]
        candidates = {candidate["l3_id"]: candidate for candidate in record["adaylar"]}
        other = record["other"]
        selected_id = review.get("selected_l3_id")
        if selected_id == other["l3_id"]:
            selected = other
            expected_rank = None
            embedding_score = None
            is_other = True
        elif selected_id in candidates:
            selected = candidates[selected_id]
            expected_rank = selected["sira"]
            embedding_score = selected["skor"]
            is_other = False
        else:
            raise SystemExit(f"{record['topic_id']}: seçilen L3 kendi L2 aday havuzunda değil")

        if review.get("embedding_rank") != expected_rank:
            raise SystemExit(f"{record['topic_id']}: embedding_rank kaynakla uyuşmuyor")
        if review.get("confidence") not in VALID_CONFIDENCE:
            raise SystemExit(f"{record['topic_id']}: confidence geçersiz")
        if not str(review.get("reason", "")).strip():
            raise SystemExit(f"{record['topic_id']}: gerekçe boş")

        mappings.append(
            {
                "topic_id": record["topic_id"],
                "topic_name": record["topic"],
                "l2_id": record["l2_id"],
                "l2_tr": record["l2_tr"],
                "l3_id": selected_id,
                "l3_tr": selected["l3_tr"],
                "l3_en": selected["l3_en"],
                "is_other": is_other,
                "confidence": review["confidence"],
                "embedding_rank": expected_rank,
                "embedding_score": embedding_score,
                "top_score": record["top_score"],
                "margin": record["margin"],
                "reviewer": review["reviewer"],
                "reason": review["reason"],
            }
        )

    confidence = Counter(mapping["confidence"] for mapping in mappings)
    payload = {
        "_meta": {
            "description": "4516 OpenAlex topic'in tam L2 aday listesi görülerek elle/ajanla doğrulanmış UKOD L3 köprüsü.",
            "topic_count": len(mappings),
            "review_batch_count": len(review_paths),
            "confidence_counts": dict(confidence),
            "other_count": sum(mapping["is_other"] for mapping in mappings),
            "off_embedding_top1_count": sum(
                mapping["embedding_rank"] not in (None, 1) for mapping in mappings
            ),
        },
        "mappings": mappings,
    }
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"yazıldı: {OUT_PATH} ({len(mappings)} topic)")


if __name__ == "__main__":
    main()
