from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

from .io import parse_vector


@dataclass(frozen=True)
class CatalogItem:
    item_id: str
    category: str
    popularity: float
    is_new: bool
    vector: tuple[float, ...]


def load_items(rows: Sequence[Mapping[str, object]]) -> list[CatalogItem]:
    items = []
    seen = set()
    dimension = None
    for row in rows:
        item_id = str(row.get("item_id", "")).strip()
        if not item_id or item_id in seen:
            raise ValueError(f"empty or duplicate item_id: {item_id!r}")
        seen.add(item_id)
        vector = parse_vector(row)
        if dimension is None:
            dimension = len(vector)
        if len(vector) != dimension:
            raise ValueError("embedding dimension must be constant")
        items.append(CatalogItem(
            item_id=item_id,
            category=str(row.get("category", "unknown")),
            popularity=float(row.get("popularity", 0.0)),
            is_new=str(row.get("is_new", "0")).lower() in {"1", "true", "yes"},
            vector=vector,
        ))
    if not items:
        raise ValueError("catalog cannot be empty")
    return items
