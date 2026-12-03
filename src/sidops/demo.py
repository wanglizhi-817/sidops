from __future__ import annotations

import math
import random
from pathlib import Path

from .io import write_csv


def generate_catalog_snapshots(out_dir: str | Path, seed: int = 2026) -> tuple[Path, Path]:
    """Generate two catalog snapshots with drift, removals and zero-behavior launches."""
    rng = random.Random(seed)
    root = Path(out_dir)
    categories = ("beauty", "electronics", "home", "sports", "fashion", "food")
    dimension = 8
    centers = {
        category: [math.sin((index + 1) * (offset + 1)) * 1.7 for offset in range(dimension)]
        for index, category in enumerate(categories)
    }

    def make(item_id: str, category: str, is_new: bool, drift: float) -> dict[str, object]:
        center = centers[category]
        popularity = max(0.0, rng.lognormvariate(-0.4, 1.0) * (0.18 if is_new else 1.0))
        vector = [center[offset] + drift * (offset % 3 - 1) + rng.gauss(0, 0.48) for offset in range(dimension)]
        row: dict[str, object] = {
            "item_id": item_id, "category": category, "popularity": round(popularity, 7), "is_new": int(is_new),
        }
        row.update({f"emb_{offset}": round(value, 7) for offset, value in enumerate(vector)})
        return row

    first = []
    for index in range(480):
        category = categories[index % len(categories)]
        first.append(make(f"item-{index:05d}", category, False, 0.0))
    second = []
    removed = {index for index in range(480) if index % 11 == 0}
    for index in range(480):
        if index in removed:
            continue
        category = categories[index % len(categories)]
        second.append(make(f"item-{index:05d}", category, False, 0.12))
    for index in range(480, 640):
        category = categories[(index * 5 + 2) % len(categories)]
        second.append(make(f"item-{index:05d}", category, True, 0.18))
    columns = ["item_id", "category", "popularity", "is_new"] + [f"emb_{offset}" for offset in range(dimension)]
    return write_csv(root / "catalog_v1.csv", first, columns), write_csv(root / "catalog_v2.csv", second, columns)
