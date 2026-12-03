<div align="center">
  <img src="docs/assets/sidops-hero.svg" alt="SIDOps" width="880" />
  <p><strong>Semantic ID 是生产状态，不是一次性预处理产物。</strong></p>
  <p><a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="docs/technical-report.zh-CN.md">中文技术报告</a></p>
</div>

SIDOps 是生成式推荐 Semantic ID 的生产生命周期控制面。它把 `item → token path` 当作多模态表征、长序列、生成解码、在线目录和回滚共同依赖的**版本化契约**。

这不是“LLM embedding 拼进 DIN”。项目解决采用语义 token 之后真正困难的问题：

- 零行为新品如何当天进入词表，而不是等待协同信号？
- codebook 重训会让多少老商品身份变化？
- 长尾商品是否被压进高碰撞 bucket？
- 如何在语义分区不变的情况下复用稳定 token？
- generator、历史序列、Trie、缓存和策略如何双版本迁移与回滚？

## 五分钟跑通

```bash
git clone https://github.com/wanglizhi-817/sidops.git
cd sidops
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
sidops demo --out-dir artifacts/demo
```

确定性演示构造两个目录快照，包含表征漂移、44 个下架商品和 160 个零行为新品：

| 结果 | 数值 |
|---|---:|
| 共同商品 | 436 |
| 直接重建 ID churn | 94.04% |
| 锚点对齐后 churn | 71.56% |
| churn 绝对下降 | 22.48pp |
| 新品 token 覆盖率 | 100% |
| 语义分区/纯度变化 | 0 |

这是合成目录压力实验，不是推荐收益。剩余 churn 仍高，恰恰说明“稳定标签重映射”只解决任意编号置换，真实分区漂移需要分层匹配、增量分配和 generator-aware 回放。

## v0.1 能力

- 任意文本/图像/多模态 embedding 的确定性层次 tokenizer 基线；
- 利用率、熵、碰撞、类目纯度、头尾容量审计；
- 商品级和前缀级 churn、上新、下架与受影响路径；
- 基于共同商品锚点的 code 空间对齐，不改变新分区；
- shadow → dual-read → dual-write → cutover → tombstone 的迁移计划；
- 约束解码 Trie、合法路径检查和碰撞解析接口；
- JSON/CSV/HTML 审计产物，核心运行零依赖。

## 为什么它同时属于冷启动、长序列和生成式推荐

多模态/世界知识为新品提供零行为语义；Semantic ID 把这种语义离散化为生成目标；用户几千条历史被表示为 token 序列；生成器通过受约束解码连接实时目录。但只要 codebook 改版，历史 token、训练 target、在线缓存和解码路径都会同时失效。SIDOps 管理的就是这个跨层契约。

## 数据合同

```text
item_id,category,popularity,is_new,emb_0,emb_1,...,emb_n
```

Embedding 可来自 MLLM、协同编码器或二者对齐空间。SIDOps 不把某个 encoder 包装成创新，而是验证其形成的身份系统能否稳定、可服务、可迁移。

## 工业边界

- token 覆盖不等于新品获得曝光或成交；
- 类目纯度不等于推荐相关性；
- mapping 审计不能替代冻结 generator 的回放；
- 同 code 数量不等于同 GPU 延迟；
- 生产上线必须双读、影子、灰度、回滚和在线实验。

完整门禁见[工业接入协议](docs/industrial-protocol.md)，方向调研和技术设计见[技术报告](docs/technical-report.zh-CN.md)。

## 许可证

MIT。
