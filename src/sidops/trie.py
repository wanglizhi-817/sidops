from __future__ import annotations

from collections import defaultdict
from typing import Mapping, Sequence

from .migration import SID


class SemanticTrie:
    def __init__(self, mapping: Mapping[str, SID]):
        self.mapping = dict(mapping)
        self.children: dict[tuple[str, ...], set[str]] = defaultdict(set)
        self.items: dict[SID, list[str]] = defaultdict(list)
        for item_id, sid in mapping.items():
            for depth, token in enumerate(sid):
                self.children[sid[:depth]].add(token)
            self.items[sid].append(item_id)

    def valid_next(self, prefix: Sequence[str]) -> tuple[str, ...]:
        return tuple(sorted(self.children.get(tuple(prefix), set())))

    def is_valid(self, sid: Sequence[str]) -> bool:
        return tuple(sid) in self.items

    def resolve(self, sid: Sequence[str]) -> tuple[str, ...]:
        return tuple(sorted(self.items.get(tuple(sid), [])))

    def resolve_ranked(
        self, sid: Sequence[str], item_scores: Mapping[str, float], limit: int | None = None
    ) -> tuple[str, ...]:
        """Resolve a colliding path with an explicit item-level scorer."""
        candidates = sorted(
            self.items.get(tuple(sid), []), key=lambda item_id: (-float(item_scores.get(item_id, float("-inf"))), item_id)
        )
        return tuple(candidates if limit is None else candidates[:limit])

    def validate_traces(self, traces: Sequence[Sequence[str]]) -> dict[str, object]:
        valid = sum(self.is_valid(trace) for trace in traces)
        ambiguous = sum(len(self.resolve(trace)) > 1 for trace in traces)
        return {
            "traces": len(traces),
            "valid_path_rate": valid / max(1, len(traces)),
            "ambiguous_path_rate": ambiguous / max(1, len(traces)),
            "invalid_examples": [list(trace) for trace in traces if not self.is_valid(trace)][:20],
        }
