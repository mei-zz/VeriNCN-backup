# 证据快照（2026-10-21）

> 数字均来自已有归档；本文件只做摘要，不新增实验。所有 test 数字都属于**旧 33 参数 L3 模型**，不是 RESP_SET；详见文末 test gap。

---

## 1. 论文主表：旧 L3 模型的 formal test（历史）

### 5-epoch formal test（10 seeds，canonical 1:20）

| Arm | Cora | PubMed | CiteSeer |
|---|---:|---:|---:|
| Complete (old L3) | 0.735255 | 0.901430 | 0.885437 |
| vs DSR | +0.046160 (10/10) | +0.032202 (10/10) | +0.052503 (10/10) |
| vs D_COS | +0.010823 (9/10) | +0.010959 (10/10) | +0.018167 (10/10) |
| Holm (18 tests) | 0.035156 | 0.035156 | 0.035156 |

### 20-epoch authorized reused test（10 seeds）

| Arm | Cora | PubMed | CiteSeer |
|---|---:|---:|---:|
| Complete (old L3) | 0.815154 | 0.941374 | 0.912040 |
| 20−5 | +0.079899 | +0.039944 | +0.026603 |
| vs DSR | +0.017844 (9/10; Holm 0.0547) | +0.009097 (10/10; 0.0410) | +0.026791 (10/10; 0.0410) |
| vs D_COS | +0.013252 (10/10; 0.0410) | +0.006743 (10/10; 0.0410) | +0.010162 (10/10; 0.0410) |
| vs count | −0.000229 (n.s.) | +0.000329 (n.s.) | +0.001185 (n.s.) |
| vs fixed | +0.001656 (5/10) | +0.001169 (8/10) | +0.008129 (9/10) |
| vs router shuffle | +0.004134 (8/10) | +0.000683 (9/10) | −0.000172 (5/10) |
| vs global cap | +0.000001 (5/10) | +0.002233 (9/10) | +0.009778 (9/10) |

**边界：** 20-epoch negatives 是 fixed-candidate-pool extension；test 是 reuse，不是 fresh blind holdout。5/20 不能混排。

---

## 2. L1 / R-HSPE 证据（架构组件）

- 20-epoch full−count：**+0.003163 / +0.000461 / +0.000054**；全部 CI 跨 0；BUDGET20 paired Holm 1.0。
- 5-epoch full−count：**−0.002137 / −0.002953 / −0.009247**；PubMed/CiteSeer query bootstrap CI 排除 0；非平局 query 中 count 多数更好。
- Cora T=0（n=77）**−0.0305**；T>0（n=186）**+0.0171**；Cora-only；T>0 内部 rank 多样性无剂量反应。
- 结论：**没有总体性能增量**；只能作为 representation/analysis 或 architecture component。

---

## 3. L2 / DSR 证据（架构组件）

- DSR_JOINT − FIXED：Cora **−0.001835**（4/10，n.s.）；PubMed **+0.007920**（10/10，Holm 0.0352）；CiteSeer **+0.031251**（10/10，Holm 0.0352）。
- CAP20：full−router shuffle +0.003251/+0.001062/+0.002442（n.s.）；full−global cap +0.003700/+0.002563/+0.008103（n.s.）。
- Link-MoE router swap（validation，10 seeds）：
  - 10× negative-loss gate 塌缩、低于 DSR；
  - balanced Link-MoE-style gate：Cora **+0.030895** vs DSR（10/10）、PubMed **+0.004242**（9/10）、CiteSeer −0.000469（n.s.）。
- 结论：**没有独特 routing 优势**；DSR 只能写成具体 joint residual-fusion 架构，必须披露 Link-MoE。

---

## 4. L3 / RESP_SET 证据（主方法）

### CiteSeer fixed-100（3 seeds，20 negatives/query，validation）

| Arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| M0 | 0.909283 | 0.842339 | 0.983027 | 0.194581 |
| RAW_SET | 0.915333 | 0.836119 | 0.981398 | 0.165797 |
| **RESP_SET** | **0.915825** | **0.841449** | **0.983628** | **0.161032** |
| Old L3 | 0.914547 | 0.859740 | — | — |

