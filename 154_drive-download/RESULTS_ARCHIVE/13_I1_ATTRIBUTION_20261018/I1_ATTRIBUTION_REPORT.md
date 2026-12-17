# I1 rank/count attribution — 直接结论（validation-only）

日期：2026-10-18。任务：`I1_ATTRIBUTION_20261018`。
数据：BUDGET20 已有逐候选 validation scores；零训练、零 test、零新 split。
方向：`D_CONTEXT − COUNT_CONTEXT`；正值表示完整 R-HSPE token 编码更好。
本报告在服务器输出基础上增加了本地零训练复现与 zero-token 分层；总体数值与服务器输出一致（本地复现逐项相同）。

## 结论先行

**没有可复现的总体增量。** 完整 token 编码相对 count/coverage 替代，在 20 epoch 上的点估计为正但很小，三个数据集的置信区间都跨 0；在 5 epoch 上 PubMed/CiteSeer 的 query bootstrap CI 排除 0（描述性负结果）。所谓“完整 token 有增量”不能作为一般性 claim。

- 20 epoch：`+0.003163 / +0.000461 / +0.000054`（Cora/PubMed/CiteSeer），95% CI 全部包含 0；逐 query 正/负/平局为 `57/66/140`、`149/138/1929`、`27/27/173`。
- 5 epoch：`−0.002137 / −0.002953 / −0.009247`；Cora CI 跨 0，PubMed/CiteSeer 的 query bootstrap CI 排除 0（描述性负结果）；非平局 query 中 count 替代在三个数据集都多数更好（`43/49`、`271/300`、`24/42`）。
- 20 epoch 的正均值不是“普遍提升”：Cora 正 query 少于负 query（57 vs 66）但正向幅度更大（重尾）；PubMed 正 query 略多（149 vs 138）但均值仅 +0.00046；CiteSeer 完全持平（27 vs 27，均值 +0.00005）。
- 唯一清晰的异质性是 **Cora 的 T=0 / T>0 符号翻转**：T=0 时完整 token 的 query bootstrap CI 为负，T>0 时为正（描述性）；但该翻转在 PubMed/CiteSeer 不出现。T=0 时完整 token 分支的 pool 与 log1p(T)/log1p(S) 通道为零，count 分支的标准化 log1p 计数在零处通常非零，因此不能把它解释为“token 信息有害”。
- 在 T>0 的候选内部，rank 多样性/覆盖率与增量的单调关联消失。因此不能把 Cora 的 Q3/Q4 分箱解读为“rank 信息越多，增量越大”。

## 1. 总体结果

| Dataset | Budget | ΔMRR | 正/负/平局 query | query bootstrap 95% CI | 10 seed 均值 >0 |
|---|---:|---:|---:|---|---:|
| Cora | 5 | −0.002137 | 43/49/171 | [−0.006617, +0.002281] | 5/10 |
| Cora | 20 | +0.003163 | 57/66/140 | [−0.005450, +0.011534] | 6/10 |
| PubMed | 5 | −0.002953 | 271/300/1645 | [−0.005562, −0.000250] | 2/10 |
| PubMed | 20 | +0.000461 | 149/138/1929 | [−0.000741, +0.001659] | 7/10 |
| CiteSeer | 5 | −0.009247 | 24/42/161 | [−0.018014, −0.001343] | 1/10 |
| CiteSeer | 20 | +0.000054 | 27/27/173 | [−0.004895, +0.005062] | 5/10 |

BUDGET20 主报告的 seed 级配对结果一致：20 epoch 完整模型 − COUNT_CONTEXT 的 95% CI 为 `[−0.002768, +0.009054] / [−0.000796, +0.001939] / [−0.003659, +0.003870]`，Holm p 均为 1.0。两种区间（query bootstrap / seed 配对 bootstrap）都包含 0。

“正/负/平局 query”按 10 个 seed 的平均 delta 分类；平局表示 10-seed 平均为 0（可能是两个分支排序相同，也可能是正负抵消），数量很多。20 epoch 的 Cora 正 query 少于负 query 但正向幅度大（重尾）；PubMed 正 query 略多但均值极小；CiteSeer 持平。不能把 20 epoch 的正均值概括为“广泛提升”。5 epoch 的非平局 query 中 count 替代在三个数据集都多数更好。

