from __future__ import annotations

import argparse
import json
from pathlib import Path

from .audit import audit_mapping, compare_migrations
from .catalog import load_items
from .demo import generate_catalog_snapshots
from .io import read_csv, sid_from_text, sid_to_text, write_csv, write_json
from .migration import align_by_anchor_overlap
from .report import write_html
from .tokenizer import fit_semantic_ids
from .trie import SemanticTrie


def _read_mapping(path: str | Path) -> dict[str, tuple[str, ...]]:
    rows, _ = read_csv(path)
    return {row["item_id"]: sid_from_text(row["semantic_id"]) for row in rows}


def _write_mapping(path: str | Path, mapping: dict[str, tuple[str, ...]]) -> Path:
    return write_csv(path, [{"item_id": item_id, "semantic_id": sid_to_text(sid)} for item_id, sid in sorted(mapping.items())])


def run_demo(out_dir: str | Path) -> dict[str, object]:
    root = Path(out_dir)
    first_path, second_path = generate_catalog_snapshots(root)
    first = load_items(read_csv(first_path)[0])
    second = load_items(read_csv(second_path)[0])
    old = fit_semantic_ids(first, widths=(6, 5, 4), seed=17)
    fresh = fit_semantic_ids(second, widths=(6, 5, 4), seed=41)
    aligned, plan = align_by_anchor_overlap(old, fresh)
    old_audit = audit_mapping(first, old)
    naive_audit = audit_mapping(second, fresh, old)
    aligned_audit = audit_mapping(second, aligned, old)
    comparison = compare_migrations(naive_audit, aligned_audit)
    trie = SemanticTrie(aligned)
    valid_traces = list(aligned.values())[:50]
    traces = valid_traces + [("invalid", "path")]
    serving = trie.validate_traces(traces)
    _write_mapping(root / "mapping_v1.csv", old)
    _write_mapping(root / "mapping_v2_naive.csv", fresh)
    _write_mapping(root / "mapping_v2_aligned.csv", aligned)
    write_json(root / "audit_v1.json", old_audit)
    write_json(root / "audit_v2_naive.json", naive_audit)
    write_json(root / "audit_v2_aligned.json", aligned_audit)
    write_json(root / "migration_plan.json", plan)
    write_json(root / "comparison.json", comparison)
    write_json(root / "serving_validation.json", serving)
    write_html(root / "report.html", comparison, aligned_audit)
    return {"comparison": comparison, "audit": aligned_audit, "plan": plan, "serving": serving}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sidops", description="Version, audit and migrate semantic IDs")
    sub = parser.add_subparsers(dest="command", required=True)
    demo = sub.add_parser("demo", help="run a deterministic catalog lifecycle")
    demo.add_argument("--out-dir", default="artifacts/demo")
    audit = sub.add_parser("audit", help="audit a catalog and item-to-SID mapping")
    audit.add_argument("catalog")
    audit.add_argument("mapping")
    audit.add_argument("--previous")
    audit.add_argument("--out", default="audit.json")
    migrate = sub.add_parser("migrate", help="align a fresh mapping with the previous version")
    migrate.add_argument("previous")
    migrate.add_argument("fresh")
    migrate.add_argument("--out-dir", default="artifacts/migration")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "demo":
        result = run_demo(args.out_dir)
    elif args.command == "audit":
        items = load_items(read_csv(args.catalog)[0])
        result = audit_mapping(items, _read_mapping(args.mapping), _read_mapping(args.previous) if args.previous else None)
        write_json(args.out, result)
    else:
        old, fresh = _read_mapping(args.previous), _read_mapping(args.fresh)
        aligned, plan = align_by_anchor_overlap(old, fresh)
        root = Path(args.out_dir)
        _write_mapping(root / "mapping_aligned.csv", aligned)
        write_json(root / "migration_plan.json", plan)
        result = plan
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
