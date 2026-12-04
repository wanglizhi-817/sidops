# SIDOps

English | [简体中文](README.zh-CN.md) | [Technical report](docs/technical-report.zh-CN.md) | [Integration protocol](docs/industrial-protocol.md)

<img src="docs/assets/sidops-hero.svg" alt="Semantic ID release and migration flow" width="100%" />

Version audit and migration tooling for Semantic IDs in generative recommenders. It reviews changes to the `item → token path` contract before codebook rollout.

## Problem

Semantic IDs are referenced by training targets, user histories, generator vocabularies, constrained-decoding tries, caches, and the live catalog. An unmanaged codebook rebuild can invalidate old history, strand cold items, desynchronize the generator and catalog, and make rollback impossible.

SIDOps audits that identity contract. It does not provide a new multimodal encoder or production quantizer.

## Release questions

| Question | Evidence |
|---|---|
| Does the catalog map completely? | Missing/unknown items and cold-item coverage |
| Is capacity healthy? | Per-level utilization, entropy, max/P95 bucket, collision rate |
| Is the tail crowded out? | Head/tail collision comparison |
| What changes during rebuild? | Item churn, prefix churn, and aliases |
| Can serving migrate safely? | Shadow, dual-read/write, cutover, tombstone, rollback plan |
| Can decoding resolve outputs? | Trie legality and collision resolution |

## Input

```text
item_id,category,popularity,is_new,emb_0,emb_1,...,emb_n
```

A production review should also retain old/new mappings, encoder and codebook versions, generator version, catalog snapshot time, and rollback version.

## Run

```bash
python3 -m pip install -e .

sidops audit /secure/catalog_v2.csv /secure/mapping_v2.csv \
  --previous /secure/mapping_v1.csv \
  --out /secure/sid_audit.json

sidops migrate /secure/mapping_v1.csv /secure/mapping_v2.csv \
  --out-dir /secure/sid_migration
```

The audit rejects empty catalogs, catalog/mapping mismatches, inconsistent path depths, and empty tokens.

## Alignment scope

Anchor-overlap alignment removes terminal-ID label permutation and reuses retired paths. It does not prove that hierarchical prefix semantics or generator behavior are preserved. Every generated plan therefore sets `cutover_qualified=false` until external evidence clears hierarchical preservation, frozen-generator replay, online catalog parity, and rollback rehearsal.

## Maturity

Mapping audit, terminal churn analysis, trie validation, and migration state planning are usable for pre-integration offline review, but they do not authorize cutover. The bundled tokenizer is a deterministic protocol fixture, not a production quantizer. There is not yet a frozen-generator replay adapter, so SIDOps alone cannot authorize a serving cutover. Synthetic catalog results are not recommendation lift.

Measure value by avoided codebook incidents, lower unnecessary churn, shorter migration lead time, and valid cold-item coverage.

```bash
make test
```

See [ROADMAP.md](ROADMAP.md). MIT licensed.
