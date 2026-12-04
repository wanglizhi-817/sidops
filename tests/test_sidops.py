import json
import tempfile
import unittest
from pathlib import Path

from sidops.audit import audit_mapping
from sidops.catalog import load_items
from sidops.cli import run_demo
from sidops.demo import generate_catalog_snapshots
from sidops.io import read_csv
from sidops.migration import align_by_anchor_overlap
from sidops.tokenizer import fit_semantic_ids
from sidops.trie import SemanticTrie


class SIDOpsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        first, second = generate_catalog_snapshots(self.root)
        self.first = load_items(read_csv(first)[0])
        self.second = load_items(read_csv(second)[0])

    def tearDown(self):
        self.temp.cleanup()

    def test_tokenizer_is_deterministic_and_complete(self):
        left = fit_semantic_ids(self.first, widths=(4, 3, 2), seed=3)
        right = fit_semantic_ids(self.first, widths=(4, 3, 2), seed=3)
        self.assertEqual(left, right)
        self.assertEqual(set(left), {item.item_id for item in self.first})
        self.assertTrue(all(len(sid) == 3 for sid in left.values()))

    def test_audit_reports_cold_coverage_and_purity(self):
        mapping = fit_semantic_ids(self.second, widths=(6, 5, 4), seed=41)
        audit = audit_mapping(self.second, mapping)
        self.assertEqual(audit["new_item_coverage"], 1.0)
        self.assertGreater(audit["category_purity"], 0.75)
        self.assertEqual(len(audit["levels"]), 3)

    def test_alignment_reduces_churn_without_changing_partition(self):
        old = fit_semantic_ids(self.first, widths=(6, 5, 4), seed=17)
        fresh = fit_semantic_ids(self.second, widths=(6, 5, 4), seed=41)
        aligned, plan = align_by_anchor_overlap(old, fresh)
        naive = audit_mapping(self.second, fresh, old)
        stable = audit_mapping(self.second, aligned, old)
        self.assertLessEqual(stable["item_churn"], naive["item_churn"])
        self.assertFalse(plan["cutover_qualified"])
        self.assertIn("frozen-generator-replay", plan["blocking_gates"])
        self.assertAlmostEqual(stable["category_purity"], naive["category_purity"])
        self.assertAlmostEqual(plan["aligned_item_churn"], stable["item_churn"])
        expected_expansion = max(0, len(set(fresh.values())) - len(set(old.values())))
        self.assertEqual(plan["vocabulary_expansions"], expected_expansion)
        self.assertEqual({len(sid) for sid in aligned.values()}, {len(sid) for sid in old.values()})
        self.assertLessEqual(
            len({sid[0] for sid in aligned.values()}), len({sid[0] for sid in old.values()}) + expected_expansion
        )

    def test_trie_rejects_invalid_paths_and_resolves_collisions(self):
        mapping = fit_semantic_ids(self.first, widths=(3, 2, 2), seed=5)
        trie = SemanticTrie(mapping)
        one_sid = next(iter(mapping.values()))
        self.assertTrue(trie.is_valid(one_sid))
        self.assertTrue(trie.resolve(one_sid))
        candidates = trie.resolve(one_sid)
        scores = {item_id: float(index) for index, item_id in enumerate(candidates)}
        self.assertEqual(trie.resolve_ranked(one_sid, scores, limit=1)[0], candidates[-1])
        self.assertFalse(trie.is_valid(("no", "such", "path")))
        self.assertIn(one_sid[0], trie.valid_next(()))

    def test_demo_emits_auditable_artifacts(self):
        result = run_demo(self.root / "out")
        self.assertTrue(result["comparison"]["invariant_semantic_partition"])
        self.assertGreater(result["comparison"]["absolute_churn_reduction"], 0)
        self.assertTrue((self.root / "out" / "migration_plan.json").exists())
        saved = json.loads((self.root / "out" / "comparison.json").read_text())
        self.assertEqual(saved["schema_version"], "1.0")
        self.assertFalse(result["plan"]["cutover_qualified"])

    def test_audit_rejects_empty_or_malformed_identity_space(self):
        with self.assertRaises(ValueError):
            audit_mapping([], {})
        mapping = fit_semantic_ids(self.first, widths=(3, 2, 2), seed=5)
        first_id = next(iter(mapping))
        mapping[first_id] = ("", "bad", "path")
        with self.assertRaises(ValueError):
            audit_mapping(self.first, mapping)


if __name__ == "__main__":
    unittest.main()
