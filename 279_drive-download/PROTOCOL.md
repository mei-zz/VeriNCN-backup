# BUDGET20_20261017 — 20 epoch 固定预算验证实验

日期：2026-10-17（Asia/Shanghai）。状态：协议冻结，validation-only，test 关闭。

## 问题

现有正式主结果是 5 epoch 固定最终 checkpoint。审稿人最可能追问：**完整模型的增益是否只是 5 epoch 下收敛更快？** 本实验在完全相同的既有划分、候选集、种子和初始化规则下，把训练预算固定为 20 epoch，检验：

1. 每个 arm 从 5 epoch 到 20 epoch 的 validation MRR 如何变化；
2. 完整模型相对 DSR、DSR+余弦、NCNC+上下文、固定融合+上下文、计数替代+上下文的 20 epoch 配对优势是否仍然存在；
3. 5 epoch 结论中哪些是预算依赖的，哪些在 20 epoch 下仍成立。

## 数据与协议

- 数据集：Cora、PubMed、CiteSeer；沿用既有 canonical publication train/validation/test 划分。
- **不生成新划分**，不读取 test 标签，不进行 test 评分。
- 种子：0–9，全部保留；种子是固定图上的优化重复，不是独立图样本。
- 训练预算：20 epoch，固定最终 checkpoint；不做 best-epoch 选择。
- 负采样（固定候选总体设计）：前 5 个 epoch 使用现有冻结的官方 5 epoch 负采样计划，必须逐位一致；epoch 6–20 从这 5 个 epoch 的负例并集中按固定 RNG 确定性重采样。这样每个候选都已经在冻结的 R-HSPE/GRAPH/PBD/router/语义特征缓存中，不新建特征缓存。
  - **这不是原生 20 epoch 重新采样**；它检验的是“同一冻结候选总体上的更长优化预算”。原生 20 epoch 需要重建全部结构/路由/语义特征缓存，当前服务器只剩约 5.6 GB 磁盘，不在本任务范围内。
  - 重采样种子：`20261017 + 1000 * dataset_index + seed`；有放回均匀抽取；所有负例仍来自冻结的非边候选池。
- 初始化：每个 arm 的初始完整模型哈希必须与对应冻结 5 epoch 参考一致；不一致则停止。
- 指标：MRR 为主，同时记录 CE、Hits@10、Hits@20、AUC、AP；全部在 validation 上。
- 评估点：epoch 5 与 epoch 20 各评估一次。epoch 5 评估前后保存/恢复 Python、NumPy、CPU/CUDA RNG 状态和模型参数，保证继续训练不受评估影响。
- epoch 5 的 validation 指标必须与冻结 5 epoch 参考在数值上一致（容差 1e-7）；否则 smoke test 失败。

## Arms

| 代码 | 含义 | 相对 NCNC 新增参数 |
|---|---|---:|
| B0 | NCNC | 0 |
| B3 | DSR | 308 |
| D_CONTEXT | 完整模型 = DSR + 邻域语义对比 | 341 |
| D_COS | DSR + 余弦语义头（匹配 33 参数） | 341 |
| N_CONTEXT | NCNC + 邻域语义对比（无结构模块） | 33 |
| FIXED_CONTEXT | 固定 1/3 R/G/P 融合 + 邻域语义对比 | 258 |
| COUNT_CONTEXT | 仅计数替代 R 分支 + 路由 + 邻域语义对比 | 341 |

共 7 arms × 3 数据集 × 10 种子 = **210 次训练**。

## 预声明统计

两个独立 family，各自 Holm 校正，不合并：

- Family A（预算效应）：每个数据集 × 每个 arm，ΔMRR = MRR20 − MRR5（同一 run 内配对），7×3 = 21 项。
- Family B（20 epoch 主对照）：每个数据集，完整模型20 − 对照20，对照为 B3、D_COS、N_CONTEXT、FIXED_CONTEXT、COUNT_CONTEXT，5×3 = 15 项。

每项报告：均值差、10 个种子的配对差值、胜数、10,000 次 paired bootstrap 95% 区间、精确双侧 sign-flip p、Holm p。非显著不解释为等价。

## 解释规则（预先写死）

- 若完整模型20 相对 D_COS20 在至少 2/3 数据集均值正向且胜数≥8/10，则“对比校正的特异性增益在更长预算下仍成立”；否则记为预算依赖。
- 若完整模型20 相对 B3 20 不再稳定正向，则 5 epoch 的 DSR→完整模型增益不能外推为收敛后的优势。
- 若所有 arm 从 5→20 都同向提升且相对排序不变，则 5 epoch 比较主要反映优化速度，而不是模型容量差异；论文必须明确写出。
- 本实验的 20 epoch 延长只改变优化预算，不改变候选总体（epoch 6–20 的负例来自冻结 5 epoch 负例池）。因此不能把它外推为“原生 20 epoch 重新采样”的结论；若要回答后者，需要重建全部特征缓存的独立任务。
- 无论结果方向，全部 210 条记录、所有种子、所有指标保留；不因不利结果删 arm、换公式、换种子或重跑 test。
- 本实验不替代已冻结的 5 epoch test 主结果；它只作为预算敏感性证据。任何新的 test 评分都需要单独授权。

## 停止条件

- 负采样前 5 epoch 不一致：停止。
- 初始化哈希不一致或 smoke test 的 epoch-5 指标不一致：停止并报告。
- 任一训练失败：停止，不自动重试不同配置；可修复实现错误后续跑。
- 磁盘剩余 < 2 GiB：停止。
- 总调度超过 3 小时：停止，保留已完成结果，后续人工决定是否续跑。
- 不读取 test；不生成新划分；不修改 I1/I2/I3 定义；不进行超参数搜索。

## 运行环境

- 服务器：`/home/ubuntu/DCDLP-main`，`mei_env`，Tesla V100 16GB。
- 输出：`/home/ubuntu/DCDLP-main/BUDGET20_20261017/`；checkpoint 留在服务器，汇总与逐种子指标取回本地。
