# 2026 推荐技术方向判断：哪些是主航道，哪些仍是“LLM 特征拼接”

## 结论排序

| 方向 | 工业成熟度 | 研究空间 | 开源切入点 | 判断 |
|---|---:|---:|---:|---|
| 长序列基础模型 | 高 | 高 | 中 | 大厂主航道，但完整训练门槛很高 |
| 生成式推荐 / Semantic ID | 中高 | 很高 | 很高 | 最适合形成新开源基础设施 |
| 世界知识冷启动 | 中 | 很高 | 高 | 与 Semantic ID、MLLM 强耦合 |
| 去偏、多样性、长期价值 | 中高 | 很高 | 高 | 必须进入评价和 post-training |
| 推荐 Agent | 早中期 | 很高 | 中 | 必须绑定真实库存、检索和转化，不能只做对话 Demo |
| LLM embedding + 传统排序 | 高度同质化 | 低 | 低 | 不应作为主项目 |

## 长序列

Meta 的 HSTU/Generative Recommenders、Meta 2026 多阶段序列架构，以及字节 LONGER 都说明长上下文已经从论文问题进入基础设施共建。LONGER 披露其在广告、电商等十余场景部署并服务十亿级用户；Meta 则把重型离线用户建模与轻型在线目标交互解耦。

真正难点不是把 max length 从 200 改成 2000，而是：历史 token 的身份稳定性、异构事件结构、时间漂移、负反馈、计算/收益 scaling law、离线状态与在线 target interaction 的一致性。Semantic ID 一旦改版，历史序列会整体失语，因此 SID 生命周期是长序列的基础问题。

## 生成式推荐

快手 OneRec 已经验证统一生成式路线的工业可行性；YouTube PLUM 把预训练语言模型、Semantic ID、领域续训和生成检索推向十亿用户规模；Google 的 STATIC 说明严格约束解码也开始进入硬件协同阶段。竞争焦点正在从“能否生成 item”转向 tokenizer、后训练、受约束解码、item-level scoring 和生产迁移。

## 冷启动

冷启动不应再等价于“给新品抽一个文本 embedding”。世界知识/多模态模型应生成或对齐新品的可验证语义身份，使其在零交互时进入用户历史和生成空间；随后通过真实曝光快速吸收协同证据。关键评价必须使用时间切分、零行为 cohort、目录新增和曝光偏差，而不是随机拆分 MovieLens。

## 去偏与长期价值

生成模型会继承并放大训练分布的头部偏置。Semantic ID 的 code capacity 分配本身就是一种偏置：长尾商品若共享高碰撞路径，即便 generator 学得更强，也无法获得独立身份。因此 SIDOps 把头/尾碰撞、容量和新品覆盖作为上线门禁，而不是只报 overall Recall。

## Agent 推荐

Agent 值得做，但必须“grounded”：生成 query 后真实检索库存、检查约束，再基于下游商品和转化反馈优化。只让 LLM 模拟用户或生成解释，容易退化为 Prompt Demo。更成熟的切入点是把推荐 Agent 接到版本化 catalog/SID registry、受约束解码和可追溯 reward 上。

## 为什么选择 SIDOps

它同时连接四条主线但保持问题聚焦：

1. 多模态与世界知识提供新品表征；
2. Semantic ID 将表征转化为生成接口；
3. 长序列消费这些 token；
4. generator/agent 通过目录约束进行合法解码。

缺失的公共能力不是又一个模型，而是这一接口的版本、迁移、容量、回滚和证据链。

## 主要工业证据

- Meta, *Actions Speak Louder than Words / Generative Recommenders*: <https://github.com/meta-recsys/generative-recommenders>
- ByteDance, *LONGER*: <https://arxiv.org/abs/2505.04421>
- Kuaishou, *OneRec*: <https://arxiv.org/abs/2502.18965>
- Kuaishou, *OneRec Technical Report*: <https://arxiv.org/abs/2506.13695>
- YouTube, *PLUM*: <https://arxiv.org/abs/2510.07784>
- Meta, *Semantic ID stability*: <https://arxiv.org/abs/2504.02137>
- Google, *STATIC constrained decoding*: <https://research.google/pubs/vectorizing-the-trie-efficient-constrained-decoding-for-llm-based-generative-retrieval-on-accelerators/>
- Industrial music service, *Gryphon*: <https://arxiv.org/abs/2606.08604>
- E-commerce agent, *QueryAgent-R1*: <https://arxiv.org/abs/2606.05671>
