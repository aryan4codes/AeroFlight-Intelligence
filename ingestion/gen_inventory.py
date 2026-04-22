#!/usr/bin/env python3
"""Generate messy product descriptions as NDJSON for COPY INTO Snowflake."""

from __future__ import annotations

import argparse
import json
import os
import random
import uuid
from datetime import datetime, timezone

from faker import Faker

try:
    from ingestion.mvp_config import INVENTORY_ROWS, OUTPUT_DIR
except ImportError:
    from mvp_config import INVENTORY_ROWS, OUTPUT_DIR

fake = Faker()
Faker.seed(42)
random.seed(42)

MESSY_PREFIXES = [
    "Vibrant",
    "Premium",
    "Eco",
    "Industrial",
    "Vintage-style",
    "Lite",
]
MATERIALS = [
    "silk-feel polyester",
    "organic cotton blend",
    "recycled nylon",
    "merino wool mix",
    "vegan leather",
    " brushed aluminum finish",
]
SIZES = ["XS", "S", "M", "L", "XL", "XXL", "one-size"]
COLORS = ["crimson", "navy", "slate", "olive", "charcoal", "ivory", "teal"]
CATEGORIES = ["Apparel", "Electronics", "Home", "Outdoor", "Uncategorized"]


def messy_description() -> str:
    parts = [
        random.choice(MESSY_PREFIXES).lower() if random.random() < 0.3 else random.choice(MESSY_PREFIXES),
        random.choice(COLORS),
        random.choice(MATERIALS),
        f"size {random.choice(SIZES)}",
    ]
    if random.random() < 0.25:
        parts.append(fake.word() + "-ish trim")
    if random.random() < 0.15:
        parts.append("SKU-" + fake.bothify(text="??-###").upper())
    if random.random() < 0.2:
        parts.append("water-resistant")
    random.shuffle(parts)
    return ", ".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=INVENTORY_ROWS)
    parser.add_argument("--out", default=os.path.join(OUTPUT_DIR, "inventory.ndjson"))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(args.out, "w", encoding="utf-8") as f:
        for _ in range(args.rows):
            row = {
                "raw_id": str(uuid.uuid4()),
                "raw_text": messy_description(),
                "ingested_at": now,
            }
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Wrote {args.rows} lines to {args.out}")


if __name__ == "__main__":
    main()
