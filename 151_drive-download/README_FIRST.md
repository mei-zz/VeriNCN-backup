# READ FIRST — 论文创新点隔离快照（2026-10-21）

## 这个文件夹是什么

这是当前论文创新点的**独立只读快照 + 可实验副本**。创建目的：

- 把 L1/L2/L3 的最终定义、证据边界、RESP_SET 方法/审计、当前 collab 验证和可复用代码集中到一个新目录；
- 后续实验探索在本文件夹内进行；
- **不修改** `E:/我的资料库/Documents/Downloads/DCDLP-main`、`E:/Z/后续实验结果_20261018` 或任何其他 agent 正在使用的文件夹。

原始文件夹和 V4.5 工作稿均未改动。

## 先读什么

1. **`INNOVATION_POINTS.md`** — 当前论文创新点的唯一定义快照：L1/L2/L3、RESP_SET、证据、test gap、T1/T2/T3、可写/不可写。
2. `EVIDENCE_SNAPSHOT.md` — 关键数字与边界（5/20 test 属于旧 L3；RESP_SET 只有 validation）。
3. `METHODS/RESP_SET_method_note.md` — RESP_SET 正式方法定义。
4. `METHODS/RESP_SET_audit_synthesis.md` — 三份独立评审综合。
5. `METHODS/RESP_SET_audit_decision.json` — 审计决策。
6. `EVIDENCE/` — CiteSeer RESP_SET/RAW_SET 分析、当前 collab 协议/handoff/status/progress 快照。
7. `CODE/` — RESP_SET runner/event_ops/controller/server 的可实验副本。

## 当前论文创新点（一句话）

**L3/RESP_SET-centric：**

- 主方法创新：**RESP_SET**（结构条件的删除响应集合编码器，1,169 参数）。
- 架构贡献：**structural residual host**（NCNC + R-HSPE + DSR），不作为独立性能创新。
- 评估/分析贡献：canonical split、5/20 epoch、外部基线、L1/L2 负向/条件性对照、RESP_SET vs M0/RAW_SET 归因。

**不是三个等权创新。** L1 无总体增量；L2 无独特 routing 优势；L3/RESP_SET 是唯一有明确新方法设计的方向。

## 关键边界（必须先看）

- **Test evidence gap**：现有 5/20 test 验证的是**旧 33 参数 L3**，不是 RESP_SET。RESP_SET 目前只有 CiteSeer + ogbl-collab validation，没有 test。
- 写论文前必须决定 T1/T2/T3：
  - T1：旧 L3 保留 test-validated 主模型，RESP_SET 作为 validation-only 增强（最快）。
  - T2：RESP_SET 作为最终方法，重新 end-to-end 训练 + 新的 bounded test 授权（最一致）。
  - T3：L3-centric validation paper（风险最高）。
- **不要**在未获授权时打开 test；不要把 collab validation 当 test；不要把旧 test 数字写成 RESP_SET 的 test 结果。
- RESP_SET 的响应输入特异收益主要是 **AUC**，不是稳定 MRR；旧 L3 的 AP 更高，不是硬门槛。
- 不要把 L1/L2 写成已证实的独立性能创新；不要把 RESP_SET 写成新 GNN/首次删除/因果方法。

## 历史实验结果（已包含）

`RESULTS_ARCHIVE/` 已从 `E:/Z/后续实验结果_20261018` 的 43 个实验文件夹复制 **939 个文本/JSON/CSV 摘要文件（约 22MB）**，包括：

- 全部 01–43 实验的 README、STATUS、C2C、reports、complete_analysis、interim_analysis；
- **失败/停止/NO_GO**：29 SOC attribution（STOPPED 51/60）、33 ROLE200（REDIRECTED 35/45）、36 TEN100（OOM 51/216 → 重跑 216/216）、25 ADAPTIVE（NO_GO）、26 SCESC（NO_GO）、27 SOC（primary NO_GO）、34 LEARNED_CONTEXT（NO_GO）、38 ROLE（nonadditivity NOT_ESTABLISHED）；
- 30/32 WITNESS、35/36/37 ten-candidate 的 scoped/mixed 结果；
- 39–42 新 L3 redirection/audit、43 当前 collab 快照。

