# 20 epoch test scoring：结果与论文含义

日期：2026-10-18。任务：`TEST20_20261018`。状态：**COMPLETE**，270/270，已授权的一次性 test 评分。

## 完成与审计

- 9 arms × 3 数据集 × 10 种子 = 270 个预声明 20 epoch checkpoint。
- 全部 270 个 test 结果：`test_accessed=True`、`test_scored=True`、`test_used_for_model_selection=False`。
- 270 个唯一 checkpoint；每个 checkpoint 的 SHA-256 与源训练结果一致。
- test positive/negative 哈希与原始正式 test 完全一致（3 个数据集各一套）。
- 使用既有 canonical test 候选；未生成新划分；未重训；未调参；未按 test 结果选择 checkpoint。
- 原始 5 epoch test 结果保持不变；本轮是第二次授权的 test 评分，属于 test reuse。

## 20 epoch test MRR

| 数据集 | 完整模型 | DSR | D_COS | N_CONTEXT | FIXED_CONTEXT | COUNT_CONTEXT | ROUTER_SHUFFLE_CONTEXT | GLOBAL_CAP_CONTEXT | NCNC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Cora | **0.815154** | 0.797309 | 0.801901 | 0.809449 | 0.813497 | 0.815383 | 0.811020 | 0.815153 | 0.761709 |
| PubMed | **0.941374** | 0.932277 | 0.934631 | 0.931447 | 0.940205 | 0.941045 | 0.940691 | 0.939141 | 0.919626 |
| CiteSeer | **0.912040** | 0.885248 | 0.901878 | 0.897992 | 0.903911 | 0.910855 | 0.912212 | 0.902262 | 0.870309 |

5 epoch 完整模型 test MRR：0.735255 / 0.901430 / 0.885437。20−5 epoch：**+0.079899 / +0.039944 / +0.026603**，均 10/10，Holm p=0.029297。

## 20 epoch 完整模型 − 对照（test MRR）

| 数据集 | vs DSR | vs D_COS | vs N_CONTEXT | vs FIXED | vs COUNT | vs ROUTER_SHUFFLE | vs GLOBAL_CAP |
|---|---:|---:|---:|---:|---:|---:|---:|
| Cora | +0.017844 (9/10; Holm 0.0547) | +0.013252 (10/10; 0.0410) | +0.005704 (8/10; 1.0) | +0.001656 (5/10; 1.0) | −0.000229 (4/10; 1.0) | +0.004134 (8/10; 0.734) | +0.000001 (5/10; 1.0) |
| PubMed | +0.009097 (10/10; 0.0410) | +0.006743 (10/10; 0.0410) | +0.009927 (10/10; 0.0410) | +0.001169 (8/10; 0.195) | +0.000329 (6/10; 1.0) | +0.000683 (9/10; 0.195) | +0.002233 (9/10; 0.0645) |
| CiteSeer | +0.026791 (10/10; 0.0410) | +0.010162 (10/10; 0.0410) | +0.014048 (10/10; 0.0410) | +0.008129 (9/10; 0.0547) | +0.001185 (6/10; 1.0) | −0.000172 (5/10; 1.0) | +0.009778 (9/10; 0.0547) |

## 关键结论

1. **20 epoch test 全面高于 5 epoch test。** 完整模型 +0.0799/+0.0399/+0.0266，均 10/10；5 epoch 是明显的短预算协议。
2. **I3 的 test 证据在 20 epoch 更强。** 完整模型对 D_COS 在三个数据集上均 10/10，Holm p=0.0410；5 epoch 时 CiteSeer 也为 10/10（Holm 0.035）。语义对比的特异性增益在 test 上跨预算成立。
3. **完整模型 20 epoch test 超过 LPFormer 100 epoch 参考。** 0.8152/0.9414/0.9120 vs 0.7531/0.9061/0.8523。预算（20 vs 100）、PPR、masking 与 CE 约定不同，不能写成 equal-compute 优势；但这是很强的外部参考比较。
4. **I1 仍未被证明必要。** COUNT_CONTEXT 与完整模型在 test 上基本相等（−0.0002/+0.0003/+0.0012，均不显著）。
5. **I2 仍应写成融合架构，而非已证实的路由机制。** 完整模型对 FIXED/CORA 不显著；对 ROUTER_SHUFFLE/GLOBAL_CAP 也没有稳定显著优势；Cora 上完整模型甚至略低于 COUNT/GLOBAL_CAP。
6. **完整模型对 DSR 的 test 增益在 20 epoch 仍正向，但 Cora 的 Holm p=0.0547，不算显著。** 系统级优势主要来自上下文模块，而不是路由。
7. **完整模型对 N_CONTEXT 在 PubMed/CiteSeer 显著（10/10, Holm 0.041），Cora 不显著。** 结构模块在长预算下对两个数据集有增量。

## 边界

- test 是原始正式 test 的复用，不是新盲测；所有 270 个预声明 checkpoint 一次评分，无结果选择。
- 20 epoch 负采样是 BUDGET20 的固定候选总体扩展，不是原生 20 epoch 重采样。
- 5 epoch test 表仍保留；两个预算分开报告。
- 种子是固定图上的优化重复，不是独立图样本。

## 文件

- `server_results/reports/RESULTS.json`、`ALL_PER_SEED_TEST_METRICS.csv`、`FINAL_REPORT.md`
- 270 个 `test/{dataset}/seed_{seed}/{arm}/result.json` 与 `scores.npz`
- 授权：`TEST_AUTHORIZATION_20EPOCH_20261018.md`
- 协议：`PROTOCOL.md`
