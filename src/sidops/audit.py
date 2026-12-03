from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Mapping, Sequence

from .catalog import CatalogItem
from .migration import SID, prefix_churn


def _entropy(counts: Sequence[int]) -> float:
    total = sum(counts)
    if total <= 1 or len(counts) <= 1:
        return 0.0
    value = -sum((count / total) * math.log(count / total) for count in counts if count)
    return value / math.log(len(counts))


def audit_mapping(
    items: Sequence[CatalogItem], mapping: Mapping[str, SID], previous: Mapping[str, SID] | None = None
) -> dict[str, object]:
    if not items:
        raise ValueError("catalog cannot be empty")
    by_id = {item.item_id: item for item in items}
    missing = sorted(set(by_id) - set(mapping))
    unknown = sorted(set(mapping) - set(by_id))
    if missing or unknown:
        raise ValueError(f"mapping/catalog mismatch missing={len(missing)} unknown={len(unknown)}")
    depths_present = {len(sid) for sid in mapping.values()}
    if depths_present == {0} or len(depths_present) != 1 or any(not token.strip() for sid in mapping.values() for token in sid):
        raise ValueError("every Semantic ID must have one common positive depth and non-empty tokens")
    groups: dict[SID, list[CatalogItem]] = defaultdict(list)
    for item_id, sid in mapping.items():
        groups[sid].append(by_id[item_id])
    depths = max((len(sid) for sid in mapping.values()), default=0)
    levels = []
    for depth in range(1, depths + 1):
        counts = Counter(sid[:depth] for sid in mapping.values())
        levels.append({
            "depth": depth,
            "active_prefixes": len(counts),
            "normalized_entropy": _entropy(list(counts.values())),
            "max_bucket": max(counts.values(), default=0),
            "p95_bucket": sorted(counts.values())[max(0, math.ceil(0.95 * len(counts)) - 1)] if counts else 0,
        })
    shared_items = sum(len(group) for group in groups.values() if len(group) > 1)
    correct_category = sum(max(Counter(item.category for item in group).values()) for group in groups.values())
    popularity_values = sorted(item.popularity for item in items)
    tail_threshold = popularity_values[max(0, int(0.5 * len(popularity_values)) - 1)]
    tail = [item for item in items if item.popularity <= tail_threshold]
    head = [item for item in items if item.popularity > tail_threshold]

    def collision_rate(cohort: Sequence[CatalogItem]) -> float:
        return sum(len(groups[mapping[item.item_id]]) > 1 for item in cohort) / max(1, len(cohort))

    report = {
        "schema_version": "1.0",
        "items": len(items),
        "new_items": sum(item.is_new for item in items),
        "sid_depth": depths,
        "unique_full_sids": len(groups),
        "full_collision_rate": shared_items / max(1, len(items)),
        "max_full_collision": max((len(group) for group in groups.values()), default=0),
        "category_purity": correct_category / max(1, len(items)),
        "tail_collision_rate": collision_rate(tail),
        "head_collision_rate": collision_rate(head),
        "new_item_coverage": sum(item.item_id in mapping for item in items if item.is_new) / max(1, sum(item.is_new for item in items)),
        "levels": levels,
    }
    if previous is not None:
        common = set(previous) & set(mapping)
        report["item_churn"] = sum(previous[item_id] != mapping[item_id] for item_id in common) / max(1, len(common))
        report["prefix_churn"] = prefix_churn(previous, mapping)
    return report


def compare_migrations(naive: Mapping[str, object], aligned: Mapping[str, object]) -> dict[str, object]:
    return {
        "schema_version": "1.0",
        "invariant_semantic_partition": abs(float(naive["category_purity"]) - float(aligned["category_purity"])) < 1e-12,
        "naive_item_churn": naive.get("item_churn", 0.0),
        "aligned_item_churn": aligned.get("item_churn", 0.0),
        "absolute_churn_reduction": float(naive.get("item_churn", 0.0)) - float(aligned.get("item_churn", 0.0)),
        "naive_category_purity": naive["category_purity"],
        "aligned_category_purity": aligned["category_purity"],
        "cold_item_coverage": aligned["new_item_coverage"],
    }
