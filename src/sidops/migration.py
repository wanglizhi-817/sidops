from __future__ import annotations

from collections import Counter, defaultdict
from typing import Mapping, Sequence


SID = tuple[str, ...]


def align_by_anchor_overlap(old: Mapping[str, SID], fresh: Mapping[str, SID]) -> tuple[dict[str, SID], dict[str, object]]:
    """Relabel fresh clusters to maximize stable item identity across snapshots.

    Relabeling does not change cluster membership or semantic quality. It only
    solves the production identity problem introduced by arbitrary code labels.
    """
    overlaps: Counter[tuple[SID, SID]] = Counter()
    for item_id in set(old) & set(fresh):
        overlaps[(fresh[item_id], old[item_id])] += 1
    matched_new: set[SID] = set()
    matched_old: set[SID] = set()
    relabel: dict[SID, SID] = {}
    for (new_sid, old_sid), count in sorted(overlaps.items(), key=lambda pair: (-pair[1], pair[0])):
        if count and new_sid not in matched_new and old_sid not in matched_old:
            relabel[new_sid] = old_sid
            matched_new.add(new_sid)
            matched_old.add(old_sid)
    # Reuse retired/unmatched old paths before expanding the serving vocabulary.
    # This preserves decoder shape when the new cluster count fits old capacity.
    available_old = iter(sorted(set(old.values()) - matched_old))
    used = set(relabel.values())
    next_id = 0
    for new_sid in sorted(set(fresh.values())):
        if new_sid in relabel:
            continue
        try:
            replacement = next(available_old)
        except StopIteration:
            replacement = (f"vnext:{next_id}",) + new_sid[1:]
            while replacement in used:
                next_id += 1
                replacement = (f"vnext:{next_id}",) + new_sid[1:]
            next_id += 1
        relabel[new_sid] = replacement
        used.add(replacement)
    aligned = {item_id: relabel[sid] for item_id, sid in fresh.items()}
    common = set(old) & set(fresh)
    naive_churn = sum(old[item_id] != fresh[item_id] for item_id in common)
    aligned_churn = sum(old[item_id] != aligned[item_id] for item_id in common)
    plan = {
        "alignment_scope": "terminal-id relabeling; prefix semantics require generator replay qualification",
        "cutover_qualified": False,
        "blocking_gates": [
            "hierarchical-prefix-preservation",
            "frozen-generator-replay",
            "online-catalog-parity",
            "rollback-rehearsal",
        ],
        "common_items": len(common),
        "new_items": len(set(fresh) - set(old)),
        "removed_items": len(set(old) - set(fresh)),
        "naive_item_churn": naive_churn / max(1, len(common)),
        "aligned_item_churn": aligned_churn / max(1, len(common)),
        "clusters_reused": len(matched_new),
        "old_paths_recycled": min(len(set(fresh.values())) - len(matched_new), len(set(old.values())) - len(matched_old)),
        "vocabulary_expansions": max(0, len(set(fresh.values())) - len(set(old.values()))),
        "fresh_clusters": len(set(fresh.values())),
        "aliases": [
            {"from": "/".join(old[item_id]), "to": "/".join(aligned[item_id]), "item_id": item_id}
            for item_id in sorted(common) if old[item_id] != aligned[item_id]
        ][:100],
        "rollout": ["shadow", "dual-read", "dual-write", "cutover", "tombstone-expiry"],
    }
    return aligned, plan


def prefix_churn(old: Mapping[str, SID], new: Mapping[str, SID]) -> list[dict[str, float]]:
    common = set(old) & set(new)
    depth = min(max((len(sid) for sid in old.values()), default=0), max((len(sid) for sid in new.values()), default=0))
    return [{
        "depth": offset + 1,
        "churn": sum(old[item_id][:offset + 1] != new[item_id][:offset + 1] for item_id in common) / max(1, len(common)),
    } for offset in range(depth)]
