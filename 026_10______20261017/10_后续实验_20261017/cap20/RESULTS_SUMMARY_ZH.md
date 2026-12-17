# CAP20 容量匹配路由对照：结果与论文含义

日期：2026-10-17。任务：`CAP20_20261017`。状态：**COMPLETE**，validation-only，test 未读取。

## 完成与审计

- 60/60 次训练：2 arms × 3 数据集 × 10 种子。
- 每个 run 在 epoch 5 和 20 各评估一次；60 个唯一 checkpoint；60 个 `result.json`。
- 所有 run 的初始哈希、20 epoch schedule 前 5 epoch、前 5 epoch trace 均通过。
- ROUTER_SHUFFLE_CONTEXT 的 epoch 5 validation 与 08 的 ROUTER_SHUFFLE 参考完全一致；GLOBAL_CAP_CONTEXT 按协议只要求初始化/schedule/trace，不要求 epoch 5 validation 与 D_CONTEXT 一致。
- `test_accessed=False`、`test_scored=False`、无新划分。

## ROUTER_SHUFFLE_CONTEXT 的 5→20 epoch

| 数据集 | MRR5 | MRR20 | Δ | 胜数 | Holm p |
|---|---:|---:|---:|---:|---:|
| Cora | 0.734479 | 0.818949 | +0.084470 | 10/10 | 0.005859 |
| PubMed | 0.906601 | 0.943079 | +0.036478 | 10/10 | 0.005859 |
| CiteSeer | 0.888140 | 0.915354 | +0.027213 | 10/10 | 0.005859 |

## 20 epoch 完整模型 − 容量匹配对照

| 数据集 | vs ROUTER_SHUFFLE_CONTEXT (341 params) | vs GLOBAL_CAP_CONTEXT (341 params) |
|---|---:|---:|
| Cora | +0.003251 (7/10; Holm 0.102) | +0.003700 (7/10; Holm 0.223) |
| PubMed | +0.001062 (7/10; Holm 0.199) | +0.002563 (8/10; Holm 0.059) |
| CiteSeer | +0.002442 (6/10; Holm 0.223) | +0.008103 (9/10; Holm 0.059) |

## 结论

1. **等容量下没有稳定的路由特异性优势。** 完整模型相对 router-shuffle 和零上下文 global-fusion 的差异都很小，6 项 Holm p 全部 > 0.05。
2. **DSR 应继续写成具体融合架构，而不是已证实的候选路由机制。** 之前的 FIXED_CONTEXT 只有 258 参数，存在容量差异；现在两个 341 参数对照也没有显著优势，I2 的机制主张进一步收窄。
3. **ROUTER_SHUFFLE_CONTEXT 本身也从 5→20 epoch 大幅提升**（+0.0845/+0.0365/+0.0272，均 10/10），再次说明 5 epoch 预算远未收敛。
4. **这不否定完整模型的系统级表现**：完整模型仍高于 DSR、D_COS，且在 NCNC/DSR 之上有稳定的系统增益；只是路由组件本身不能被写成已证实的增益原因。
5. 结果是 validation-only，固定候选总体；不能替代 5 epoch test 主表，也不能与 test 数值混排。

## 文件

- 协议：`PROTOCOL.md`
- 逐种子指标：`server_results/reports/ALL_PER_SEED_METRICS.csv`
- 全部配对统计：`server_results/reports/RESULTS.json`
- 人类可读报告：`server_results/reports/FINAL_REPORT.md`
- 逐 run 结果与 epoch-5/20 NPZ：`server_results/training/{dataset}/seed_{seed}/{arm}/`
