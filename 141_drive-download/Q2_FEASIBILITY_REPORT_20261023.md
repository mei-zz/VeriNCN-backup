# Q2 可行性审计报告（2026-10-23）

## 1. 多 agent 讨论

- **Q2 架构 agent**：推荐 D1 HNS——可学习集合打分 + 删除策略；真超边的删除响应应大于假超边；对照 HPRA/CAT-Walk/NHP/Hyper-SAGNN + 同容量 DeepSets；2–3 周 kill pilot。
- **Q2 审稿 agent**：当前 L3-RSF 只够 Q3；Q2 必须换任务/换模型。唯一推荐可学习原生超边（5 个 ScHoLP、强 baseline、test、8 周）。
- **实验 agent**：A（可学习原生超边）优先级最高；2 天 pilot：email-Eu + Enron，2-hop 硬负例，HPRA/CN/PAIR/SetEnc-BCE；gate 为 k≥4 超 HPRA ≥0.01。
- **文献 agent**：CASH（TKDE 2025）、S3Hyper/HyperNoRA（AAAI 2026）已占“上下文+自监督超边”；硬负采样 HNS（TNSE 2025）已存在。删除响应作为超边信号尚无直接前作，但单独做易被视为特征工程；推荐 **DC-TTA 删除一致性测试时自适应**（超边 TTA 空位）。

## 2. D1 学习模型 pilot（已跑）

数据：ScHoLP email-Eu/Enron，时间 70/15/15，member-replacement，2-hop 硬负例，20 neg；模型：可学习节点嵌入 + DeepSets 集合打分 + 删除必要性 `max_i(f(e)-f(e\i))` + listwise/BCE；同容量 SetEnc-BCE 为对照。

### email-Eu（val 30,407 queries）

| Method | all MRR | k4p MRR |
|---|---:|---:|
| HPRA | **0.8538** | **0.9129** |
| CN | 0.5925 | 0.7986 |
| PAIR (spectral) | 0.6888 | 0.8224 |
| HNS learned, epoch 20 | 0.7414 | — |
| HNS learned, epoch 5/10/15 | 0.651/0.709/0.729 | — |

- HNS 的 `λ` 从 +0.43 学到 **−0.34**：删除响应与“真超边”呈负相关，说明原始删除响应更多是 hub/度伪影，而不是必要性信号。
- 即使按趋势外推，150 epoch 也远低于 HPRA 0.854；gate（≥HPRA+0.01）不可能通过。**按 kill rule 停止。**

### Enron（val 1,535 queries）

| Method | all MRR | k4p MRR |
|---|---:|---:|
| HPRA | 0.6368 | 0.6854 |
| HPRA degree-normalized (α=.5) | **0.6484** | **0.7359** |
| HPRA null-z | 0.5027 | 0.5475 |
| HPRA min | 0.5923 | 0.4029 |
| HPRA mean/std | 0.6011 | 0.5882 |

- **degree normalization** 在 Enron 有 +0.012 all / +0.050 k4p，但在 email-Eu 仅 +0.002 all / +0.002 k4p（基本持平）。
- null-z/min/meanstd 校准全部显著变差；degree-preserving null 不能解释 HPRA 的偏差。
- DC-TTA 的“degree-preserving null 校准”底座不成立；没有证据支持在 HPRA 上做 TTA 能稳定增益。

## 3. 结论

1. **当前 2 天 Q2 pilot 失败**：learned set encoder 远低于 HPRA；删除必要性 λ 反号；null/deletion 校准不稳。
2. **HPRA 在 ScHoLP member-replacement 上是极强基线**（email-Eu k4p 0.913；Enron k4p 0.685）。要 Q2，必须有 **强学习基线（CASH/CAT-Walk/S3Hyper）** 和更长训练/自监督，而不是 2 天小模型。
3. **文献已占**：CASH/S3Hyper/HyperNoRA 的上下文+自监督超边、HNS 硬负采样；我们的 deletion necessity 需要放进 **学习+自监督+TTA** 的闭环，才有 Q2 新意。
4. **Q2 不是当前证据能硬推的**；硬写会被审稿人用 HPRA/CASH/CAT-Walk 直接拒。

## 4. 下一步选项

### A. 先投 Q3（推荐，证据已闭环）
- L3-RSF 受控分析：CiteSeer/Cora 10 seeds MRR/AP 正；PubMed 饱和边界；collab 负向；全局 shuffle/支持分层；旧 33p L3 的 5/20 test 作主表。
- 周期：2–3 周写作；风险低；Q3 可投 Applied Intelligence/PRL。

### B. Q2 项目（6–8 周，需新模型/新基线）
- 复现 CASH（TKDE 2025）与 CAT-Walk（NeurIPS 2023）在 5 个 ScHoLP 数据集上的 temporal hyperedge 协议。
- 新方法：**Necessity-Aware Set Encoder with Deletion Self-Supervision**：学习集合编码 + 删除策略 + 超边级自监督对比 + 度保持校验；目标是 k≥3 超过 HPRA/CASH ≥0.01 MRR，且有 test。
- 需要 5 个数据集、5 seeds、CASH/CAT-Walk/NHP/Hyper-SAGNN、test 冻结；P100 约 100–150h。
- 风险：CASH/S3Hyper 已占大部分新意；需要明确的机制差异（必要性/删除策略）和强 baseline。

### C. Q2 项目（4 周，时序 TGB）
- DyGFormer/TGN/EdgeBank on tgbl-wiki/coin; 新时序机制；赛道拥挤、显存/实现风险高。
- 不推荐优先于 B。

## 5. 服务器与产物

- HNS/calibration 代码与结果在 `/home/ubuntu2/DCDLP_RESP/Q2_HNS/`；ScHoLP 数据在 `Q2_CATWALK/HG_Data/`。
- CATWalk 预训练代码/数据已上传；P100 16GB 上默认 batch 64 OOM，需降 batch/只评估。
- 所有新数字为 validation/公开数据划分；未打开 citation/collab test。
- 相关文件：
  - `experiments/Q3_FINAL_REPORT_20261022.md`
  - `experiments/Q2_20261023/A_HYPER/hyper_hns_pilot.py`
  - `experiments/Q2_20261023/A_HYPER/hyper_calib.py`
  - `experiments/Q2_20261023/baselines/CATWalk-main/`
