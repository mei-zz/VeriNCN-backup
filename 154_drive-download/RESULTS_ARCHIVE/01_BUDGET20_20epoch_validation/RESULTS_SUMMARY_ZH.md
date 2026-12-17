# 20 epoch 固定预算验证实验：结果与论文含义

日期：2026-10-17。任务：`BUDGET20_20261017`。状态：**COMPLETE**，validation-only，test 未读取。

## 1. 完成与审计

- 210/210 次训练完成：7 arms × 3 数据集 × 10 种子。
- 每个 run 在 epoch 5 和 epoch 20 各做一次 validation 评分，共 420 个评分 NPZ、210 个最终 checkpoint。
- 所有 run 的审计均为真：
  - 初始完整模型哈希与对应冻结 5 epoch 参考一致；
  - 20 epoch 计划的前 5 epoch 与冻结 5 epoch 计划逐位一致；
  - 前 5 epoch 的负采样、PermIterator、CPU/CUDA RNG trace 与冻结参考一致；
  - epoch 5 validation 与冻结 5 epoch 参考的最大绝对差为 **0.0**；
  - 210 个 checkpoint 哈希互不相同；
  - `test_accessed=False`、`test_scored=False`、无新划分。
- 设计标记：`FROZEN_POOL_RESAMPLE_V1`。

本地结果：`10_后续实验_20261017/budget20/server_results/`（`reports/RESULTS.json`、`reports/ALL_PER_SEED_METRICS.csv`、`reports/FINAL_REPORT.md`、210 个 `result.json`、420 个 NPZ）。

## 2. 协议边界（必须和结果一起写）

- 前 5 epoch 使用冻结的官方 5 epoch 负采样计划；epoch 6–20 从这 5 个 epoch 的负例并集中按固定 RNG 确定性重采样。
- 因此这是**同一冻结候选总体上的更长优化预算**，不是原生 20 epoch 重新采样。所有候选都已存在于冻结的 R-HSPE/GRAPH/PBD/router/语义特征缓存中；本任务没有重建特征缓存。
- 服务器当时只剩约 5–6 GB 磁盘，原生 20 epoch 重采样需要重建全部结构/路由/语义特征缓存，不在本任务范围内。
- 指标全部是 validation；不能与已冻结的 5 epoch test 数值直接比较。

## 3. 5→20 epoch 的 validation MRR

| 数据集 | Arm | MRR5 | MRR20 | ΔMRR | 胜数 | Holm p |
|---|---|---:|---:|---:|---:|---:|
| Cora | B0 NCNC | 0.666612 | 0.753131 | +0.086519 | 10/10 | 0.041016 |
| Cora | B3 DSR | 0.685538 | 0.787320 | +0.101782 | 10/10 | 0.041016 |
| Cora | D_CONTEXT 完整 | 0.734278 | 0.822200 | +0.087922 | 10/10 | 0.041016 |
| Cora | D_COS | 0.726138 | 0.809041 | +0.082903 | 10/10 | 0.041016 |
| Cora | N_CONTEXT | 0.727216 | 0.805078 | +0.077862 | 10/10 | 0.041016 |
| Cora | FIXED_CONTEXT | 0.735894 | 0.817324 | +0.081430 | 10/10 | 0.041016 |
| Cora | COUNT_CONTEXT | 0.736415 | 0.819037 | +0.082623 | 10/10 | 0.041016 |
| PubMed | B0 NCNC | 0.837805 | 0.924381 | +0.086576 | 10/10 | 0.041016 |
| PubMed | B3 DSR | 0.877305 | 0.936430 | +0.059126 | 10/10 | 0.041016 |
| PubMed | D_CONTEXT 完整 | 0.907353 | 0.944141 | +0.036788 | 10/10 | 0.041016 |
| PubMed | D_COS | 0.898744 | 0.938906 | +0.040162 | 10/10 | 0.041016 |
| PubMed | N_CONTEXT | 0.887997 | 0.933472 | +0.045475 | 10/10 | 0.041016 |
| PubMed | FIXED_CONTEXT | 0.907196 | 0.941841 | +0.034646 | 10/10 | 0.041016 |
| PubMed | COUNT_CONTEXT | 0.910306 | 0.943680 | +0.033373 | 10/10 | 0.041016 |
| CiteSeer | B0 NCNC | 0.840362 | 0.869716 | +0.029353 | 10/10 | 0.041016 |
| CiteSeer | B3 DSR | 0.841874 | 0.888483 | +0.046609 | 10/10 | 0.041016 |
| CiteSeer | D_CONTEXT 完整 | 0.886435 | 0.917796 | +0.031361 | 10/10 | 0.041016 |
| CiteSeer | D_COS | 0.857629 | 0.906459 | +0.048831 | 10/10 | 0.041016 |
| CiteSeer | N_CONTEXT | 0.887986 | 0.891166 | +0.003180 | 4/10 | 0.416016 |
| CiteSeer | FIXED_CONTEXT | 0.890725 | 0.909034 | +0.018309 | 10/10 | 0.041016 |
| CiteSeer | COUNT_CONTEXT | 0.895682 | 0.917742 | +0.022060 | 9/10 | 0.041016 |

