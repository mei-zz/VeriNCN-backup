# I1 rank/count attribution（2026-10-18，validation-only）

## 一句话结论

**完整 R-HSPE token 编码相对 count/coverage 替代，没有可复现的总体增量。** 20 epoch 点估计为正但三个数据集 95% CI 全部跨 0；5 epoch 在 PubMed/CiteSeer 的 query bootstrap CI 排除 0（描述性负结果）。I1 不能写成“已证实的性能必要性”。

## 关键数字

| Dataset | 20 ep ΔMRR | 20 ep 正/负/平局 | 5 ep ΔMRR | 5 ep 正/负/平局 |
|---|---:|---:|---:|---:|
| Cora | +0.003163 | 57/66/140 | −0.002137 | 43/49/171 |
| PubMed | +0.000461 | 149/138/1929 | −0.002953 | 271/300/1645 |
| CiteSeer | +0.000054 | 27/27/173 | −0.009247 | 24/42/161 |

- 20 epoch 的 BUDGET20 seed 配对 95% CI：`[−0.002768, +0.009054] / [−0.000796, +0.001939] / [−0.003659, +0.003870]`，Holm p 均为 1.0。
- 5 epoch 的 PubMed/CiteSeer query bootstrap CI 排除 0（描述性负结果）；Cora 跨 0。
- 平局表示 10-seed 平均为 0（排序相同或正负抵消），数量很多。20 epoch：Cora 正 query 少于负 query 但正向幅度大（重尾）；PubMed 正 query 略多但均值极小；CiteSeer 持平。5 epoch 非平局 query 中 count 替代在三个数据集都多数更好。

## 唯一清晰的异质性：Cora 的 T=0 / T>0 符号翻转

| Cora 子组 | n | ΔMRR | 95% CI | 说明 |
|---|---:|---:|---|---|
| T=0 | 77 (29.3%) | −0.030527 | [−0.048570, −0.012921] | median −0.0167；8/10 seed 组均值为负 |
| T>0 | 186 | +0.017110 | [+0.008360, +0.026347] | median 0；10% trimmed +0.0080；9/10 seed 组均值为正 |

- 这是 Cora-only；PubMed/CiteSeer 的 T=0 与 T>0 区间都跨 0。
- T=0 时完整 token 分支的 pool 与 log1p(T)/log1p(S) 通道为零；COUNT_CONTEXT 的标准化 log1p 计数在零处通常非零。因此负效应可能部分来自标准化零基线/学习偏置，不能解释为“token 信息有害”。
- T>0 内部没有 rank 多样性剂量反应：Cora 的 rho 从全样本 0.30 降到 T>0 的 0.06；PubMed 从 0.09 降到 −0.02。不能把四分位 Q3/Q4 解释为“rank 信息越多越好”。

## Claim 决策

- 不写“完整 token 提升 MRR”或“I1 必要”。
- 保留 V4.5 现有负面表述（count replacement 20 epoch 观察均值接近、Holm p=1.0；5 epoch count 三个数据集均值更高）。
- I1 定位为 rank-aware 表示/分析贡献，加一个 Cora-specific 条件性诊断；不是跨数据集稳定的性能模块。
- 若必须有正向 I1 claim，需要新的、预注册的实验（T>0 / 高 rank 多样性子组或改监督目标），不能继续挖掘这批评分；新 test 需单独有限授权。
- 当前最强正向证据仍是 I3 与 20 epoch 预算效应；I2 路由特异性优势也未建立。

## 文件

| 文件 | 内容 |
|---|---|
| `I1_ATTRIBUTION_REPORT.md` | 完整报告：总体、zero-token 分层、rank 相关、分箱、claim 决策、边界 |
| `I1_ATTRIBUTION_RESULTS.json` | 服务器原始输出：6 个总体、120 个分箱、per-seed |
| `I1_ATTRIBUTION_BINS.csv` | 120 行分箱表 |
| `I1_ATTRIBUTION_EXTRA.json` | 本地零训练复现 + zero-token 分层 + rank 相关；`reproduction_matches_server=true` |
| `i1_attribution.py` | 服务器零训练脚本（服务器路径） |
| `i1_attribution_extra.py` | 本地复现/扩展脚本（复用归档分数与 fixtures） |
| `run.log` | 服务器运行日志 |

## 边界

- Validation only；`test_accessed=false`；`training_runs=0`；无新 split。
- 20 epoch 负例是固定候选总体扩展，不是原生 20 epoch 重采样。
- Query bootstrap 把 query 当独立单位；它们共享 20 个负例，区间是描述性的；seed 是固定图上的优化重复。
- `COUNT_CONTEXT` 是不同函数类；零差异不证明图中不存在可用的 token-level 信息。
- 本记录不修改 V4.5，也不把结果写回正式 test 表。
