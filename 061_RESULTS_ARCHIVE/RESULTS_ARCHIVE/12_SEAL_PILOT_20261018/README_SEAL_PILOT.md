# SEAL-style pilot (non-official recipe, validation only)

**状态标签（固定）**：`SEAL-style pilot (non-official recipe, validation only)`
**中文标签**：SEAL 风格 pilot（非官方配方，仅验证集）

## 结论先行

- 本记录是**工程记录 / 附录级探索性 pilot**，不是官方 SEAL baseline。
- **不支持 SEAL 性能结论**（does not support any SEAL performance conclusion）：
  不得用本 pilot 的数值声称“SEAL 弱于/强于本方法”，也不得把它放入主文外部基线表。
- 30/30 个 run 已完成并全部保留；validation only，`test_accessed=false`，没有新 split，没有 test 评分。
- 当前决定：**暂不重跑 SEAL**。若未来目标期刊明确要求 SEAL 作为外部基线，应先按 `PILOT_ANALYSIS_ZH.md` 的 gate 协议运行 official-config 20-epoch diagnostic，并另行授权；不要直接用本 pilot 的 20-epoch 数值替代官方配方。

## 这是什么

- 3 个数据集（Cora/PubMed/CiteSeer）× 10 seeds × 20 epochs，dynamic enclosing subgraphs，target edge removed，无 cache。
- SEALGCN：2-hop、DRNL、hidden 32、3 layers、dropout 0.5、edge pooling、Adam lr 1e-3、batch 32、fixed final checkpoint。
- 训练正例为 canonical training edges 的双向；训练负例复用 BUDGET20 的 20-epoch fixed-candidate-pool schedules（每 epoch 2×train 对，即 4×train pairs/epoch）。
- 验证候选为 canonical `valid_pos`/`valid_neg`（1:20），与主实验同一 validation 候选；无 test。
- 源码来自 vendored BUDDY/SEAL 组件；Python 3.11 `random.sample(set)` shim 与 `max_z=get_max_label(...)+1` 修复已记录在 `PROTOCOL.md` / `SOURCE_FREEZE.json`。

## Pilot 数值（仅验证集，描述性）

| Dataset | MRR@20 (mean ± SD) | CE | Hits@10 | Hits@20 | AUC | AP |
|---|---:|---:|---:|---:|---:|---:|
| Cora | 0.718989 ± 0.006824 | 0.214199 | 0.873764 | 0.979087 | 0.864601 | 0.643320 |
| PubMed | 0.886676 ± 0.002932 | 0.182535 | 0.997924 | 1.000000 | 0.979413 | 0.805179 |
| CiteSeer | 0.658587 ± 0.007895 | 0.285769 | 0.810132 | 0.973128 | 0.812355 | 0.601768 |

这些数值是在**非官方配方**下得到的；Cora/CiteSeer 从 epoch 5 到 20 的 validation MRR 下降、CiteSeer CE 上升，属于该 pilot 配方下的过拟合/优化器不匹配诊断，不是 SEAL 的固有性能。

## 为什么不能作为官方 SEAL 结论

| 项目 | 本 pilot | 官方/SEAL-derived 配方 |
|---|---|---|
| lr | 1e-3 | 1e-4 |
| epochs | 20 | 100 |
| max_dist | 10 | 4（BUDDY runner 默认）/需固定 SEAL 配方 |
| max_nodes_per_hop | 100 | None（BUDDY runner 默认） |
| max_z | 34 | 1000（runner 默认；标签在 34 内有效） |
| 正例方向 | 双向 | vendored official loader 的单向 |
| 负例 | 2×train/epoch，20 个 schedule | 1:1 采样一次 / official num_negs |
| checkpoint | 固定 epoch 20 | best-validation / 固定 checkpoint |
| split/eval | host canonical split，MRR@20 | official SEAL_OGB LCC + RandomLinkSplit，Hits@100 |
| test | 无 | official test；新 test 需单独、有限授权 |

BUDDY runner 的默认值不等于 SEAL 论文配方。若要把 SEAL 写进主表，必须固定 SEAL_OGB commit/config，并明确使用 host protocol（1:20/MRR）还是 official OGB protocol（Hits@100）；两者不可混排。

## 允许用途

1. 工程/复现记录：Py3.11 + Torch2.8 兼容、DRNL label bound、target masking、dynamic subgraph extraction、30/30 完成、参数/GPU/时间画像。
2. 附录中的 exploratory local-subgraph control；必须同时标注 non-official recipe / validation only。
3. 未来 official-config SEAL run 的预检与资源估计依据。
4. 证明 pipeline 不是随机 scorer 的功能性 sanity check（pilot 高于 CN/AA/RA；见 `PILOT_ANALYSIS_ZH.md`）。

## 禁止用途

- 不得放入主文外部基线表（Table 4/9/Figure 3）或与 BUDDY/LPFormer 100-epoch 结果作 equal-compute 比较。
- 不得据此写“SEAL 性能弱”“SEAL 不如本方法”等性能结论。
- 不得把 pilot 的 validation MRR 与主实验 20-epoch test MRR 直接比较。
- 不得在本记录基础上自动重跑或新增 test；重跑需用户明确授权并冻结新协议。

## 文件

| 文件 | 内容 |
|---|---|
| `PILOT_ANALYSIS_ZH.md` | 完整 pilot 分析、5/20 对比、配置差异、三 agent 审计综合、决策树 |
| `PROTOCOL.md` | 冻结的 pilot 协议、资源预检、停止条件 |
| `LAUNCH_RECORD.md` | 服务器启动、24-worker、GPU/磁盘/时间记录 |
| `SOURCE_FREEZE.json` | 源码哈希与 vendored commit |
| `reports/RESULTS.json` | 30 个 per-seed 六指标记录 |
| `reports/SEAL_VALIDATION_PER_SEED.csv` | per-seed 表格 |
| `reports/FINAL_REPORT.md` | 汇总表与对 BUDGET20 的描述性差值 |
| `code/seal_baseline.py` | SEAL 训练/评估实现 |
| `code/controller.py` | 30-run 控制器 |
| `code/server.py` | 远端启动/取回脚本 |
| `MANIFEST.json` | 文件 SHA256、来源、标签与使用边界 |

## 来源

- 本地任务：`E:/我的资料库/Documents/Downloads/DCDLP-main/PAPER_SEAL_BASELINE_20261018/`
- 服务器任务：`/home/ubuntu/DCDLP-main/PAPER_SEAL_BASELINE_20261018/`（checkpoint 未复制到本地）
- 汇总归档：`E:/Z/后续实验结果_20261018/12_SEAL_PILOT_20261018/`
- 原始冻结归档 `E:/Z/论文与实验完整总结_20261017` 与 V4.5 工作稿均未修改。