## 2. 零 token 分层（探索性，Cora-only 信号）

`T=0` 表示候选的正例端点没有可枚举的 incident-hyperedge-pair token；在这些数据中此时 `S=0`，rank 描述量也为 0。这是一个结构性边界，不是随机四分位。

| Dataset | T=0 n (%) | T=0 ΔMRR [95% CI] | T>0 n | T>0 ΔMRR [95% CI] | T>0 正 query 数 | T>0 seed 均值 >0 |
|---|---:|---:|---:|---:|---:|---:|
| Cora | 77 (29.3%) | **−0.030527** [−0.048570, −0.012921] | 186 | **+0.017110** [+0.008360, +0.026347] | 40/186 | 9/10 |
| PubMed | 712 (32.1%) | −0.000081 [−0.002506, +0.002382] | 1504 | +0.000718 [−0.000623, +0.002060] | 62/1504 | 6/10 |
| CiteSeer | 96 (42.3%) | −0.001522 [−0.012565, +0.009579] | 131 | +0.001209 [−0.001781, +0.004453] | 7/131 | 5/10 |

Cora 的 T>0 增益是重尾的：median = 0，40/186 个 query 为正，但 10% trimmed mean 仍为 +0.008027，且 9/10 个 seed 的组均值为正。Cora 的 T=0 负效应也较稳：median −0.016667，10% trimmed mean −0.026264，8/10 个 seed 的组均值为负。

解释边界：

- T=0 时完整 token 分支的 mean/max pool 与 `log1p(T)`/`log1p(S)` 通道都为零；`COUNT_CONTEXT` 的输入是**训练集标准化的 `log1p(T), log1p(S)`**，在 T=S=0 时通常为 `−mean/std`，不是零。因此两个分支在 T=0 时看到的不是同一组零特征；T=0 的负效应可能部分来自 count 替代的标准化零基线，而不仅是学习偏置。不能把它解释为“token 信息本身有害”。
- 该符号翻转只在 Cora 出现；PubMed/CiteSeer 的 T=0 与 T>0 区间都跨 0。不能把它推广为一般机制。
- T=0 / T>0 是事后分层，不是预注册子组；Cora-only 使其只能作为诊断线索。

## 3. Rank 多样性关联（探索性）

对 20 epoch 的逐 query 平均 delta 做 Spearman 相关；`p_holm` 是在 3 数据集 × 5 特征 = 15 个检验上的 Holm 校正。`T>0` 列只在有 token 的候选内部计算。

| Dataset | Feature | rho（全部） | p_holm（15） | rho（T>0） | p（T>0） |
|---|---|---:|---:|---:|---:|
| Cora | T | 0.221 | 0.0048 | −0.133 | 0.070 |
| Cora | rank_unique_frac | 0.297 | 0.0030 | 0.057 | 0.434 |
| PubMed | T | 0.089 | 0.0030 | −0.025 | 0.321 |
| PubMed | rank_unique_frac | 0.092 | 0.0030 | −0.022 | 0.391 |
| CiteSeer | T | 0.081 | 1.0 | 0.089 | 0.325 |
| CiteSeer | rank_unique_frac | 0.044 | 1.0 | −0.027 | 0.754 |

关键点：全样本上的“显著”关联主要来自 T=0 与 T>0 的对比；一旦只看 T>0 的候选，相关性消失（Cora 的 rho 从 0.30 降到 0.06，PubMed 从 0.09 降到 −0.02）。因此**没有证据支持“rank 多样性越高，完整 token 的增量越大”这一单调机制**。Cora 全样本的 rho 显著，只说明零 token 组与非零 token 组的差异，不是 rank 编码的剂量反应。

## 4. 四分位分箱（事后描述）

以 T 的四分位为例（完整 120 行见 `I1_ATTRIBUTION_BINS.csv`）：

