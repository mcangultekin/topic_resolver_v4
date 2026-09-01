"""İlk ve ikinci tur ayrışmalarından üçüncü-tur adjudication girişi üretir."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DISAGREEMENTS = ROOT / "ukod_koprusu" / "l3_second_review_disagreements.json"
OUT_PATH = ROOT / "ukod_koprusu" / "l3_adjudication_input.json"


def main() -> None:
    payload = json.loads(DISAGREEMENTS.read_text(encoding="utf-8"))
    records = payload["disagreements"]
    OUT_PATH.write_text(
        json.dumps(
            {
                "_meta": {
                    "record_count": len(records),
                    "policy": "İlk ve kör ikinci inceleme ayrışmalarının insan/ajan adjudication turu",
                },
                "records": records,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"yazıldı: {OUT_PATH} ({len(records)} kayıt)")


if __name__ == "__main__":
    main()