先读：
- [EXPERIMENT_HISTORY.md](file:///E:/Z/PAPER_INNOVATION_SNAPSHOT_20261021/RESULTS_ARCHIVE/EXPERIMENT_HISTORY.md) — 43 个实验总表。
- [FAILURES_AND_STOPPED.md](file:///E:/Z/PAPER_INNOVATION_SNAPSHOT_20261021/RESULTS_ARCHIVE/FAILURES_AND_STOPPED.md) — 失败原因与不要重复的方向。
- [README_RESULTS.md](file:///E:/Z/PAPER_INNOVATION_SNAPSHOT_20261021/RESULTS_ARCHIVE/README_RESULTS.md) — 复制范围/状态阅读规则。

**没有复制**原始 `.npz` scores、checkpoint/weights、大 cache；这些仍在原归档对应文件夹。

## 数据集（已包含）

| 路径 | 内容 | 大小 |
|---|---|---:|
| `DATASETS/citation/cora.npz` | Cora canonical 输入（x/train/valid_pos/valid_neg） | 166 KB |
| `DATASETS/citation/pubmed.npz` | PubMed canonical 输入 | 5.4 MB |
| `DATASETS/citation/citeseer.npz` | CiteSeer canonical 输入 | 337 KB |
| `DATASETS/ogbl-collab/collab.zip` | 官方 ogbl-collab 原始数据 | ~116 MiB |
| `DATASETS/ogbl-collab/PROTOCOL.md` | 当前 collab 协议 | 5.1 KB |

- **没有 test 数组**：citation 只有 train/valid；OGB 原始 zip 内含官方 test 文件，但**不得打开/评分**，除非有新的 bounded authorization。
- citation 数据集来自服务器 canonical `common_inputs`；OGB collab 来自原项目 `PAPER_OGBL_COLLAB_20261019/downloads/collab.zip`。
- 详细字段、SHA256、cache 说明见 `DATASETS/README_DATASETS.md`。

## 当前 collab 验证（快照时）

- 任务：`L3_RESP_SET_COLLAB100_20261021`，official `ogbl-collab` train/validation，test 未打开。
- Arms：M0 / RESP_SET / RAW_SET；3 seeds × 100 epochs = 9 fits；primary official Hits@50（100k negatives）。
- 快照时（2026-10-21 晚）：M0 seed0 epoch 73/100；RESP_SET seed0 epoch 48/100；`STATUS.json` completed 0/9（parallel worker 未计数）。
- 预计仍需约 6–9 小时完成全部 9 fits；以服务器 live `results/*/progress.json` 为准。
- 结果出来后按 `INNOVATION_POINTS.md` 的 A/B/C 决策树确定 L3 claim scope。

## 目录结构

```
PAPER_INNOVATION_SNAPSHOT_20261021/
├── README_FIRST.md
├── INNOVATION_POINTS.md
├── EVIDENCE_SNAPSHOT.md
├── RESULTS_ARCHIVE/
│   ├── EXPERIMENT_HISTORY.md
│   ├── FAILURES_AND_STOPPED.md
│   ├── README_RESULTS.md
│   └── 01_... / ... / 43_...（43 个实验的文本/JSON/CSV 摘要）
├── DATASETS/
│   ├── README_DATASETS.md
│   ├── citation/{cora,pubmed,citeseer}.npz
│   └── ogbl-collab/{collab.zip,PROTOCOL.md,ASSETS.json}
├── METHODS/
│   ├── RESP_SET_method_note.md
│   ├── RESP_SET_audit_synthesis.md
│   ├── RESP_SET_audit_decision.json
│   └── V4_5_manuscript_snapshot.md
├── EVIDENCE/
│   ├── CiteSeer_RESP_SET_complete_analysis.md
│   ├── CiteSeer_RAW_SET_analysis.md
│   ├── RESP_SET_collab_PROTOCOL.md
│   ├── RESP_SET_collab_C2C_HANDOFF.md
│   ├── RESP_SET_collab_STATUS_snapshot.json
│   ├── M0_seed0_progress_snapshot.json
│   └── RESP_SET_seed0_progress_snapshot.json
├── CODE/
│   ├── README_CODE.md
│   ├── runner.py
│   ├── event_ops.py
│   ├── controller.py
│   ├── server.py
│   ├── SOURCE_FREEZE.json
│   └── PAPER_OGBL_COLLAB_20261019/...
└── MANIFEST.json
```

## 源路径

- Citation canonical 输入：`/home/ubuntu/DCDLP-main/PAPER_THREE_INNOVATIONS_FINAL_20261017/common_inputs/{cora,pubmed,citeseer}.npz`
- OGB collab 原始数据：`E:/我的资料库/Documents/Downloads/DCDLP-main/PAPER_OGBL_COLLAB_20261019/downloads/collab.zip`
- 新 L3 方法/审计：`E:/Z/后续实验结果_20261018/42_L3_RESP_SET_PAPER_AUDIT_20261021`
- CiteSeer RESP_SET：`E:/Z/后续实验结果_20261018/40_L3_RESPONSE_GRAPH100_20261021`
- CiteSeer RAW_SET：`E:/Z/后续实验结果_20261018/41_L3_RAW_SET_CONTROL100_20261021`
- 当前 collab：`/home/ubuntu/DCDLP-main/L3_RESP_SET_COLLAB100_20261021`（本地代码 `E:/我的资料库/Documents/Downloads/DCDLP-main/L3_RESP_SET_COLLAB100_20261021`）
- 旧 V4.5：`E:/Z/后续实验结果_20261018/11_REVIEWER_DRIVEN_COMPLETION_20261018/paper_v4_5/manuscript.md`

## 使用建议

- 先读 `INNOVATION_POINTS.md`，再决定 T1/T2/T3；不要在未决定前改主模型或开 test。
- 如果做实验探索，复制本文件夹或在本文件夹内新建 `experiments/`，不要改 `METHODS/`/`EVIDENCE/` 快照。
- `CODE/` 是当前 RESP_SET 实现的副本；运行前检查路径/cache，避免与服务器正在跑的任务冲突。
- 所有新实验结果单独记录，不要覆盖本快照的历史数字。
