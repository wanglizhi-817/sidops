# SIDOps industrial protocol

## 1. Treat the mapping as governed state

Every artifact must declare:

- `catalog_snapshot_id`, event-time range and inclusion policy;
- content/collaborative encoder versions;
- tokenizer algorithm, widths, seed and training data cutoff;
- mapping version, parent version and checksum;
- generator, trie, cache and policy-filter compatibility;
- owner, rollout phase and expiry date.

Never overwrite a mapping in place. New versions are immutable.

## 2. Preflight gates

Reject a candidate mapping when any hard gate fails:

| Gate | Example threshold | Reason |
|---|---:|---|
| Catalog coverage | 100% eligible items | Missing items cannot be generated |
| New-item coverage | 100% | Cold-start contract |
| Full collision | scenario-specific | Ambiguous item resolution |
| Tail/head collision ratio | bounded | Prevent capacity starvation |
| Prefix entropy | lower bound | Detect collapse/dead codes |
| Existing-item churn | migration budget | Protect histories and caches |
| Invalid decode path | 0 in golden traces | Serving correctness |
| Frozen-generator delta | non-inferior | Mapping metrics alone are insufficient |

Thresholds are business and stack dependent; version them with the report.

## 3. Migration protocol

1. **Shadow:** build new mapping, trie and caches; do not serve.
2. **Dual-read:** accept old/new tokens; compare resolution and policy decisions.
3. **Dual-write:** encode new events in both versions and populate new history state.
4. **Cutover:** switch generator and decoder atomically behind a rollback flag.
5. **Tombstone expiry:** remove aliases only after maximum history/cache TTL.

Never switch a tokenizer without the compatible generator/decoder manifest. If history is too long to dual-write, provide deterministic translation and quantify lost/ambiguous events.

## 4. Cold-start evidence

Evaluate strict event-time splits. A cold item has no interaction before its launch cutoff. Report:

- token coverage and time-to-token;
- valid constrained-decoding exposure;
- category/intent calibration;
- exploration-adjusted impressions and outcomes;
- transition from semantic-only to collaborative evidence.

Random item splits and pretrained-model knowledge of famous items are not sufficient cold-start evidence.

## 5. Long-sequence compatibility

Measure the percentage of stored history tokens that become invalid, translated or ambiguous after migration. Report by history age and user cohort. A 5% mapping churn can affect far more than 5% of users when head items dominate histories.

## 6. Frozen-generator replay

Before online rollout, freeze model weights and compare only the mapping/decoder. Required metrics include legal path rate, item Recall/NDCG, collision resolution, catalog coverage, cold/tail exposure, latency and memory. Then repeat with a generator trained for the new mapping; do not mix these two causal questions.

## 7. Privacy and safety

Item embeddings may encode sensitive text/image attributes. Keep raw content inside approved boundaries, publish only synthetic vectors, document encoder provenance, and audit whether token neighborhoods expose protected or policy-sensitive attributes.
