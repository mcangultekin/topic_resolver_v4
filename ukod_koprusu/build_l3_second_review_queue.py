"""İlk tur L3 kararlarından bağımsız ikinci inceleme kuyruğu üretir.

Riskli kayıtların tamamı seçilir: ``(Diğer)``, medium/low güven ve gömlem
top-1 dışındaki kararlar. Bunlara ek olarak, yüksek güvenli top-1 spesifik
kararlardan her L2'yi kapsayan deterministik yaklaşık %10 denetim örneği
eklenir. İlk turun seçimi kuyruğa konur fakat ikinci inceleyenin tam kaynak
kaydı ve aday listesini yeniden değerlendirmesi beklenir.
"""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = ROOT / "ukod_koprusu" / "l3_adaylari_gomlem.json"
FIRST_BATCH_DIR = ROOT / "ukod_koprusu" / "l3_review_batches"
OUT_PATH = ROOT / "ukod_koprusu" / "l3_second_review_queue.json"
REVIEW_INPUT_PATH = ROOT / "ukod_koprusu" / "l3_second_review_input.json"


def _audit_number(topic_id: str) -> int:
    return int(hashlib.sha256(topic_id.encode("ascii")).hexdigest()[:8], 16)


def main() -> None:
    source = json.loads(CANDIDATES.read_text(encoding="utf-8"))["records"]
    source_by_topic = {record["topic_id"]: record for record in source}
    first: dict[str, dict] = {}
    for path in sorted(FIRST_BATCH_DIR.glob("review_*.json")):
        for review in json.loads(path.read_text(encoding="utf-8")):
            topic_id = review["topic_id"]
            if topic_id in first:
                raise SystemExit(f"yinelenen ilk tur kaydı: {topic_id}")
            first[topic_id] = review
    if len(first) != len(source):
        raise SystemExit(f"ikinci tur kuyruğu yazılmadı: ilk tur {len(first)}/{len(source)}")

    selected: dict[str, set[str]] = defaultdict(set)
    safe_by_l2: dict[int, list[str]] = defaultdict(list)
    for topic_id, review in first.items():
        record = source_by_topic[topic_id]
        if review["selected_l3_id"] == record["other"]["l3_id"]:
            selected[topic_id].add("other")
        if review["confidence"] != "high":
            selected[topic_id].add(f"confidence_{review['confidence']}")
        if review["embedding_rank"] not in (None, 1):
            selected[topic_id].add("off_embedding_top1")
        if not selected[topic_id]:
            safe_by_l2[record["l2_id"]].append(topic_id)

    # Her kullanılan L2'den en az bir; daha büyük havuzlardan yaklaşık %10.
    for topic_ids in safe_by_l2.values():
        ordered = sorted(topic_ids, key=_audit_number)
        count = max(1, round(len(ordered) * 0.10))
        for topic_id in ordered[:count]:
            selected[topic_id].add("stratified_high_confidence_audit")

    queue = [
        {
            "selection_reasons": sorted(selected[record["topic_id"]]),
            "first_review": first[record["topic_id"]],
            "source": record,
        }
        for record in source
        if selected[record["topic_id"]]
    ]
    OUT_PATH.write_text(
        json.dumps(
            {
                "_meta": {
                    "record_count": len(queue),
                    "policy": "Tüm riskliler + L2 katmanlı deterministik yaklaşık %10 yüksek-güven denetimi",
                },
                "records": queue,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    # İkinci inceleyenin ilk karara ankrajlanmaması için ayrı, kör giriş.
    # İlk karar yalnızca anlaşmazlık analizinde iç kuyruk dosyasından okunur.
    blind_records = [
        {"selection_reasons": record["selection_reasons"], "source": record["source"]}
        for record in queue
    ]
    REVIEW_INPUT_PATH.write_text(
        json.dumps(
            {
                "_meta": {
                    "record_count": len(blind_records),
                    "policy": "İlk tur kararı gizlenmiş bağımsız ikinci inceleme girişi",
                },
                "records": blind_records,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"yazıldı: {OUT_PATH} ve {REVIEW_INPUT_PATH} ({len(queue)} kayıt)")


if __name__ == "__main__":
    main()