## 4. 20 epoch 完整模型相对各对照（validation MRR）

| 数据集 | 对照 | ΔMRR | 胜数 | 95% CI | Holm p |
|---|---|---:|---:|---|---:|
| Cora | B3 DSR | +0.034880 | 10/10 | [+0.026924, +0.041879] | 0.029297 |
| Cora | D_COS | +0.013159 | 10/10 | [+0.007663, +0.019077] | 0.029297 |
| Cora | N_CONTEXT | +0.017122 | 7/10 | [+0.003694, +0.030527] | 0.283203 |
| Cora | FIXED_CONTEXT | +0.004877 | 7/10 | [+0.000887, +0.009607] | 0.283203 |
| Cora | COUNT_CONTEXT | +0.003163 | 6/10 | [-0.002768, +0.009054] | 1.000000 |
| PubMed | B3 DSR | +0.007711 | 10/10 | [+0.005916, +0.009649] | 0.029297 |
| PubMed | D_COS | +0.005235 | 9/10 | [+0.003086, +0.007901] | 0.029297 |
| PubMed | N_CONTEXT | +0.010669 | 10/10 | [+0.009646, +0.011660] | 0.029297 |
| PubMed | FIXED_CONTEXT | +0.002300 | 10/10 | [+0.001315, +0.003320] | 0.029297 |
| PubMed | COUNT_CONTEXT | +0.000461 | 7/10 | [-0.000796, +0.001939] | 1.000000 |
| CiteSeer | B3 DSR | +0.029313 | 10/10 | [+0.025064, +0.032813] | 0.029297 |
| CiteSeer | D_COS | +0.011337 | 8/10 | [+0.004392, +0.018628] | 0.082031 |
| CiteSeer | N_CONTEXT | +0.026630 | 10/10 | [+0.019009, +0.035201] | 0.029297 |
| CiteSeer | FIXED_CONTEXT | +0.008762 | 10/10 | [+0.005816, +0.012276] | 0.029297 |
| CiteSeer | COUNT_CONTEXT | +0.000054 | 5/10 | [-0.003659, +0.003870] | 1.000000 |

完整模型相对 NCNC（描述性）：Cora +0.069069（10/10）、PubMed +0.019760（10/10）、CiteSeer +0.048080（10/10）。

## 5. 关键结论