- RESP_SET − M0：MRR **+0.006542**（3/3）、AUC **+0.000602**（3/3）、CE **−0.033550**（3/3）；AP −0.000890（1/3）。
- RESP_SET − RAW_SET：AUC **+0.002230**（3/3）、tail +0.001237（2/3）；AP +0.005329（2/3）、tail −0.002030；MRR +0.000492（1/3）、tail −0.004798；CE −0.004765（1/3）、tail +0.004897。
- RESP_SET − Old L3：MRR +0.001278（2/3）；old L3 AP 更高；SET AUC +0.001984。

**解读：** 组件层面 vs M0 有 MRR/AUC/CE 3/3 正信号；响应输入的特异收益主要是 **AUC**，不是稳定 MRR。旧 L3 不是硬门槛；RESP_SET 是更丰富的替代，不是全面升级。

### 三份独立评审

- `AUDITED_METHOD_SLOT_ADOPTABLE_WITH_BOUNDARIES`
- method definition ready；L3 method slot **CAN_ADOPT_WITH_BOUNDED_CLAIMS**
- component evidence：**LOCAL_CITESEER_AUC_AND_HOST_COMPONENT_SIGNALS**
- novelty：**CONCRETE_OPERATIONAL_DISTINCTION_FULL_NEAREST_PRIOR_REVIEW_INCOMPLETE**
- cross-network generalization：**NOT_YET_ESTABLISHED**
- submission evidence ready：**false**
- old L3 hard gate：**false**

---

## 5. 当前 collab 验证（快照时）

- 任务：`L3_RESP_SET_COLLAB100_20261021`；official ogbl-collab train/validation；test 未打开。
- M0 / RESP_SET / RAW_SET；3 seeds × 100 epochs = 9 fits；primary Hits@50（100k negatives）。
- 快照：M0 seed0 epoch 73/100；RESP_SET seed0 epoch 48/100；`STATUS.json` completed 0/9（parallel worker 未计数）。
- 预计仍需约 6–9 小时；live status 看服务器 `results/*/progress.json`。
- 结果出来后按 A/B/C 决策树确定 L3 claim scope。

---

## 6. 外部基线（历史，旧 L3 模型）

- BUDDY20 test：0.835791 / 0.908982 / 0.878824（Cora 高于旧 complete 20）。
- BUDDY100：0.819520 / 0.893747 / 0.876624。
- LPFormer100：0.753097 / 0.906113 / 0.852296（预算/PPR/CE 不同，非 equal-compute）。
- CN/AA/RA test：Cora 0.468820/0.481154/0.480205；PubMed 0.344143/0.345482/0.345369；CiteSeer 0.401002/0.402467/0.402467。
- SEAL pilot：0.718989/0.886676/0.658587；non-official、validation-only；不支持 SEAL 性能结论。

---

## 7. Test evidence gap（关键）

- 5/20 test 表验证的是**旧 33 参数 L3**。
- RESP_SET 目前只有 CiteSeer + collab **validation**；**没有 RESP_SET test**。
- 不能把旧 test 数字写成 RESP_SET 的 test；collab validation 不是 test。
- 写论文前必须选择 T1/T2/T3：
  - T1：旧 L3 test-validated 主模型 + RESP_SET validation 增强（最快）。
  - T2：RESP_SET 最终模型，重新 end-to-end 训练 + 新 bounded test（最一致）。
  - T3：L3-centric validation paper（风险最高）。

---

## 8. 通用统计/边界

- 10 seeds 是优化重复，不是独立图样本；3 seeds 的 RESP_SET 证据更弱。
- 1:20 MRR 与 collab 100k-negative Hits@50 不可直接比较。
- 5/20 epoch 分开报告；20-epoch 是 fixed-pool extension；test 是 reuse。
- 每 query 20 个固定 negatives；query-level CI 是描述性的。
- 所有 adverse results 保留；不得过滤 seed/config。
