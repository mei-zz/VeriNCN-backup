# CAP20_20261017 — 20 epoch 容量匹配路由对照

日期：2026-10-17。状态：协议冻结，validation-only，test 关闭。

## 问题

20 epoch 预算实验显示：完整模型在 PubMed/CiteSeer 上略高于 FIXED_CONTEXT，但 FIXED_CONTEXT 只有 258 个新增参数，完整模型有 341 个（DSR 308 + 上下文 33）。本实验补两个**同容量**对照，区分“候选路由上下文”与“多出的 83 个参数”：

1. **ROUTER_SHUFFLE_CONTEXT**：保留完整 83 参数 router，只把 router 的候选上下文移动到已有的 degree/GRAPH/P3/P4 分层 donor；专家与语义输入不变。与完整模型同架构、同参数量。
2. **GLOBAL_CAP_CONTEXT**：保留同一 83 参数 router，但输入零上下文（DSR 的 A10 定义）。router 输出对所有候选相同，是一个等容量的全局学习融合。

## 数据与协议

- 数据集：Cora、PubMed、CiteSeer；沿用既有 canonical publication 划分。
- 种子 0–9；20 epoch 固定最终 checkpoint；validation only；不读取 test；不生成新划分。
- 负采样：直接复用 `BUDGET20_20261017/schedules` 的固定候选总体 20 epoch 计划（前 5 epoch 与冻结 5 epoch 计划逐位一致；epoch 6–20 从冻结负例池重采样）。本实验不重新采样。
- 输出：60 次训练（2 arms × 3 数据集 × 10 种子）；每 run 在 epoch 5 和 20 各评估一次。
- 20 epoch 完整模型、DSR、D_COS、FIXED_CONTEXT、COUNT_CONTEXT 的结果直接从 `BUDGET20_20261017/training` 读取，不重训。

## 参考与 parity

- ROUTER_SHUFFLE_CONTEXT：5 epoch 参考为 `PAPER_MECHANISM_120_20261017` 的 ROUTER_SHUFFLE；要求初始哈希、前 5 epoch 负采样/permutation/RNG trace 和 epoch 5 validation 全部一致。
- GLOBAL_CAP_CONTEXT：5 epoch 参考为正式 D_CONTEXT；只要求初始哈希、前 5 epoch schedule/trace 一致，**不要求** epoch 5 validation 一致（零上下文 router 与完整 router 不是同一 5 epoch 模型）。
- 任何 run 的初始哈希、schedule/trace parity 失败则停止；不进入汇总。

## 预声明统计

- Family A：ROUTER_SHUFFLE_CONTEXT 的 20−5 epoch 配对 MRR，3 个数据集，Holm 3。
- Family B：完整模型20 − ROUTER_SHUFFLE_CONTEXT20、完整模型20 − GLOBAL_CAP_CONTEXT20，3 数据集 × 2 对照 = 6 项，Holm 6。
- 描述性：完整模型20 − BUDGET20 的 D_COS/B3/FIXED_CONTEXT/COUNT_CONTEXT，12 项，单独 Holm，标注为描述性。
- 每项报告均值差、10 个配对种子、胜数、10,000 次 paired bootstrap 95% 区间、精确双侧 sign-flip p、Holm p。非显著不解释为等价。

## 解释规则

- 完整模型 > ROUTER_SHUFFLE_CONTEXT 且显著：候选特定的路由上下文在等容量下有增量；否则路由上下文对应性不是必要机制。
- 完整模型 > GLOBAL_CAP_CONTEXT 且显著：候选相关的路由权重优于等容量全局融合；否则 I2 更可能主要是容量/全局融合效应。
- FIXED_CONTEXT（258 参数）与 GLOBAL_CAP_CONTEXT（341 参数）应一起报告，避免把容量差异误写成路由机制。
- 所有结果仍只是 validation；不能替代 5 epoch test 主结果，也不能与 test 数值混排。

## 停止条件

- schedule/初始哈希/trace/要求的 epoch-5 validation 不一致：停止并报告。
- 任一训练失败：停止，不自动重试不同配置；修复实现错误后可续跑。
- 磁盘 < 2 GiB 或总调度超过 2 小时：停止，保留已完成结果。
- 不读取 test；不生成新划分；不修改 I1/I2/I3 定义；不做超参数搜索。