| Dataset | Q1 | Q2 | Q3 | Q4 |
|---|---:|---:|---:|---:|
| Cora | −0.029336 | +0.010788 | +0.024637 | +0.006615 |
| PubMed | −0.000701 | +0.004923 | −0.001384 | −0.000993 |
| CiteSeer | −0.008396 | +0.008026 | −0.000877 | +0.001488 |

- T=0 的候选数为 77/712/96；由于 T=0 是大量并列值，四分位把零组拆到 Q1 和 Q2：Q1 只有 66/554/57 个（全是零），Q2 是零与非零的混合。因此 Q1/Q2 的对比不是干净的零/非零对比，进一步说明不应把四分位当作剂量反应。`T`、`S`、`rank_unique_frac` 的 Q1 行是**同一组 66/554/57 个 T=0 query**，不是三份独立证据。
- Cora 只有 Q3 的 CI 明确排除 0（[+0.011111, +0.039774]）；Q2、Q4 的 CI 都跨 0，Q1 显著为负。PubMed 只有 Q2 明确为正（[+0.002131, +0.007888]），Q3/Q4 不为正。CiteSeer 没有 20 epoch 分箱的 CI 排除 0。
- 20 epoch 共 60 个分箱检验，未做多重比较校正；这些是事后描述，不能当作确认性证据。Q3 的 Cora 正效应与 T>0 的组效应一致，但不能单独支撑“rank 多样性”解释。

## 5. Claim 决策

1. **不要写“完整 token 编码提升 MRR”或“I1 是必要的”。** 总体增量为零（20 epoch）或为负（5 epoch，PubMed/CiteSeer），不能支持性能必要性。
2. **保留 V4.5 现有的负面表述**：count replacement 与完整模型在 20 epoch 观察均值接近，所有 paired Holm p = 1.0；5 epoch count replacement 在三个数据集均值更高。这与本 attribution 一致。
3. **I1 的定位应改为“rank-aware 表示/分析贡献 + 条件性诊断”**：Cora 上存在 T=0/T>0 的符号翻转，T>0 候选有重尾增益；但 PubMed/CiteSeer 没有，且 T>0 内部没有 rank 多样性剂量反应。不能把它写成跨数据集稳定的性能模块。
4. **如果必须保留一个正向 I1 claim**，需要新的、预注册的实验（例如只针对 T>0 或高 rank 多样性候选、或改变监督目标），而不是继续挖掘这批评分；且任何新 test 都需要单独、有限的授权。
5. 当前最强的正向证据仍是 I3（neighborhood context contrast）与 20 epoch 预算效应；I2 的路由特异性优势也未建立。I1 不应被列为“已证实的性能创新”。

## 6. 边界

- Validation only；没有读取 test，没有训练，没有新 split。
- 20 epoch 负例是固定候选总体扩展（前 5 epoch 冻结，epoch 6–20 从冻结负例池重采样），不是原生 20 epoch 重新采样。
- Query bootstrap 把 query 当作独立单位；它们共享 20 个负例，区间是描述性的。Seed 是固定图上的优化重复，不是独立图样本。
- `COUNT_CONTEXT` 是 75 参数 count MLP，与 R-HSPE 的有效函数类不同；full−count 的零差异不能证明图中不存在可用的 token-level 信息。
- T=0/T>0 分层和 rank 相关分析都是事后探索；Cora-only 的符号翻转需要独立复现才能升级为机制 claim。
- `T = diff(offsets)`，`S = support`；`rank_std`/`rank_unique_frac` 基于 `valid_features.npz` 中 `tokens_rank[:,0]`（rank 坐标），它们是该坐标的描述量，不是完整 6 维 token 的多样性。
- 本报告不修改 V4.5，也不把任何结果写回正式 test 表。

## 附录：完整分箱

`I1_ATTRIBUTION_BINS.csv` 包含 3 数据集 × 2 budget × 5 特征 × 4 分位 = 120 行，字段为 `dataset,budget,feature,quartile,n,mean,wins,ci_low,ci_high`。`I1_ATTRIBUTION_RESULTS.json` 包含服务器原始总体/分箱/per-seed 结果；`I1_ATTRIBUTION_EXTRA.json` 包含本地复现、zero-token 分层和 rank 相关分析。
