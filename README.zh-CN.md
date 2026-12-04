# SIDOps

[English](README.md) | 简体中文 | [技术报告](docs/technical-report.zh-CN.md) | [接入协议](docs/industrial-protocol.md)

<img src="docs/assets/sidops-hero.svg" alt="Semantic ID 发布与迁移流程" width="100%" />

Semantic ID 版本审计与迁移工具。适用于生成式推荐中 `item → token path` 发生重训、扩容或目录变更时的发布评审。

## 业务问题

Semantic ID 不只是离线聚类结果。它同时被训练 target、用户历史、生成器词表、约束解码 Trie、缓存和在线目录引用。codebook 改版如果缺少版本治理，会出现：

- 老商品 token 大面积变化，历史序列和训练 target 失效；
- 新品没有合法路径或只能进入高碰撞 bucket；
- generator 仍输出旧路径，线上目录已经切到新版本；
- 回滚时找不到旧 ID、alias 或 tombstone。

SIDOps 管理的是这套身份契约，不负责发明新的多模态 encoder 或生成模型。

## 发布前要回答的问题

| 问题 | 输出 |
|---|---|
| 新目录是否完整覆盖 | missing/unknown item、new-item coverage |
| 码本容量是否健康 | 各层利用率、熵、最大/P95 bucket、碰撞率 |
| 长尾是否被挤压 | 头部/尾部 collision 对比 |
| 改版影响多大 | 商品级 churn、prefix churn、alias 数量 |
| 能否安全切换 | shadow、dual-read、dual-write、cutover、tombstone 计划 |
| 解码是否合法 | Trie next-token、合法路径和碰撞解析 |

## 输入

目录与 embedding：

```text
item_id,category,popularity,is_new,emb_0,emb_1,...,emb_n
```

生产评审还应保留旧/新 mapping、encoder 版本、codebook 版本、生成器版本、目录快照时间和回滚版本。embedding 可以来自多模态或协同模型，SIDOps 不绑定具体 encoder。

## 使用方式

```bash
python3 -m pip install -e .

sidops audit /secure/catalog_v2.csv /secure/mapping_v2.csv \
  --previous /secure/mapping_v1.csv \
  --out /secure/sid_audit.json

sidops migrate /secure/mapping_v1.csv /secure/mapping_v2.csv \
  --out-dir /secure/sid_migration
```

审计会拒绝空目录、catalog/mapping 不一致、深度不一致和空 token。

## 正确理解对齐能力

当前 anchor overlap 解决的是终端 ID 的标签置换和旧路径复用，用于降低不必要的 item churn。它不会改变新 codebook 的商品分区，也不能证明层级 prefix 语义和 generator 行为保持不变。所有迁移计划因此固定输出 `cutover_qualified=false`，直到外部系统补齐层级保持、冻结 generator 回放、在线目录 parity 和回滚演练。

因此迁移计划明确标记为 `terminal-id relabeling`。正式 cutover 前必须对冻结 generator 做回放，验证：

- target token likelihood 和合法路径率；
- prefix 级流量、碰撞和目录解析；
- 新品、长尾和核心类目的召回；
- 双版本缓存、alias、tombstone 和回滚。

## 当前成熟度

- mapping 审计、终端 churn 分析、Trie 和迁移状态机可用于接入前离线审计，但不会批准 cutover；
- 仓库内 tokenizer 是确定性基线，只用于协议测试，不是生产量化器；
- 尚未内置冻结 generator replay adapter，因此单靠当前报告不能批准线上切换；
- 合成目录结果不代表推荐收益。

项目价值应以减少 codebook 改版事故、降低无意义 churn、缩短迁移周期和提升新品合法覆盖衡量。

```bash
make test
```

路线图见 [ROADMAP.md](ROADMAP.md)，许可证为 MIT。
