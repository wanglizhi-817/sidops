<div align="center">
  <img src="docs/assets/sidops-hero.svg" alt="SIDOps" width="880" />
  <p><strong>Semantic IDs are production state—not a preprocessing artifact.</strong></p>
  <p><a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="docs/technical-report.zh-CN.md">Technical report / 技术报告</a></p>
  <p><img alt="CI" src="https://github.com/wanglizhi-817/sidops/actions/workflows/ci.yml/badge.svg" /> <img alt="Python" src="https://img.shields.io/badge/python-3.10%2B-2563eb" /> <img alt="license" src="https://img.shields.io/badge/license-MIT-16a34a" /></p>
</div>

SIDOps is a lifecycle control plane for Semantic IDs in production generative recommenders. It treats the `item → token path` mapping as a versioned contract shared by multimodal representation, long-sequence models, generative decoding, catalog serving and rollback.

It does **not** concatenate another LLM embedding into DIN. It addresses what happens after a team adopts semantic item tokens:

- How do zero-behavior items enter the vocabulary immediately?
- How much identifier churn does a codebook refresh cause?
- Which head/tail cohorts lose code capacity or collide?
- Can a new mapping preserve semantic quality while reusing stable identities?
- How do serving, dual-read, aliases and tombstones survive migration?

## Five-minute lifecycle

```bash
git clone https://github.com/wanglizhi-817/sidops.git
cd sidops
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
sidops demo --out-dir artifacts/demo
open artifacts/demo/report.html
```

The deterministic demo creates two catalog snapshots with embedding drift, 44 removals and 160 zero-behavior launches. It fits fresh hierarchical IDs, aligns the new code space to old anchors, emits a migration plan and validates serving paths.

| Result | Value |
|---|---:|
| Common items checked | 436 |
| Naive rebuild item churn | 94.04% |
| Anchor-aligned item churn | 71.56% |
| Absolute churn reduction | 22.48 pp |
| New-item token coverage | 100% |
| Semantic partition/purity change | 0 |

This is a synthetic lifecycle stress test, not a downstream lift claim. The intentionally tight code budget also produces collisions so that capacity and item-resolution failure are visible rather than hidden.

## What ships in v0.1

- Deterministic hierarchical tokenizer for arbitrary text/image/multimodal embeddings.
- Mapping audit: utilization, entropy, collisions, category purity and head/tail allocation.
- Snapshot diff: item and prefix churn, launches, removals and affected paths.
- Anchor-overlap alignment that removes arbitrary code-label permutation without changing cluster membership.
- Machine-readable rollout plan: shadow → dual-read → dual-write → cutover → tombstone expiry.
- Constrained decoding trie with path validity and collision resolution hooks.
- JSON/CSV/HTML artifacts and a zero-runtime-dependency reference implementation.

## Why this is a hard production problem

A semantic token is asked to preserve multimodal meaning, collaborative usefulness, tail identity and decoding efficiency while the catalog changes every minute. A refresh can invalidate cached long histories, generator targets, tries, policy filters and online features at once. Treating the tokenizer as an offline notebook ignores the largest operational risk.

```text
multimodal encoder ─┐
collaborative signal ├─ tokenization ─ versioned SID registry ─ constrained decoder
catalog lifecycle ──┘                      │
                         long histories / generator / rollback
```

## Input contract

Catalog CSV:

```text
item_id,category,popularity,is_new,emb_0,emb_1,...,emb_n
```

Mapping CSV:

```text
item_id,semantic_id
sku-1,d0:3/d1:7/d2:2
```

Embedding creation is deliberately outside the core. It may come from a multimodal model, a collaborative encoder or their aligned representation. SIDOps evaluates and operates the identity contract rather than pretending one encoder is universally correct.

## Commands

```bash
sidops demo --out-dir artifacts/demo
sidops audit catalog.csv mapping.csv --previous mapping_v1.csv --out audit.json
sidops migrate mapping_v1.csv mapping_v2_fresh.csv --out-dir artifacts/migration
make test
```

## Honest boundaries

- Label alignment reduces arbitrary token churn; it does not repair genuine partition drift.
- Category purity is a control, not recommendation relevance.
- New-item token coverage does not prove exposure, clicks or conversions.
- Mapping metrics do not replace frozen-generator replay or online experiments.
- The reference tokenizer is an auditable baseline, not a claim to outperform RQ-VAE or learned tokenizers.

The production gates, generator migration matrix and rollback rules are in the [industrial protocol](docs/industrial-protocol.md). The [Chinese technical report](docs/technical-report.zh-CN.md) explains why SID lifecycle is a current industry wedge spanning cold start, long sequences, multimodality and generative retrieval.

## Roadmap

- v0.2: hierarchical optimal matching, incremental new-item assignment and hard capacity gates.
- v0.3: RQ-VAE/K-means adapters, frozen-generator replay and collision-aware item scorer.
- v0.4: GPU-vectorized constrained decoding adapter and shadow registry service.
- v1.0: versioned registry API, public cold-start benchmark and anonymized industrial case study.

See [ROADMAP.md](ROADMAP.md) and [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT.
