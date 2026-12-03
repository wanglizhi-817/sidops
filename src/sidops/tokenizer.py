from __future__ import annotations

import math
import random
from collections import defaultdict
from typing import Sequence

from .catalog import CatalogItem


def _distance(left: Sequence[float], right: Sequence[float]) -> float:
    return sum((a - b) ** 2 for a, b in zip(left, right))


def _mean(vectors: Sequence[Sequence[float]]) -> tuple[float, ...]:
    return tuple(sum(vector[index] for vector in vectors) / len(vectors) for index in range(len(vectors[0])))


def _kmeans(items: Sequence[CatalogItem], k: int, iterations: int, seed: int) -> list[list[CatalogItem]]:
    if len(items) <= k:
        return [[item] for item in sorted(items, key=lambda item: item.item_id)]
    ordered = sorted(items, key=lambda item: item.item_id)
    rng = random.Random(seed)
    first = ordered[rng.randrange(len(ordered))]
    centroids = [first.vector]
    while len(centroids) < k:
        candidate = max(ordered, key=lambda item: min(_distance(item.vector, center) for center in centroids))
        centroids.append(candidate.vector)
    assignments = [0] * len(ordered)
    for _ in range(iterations):
        buckets: list[list[CatalogItem]] = [[] for _ in centroids]
        for index, item in enumerate(ordered):
            cluster = min(range(len(centroids)), key=lambda offset: (_distance(item.vector, centroids[offset]), offset))
            assignments[index] = cluster
            buckets[cluster].append(item)
        for offset, bucket in enumerate(buckets):
            if bucket:
                centroids[offset] = _mean([item.vector for item in bucket])
        if all(buckets):
            continue
        largest = max(range(len(buckets)), key=lambda offset: len(buckets[offset]))
        for empty in [offset for offset, bucket in enumerate(buckets) if not bucket]:
            moved = max(buckets[largest], key=lambda item: _distance(item.vector, centroids[largest]))
            buckets[largest].remove(moved)
            buckets[empty].append(moved)
            centroids[empty] = moved.vector
    result: dict[int, list[CatalogItem]] = defaultdict(list)
    for item in ordered:
        cluster = min(range(len(centroids)), key=lambda offset: (_distance(item.vector, centroids[offset]), offset))
        result[cluster].append(item)
    return [result[index] for index in sorted(result)]


def fit_semantic_ids(
    items: Sequence[CatalogItem], widths: Sequence[int] = (8, 8, 8), iterations: int = 8, seed: int = 17
) -> dict[str, tuple[str, ...]]:
    """Fit deterministic hierarchical IDs from arbitrary multimodal embeddings."""
    mapping: dict[str, tuple[str, ...]] = {}

    def split(group: Sequence[CatalogItem], depth: int, prefix: tuple[str, ...], local_seed: int) -> None:
        if depth == len(widths):
            for item in group:
                mapping[item.item_id] = prefix
            return
        buckets = _kmeans(group, min(widths[depth], len(group)), iterations, local_seed)
        # Canonicalize labels by centroid so reruns do not inherit k-means label permutation.
        buckets.sort(key=lambda bucket: tuple(round(value, 10) for value in _mean([item.vector for item in bucket])))
        for index, bucket in enumerate(buckets):
            split(bucket, depth + 1, prefix + (f"d{depth}:{index}",), local_seed * 131 + index + 1)

    split(list(items), 0, (), seed)
    return mapping