1. **5 epoch 远未收敛。** 所有 arm 从 5→20 epoch 都显著提升；Cora 的 B3 提升 +0.1018，完整模型 +0.0879；PubMed 完整模型 +0.0368；CiteSeer 完整模型 +0.0314。5 epoch 的相对排序不能直接当作收敛后的排序。论文必须增加“训练预算敏感性”说明，或明确解释为什么主协议固定 5 epoch。
2. **完整模型相对 DSR 的增益在 20 epoch 仍稳定存在。** +0.0349/+0.0077/+0.0293，均 10/10，Holm p=0.0293。结构+上下文包相对 DSR 的优势不是纯 5 epoch 现象。
3. **完整模型相对 D_COS 的特异性增益在 Cora/PubMed 仍成立，在 CiteSeer 减弱。** Δ=+0.0132（10/10，Holm 0.0293）、+0.0052（9/10，Holm 0.0293）、+0.0113（8/10，Holm 0.082）。5 epoch test 的 CiteSeer +0.0182（10/10，Holm 0.035）在 20 epoch validation 下不再 Holm 显著。I3 的表述应写成“数据集/预算依赖”，不能写“所有设定下稳定”。
4. **COUNT_CONTEXT 与完整模型在 20 epoch 基本等价。** +0.0032/+0.0005/+0.0001，全部不显著。仅计数替代 R 分支在更长训练下仍然足够；完整 token 编码没有被证明必要。这与 5 epoch 的 120 次消融一致，I1 应继续作为具体设计而非必要性主张。
5. **FIXED_CONTEXT 与完整模型的差距很小。** +0.0049（Cora，7/10，不显著）、+0.0023（PubMed，10/10，Holm 显著）、+0.0088（CiteSeer，10/10，Holm 显著）。动态路由在 PubMed/CiteSeer 有小的、稳定的均值优势，但 Cora 方向混合。5 epoch 时“固定融合与动态路由竞争”的结论在 20 epoch 下变成“动态路由略优但效应很小”；I2 仍不能写成已证实的强机制。
6. **CiteSeer 的 N_CONTEXT 反转是新的正向证据。** 5 epoch 时 N_CONTEXT 高于完整模型；20 epoch 时完整模型 0.9178 vs N_CONTEXT 0.8912（+0.0266，10/10，Holm 0.0293）。结构模块在更长训练下对 CiteSeer 变得更有价值。但 N_CONTEXT 自身从 5→20 只提升 +0.0032（4/10，不显著），说明“只加上下文”在该数据集上很快饱和。
7. **完整模型相对 NCNC 在 20 epoch 仍正向：** +0.0691/+0.0198/+0.0481，均 10/10。

## 6. 对论文的影响

- **5 epoch test 主结果仍然是已冻结的主结果；20 epoch 结果是 validation-only 的预算敏感性证据，不能替换主表，也不能与 5 epoch test 数值直接比较。**
- 论文需要新增一段/一张补充表，报告 5→20 epoch 的 validation 变化，并写明固定候选总体的限制。
- I3 的证据等级：5 epoch test 最强；20 epoch validation 下 Cora/PubMed 支持，CiteSeer 变成正向但不 Holm 显著。措辞应从“稳定增益”收窄为“在 Cora/PubMed 上跨预算成立，CiteSeer 随预算减弱”。
- I1：COUNT_CONTEXT 在 20 epoch 基本等价，不能写“完整 rank token 必要”；可写“具体编码设计，计数替代是强对照”。
- I2：动态路由在 20 epoch 对 PubMed/CiteSeer 有小优势，但 Cora 不显著；不能写“路由已被证明是增益原因”。
- 完整模型相对 DSR/NCNC 的 20 epoch 优势仍正向，这是论文可以保留的主要系统级结论。

## 7. 下一步决策

### 方案 A（推荐，完整性优先）

保留 5 epoch test 作为主结果；把 20 epoch validation 作为预算敏感性分析写入论文；随后做外部基线审计和容量匹配对照（validation-only）。不新增 test。

### 方案 B（若想把 20 epoch 变成主结果）

需要对现有 210 个 20 epoch checkpoint 做一次**预先声明的 test 评分**（不重训）。这是新的 test 使用，必须由你明确授权；需要为 FIXED_CONTEXT/COUNT_CONTEXT 补 test 评分代码。评分后仍需披露 20 epoch 的固定候选总体限制；原生 20 epoch 重采样需要新的特征缓存和训练，不在当前磁盘/任务范围内。

### 方案 C（补机制对照）

在 20 epoch 下补容量匹配的固定/全局融合和更强计数对照。当前 FIXED_CONTEXT 只有 258 参数，完整模型 341；容量匹配后固定融合可能更接近完整模型。这会进一步收窄 I2 的机制表述，但能提前回答审稿人的“参数容量不公平”质疑。

**建议顺序：A → 外部基线审计 → 容量匹配对照；是否进入 B 由你决定。**

## 8. 文件

- 逐种子六指标（5 与 20 epoch）：`server_results/reports/ALL_PER_SEED_METRICS.csv`
- 全部配对统计：`server_results/reports/RESULTS.json`
- 人类可读报告：`server_results/reports/FINAL_REPORT.md`
- 210 个逐 run 结果：`server_results/training/{dataset}/seed_{seed}/{arm}/result.json`
- 420 个 epoch-5/20 评分：同目录 `validation_scores_epoch5.npz`、`validation_scores_epoch20.npz`
- 协议：`PROTOCOL.md`
- 源冻结与启动审计：`SOURCE_FREEZE.json`、`server_results/STATUS.json`
