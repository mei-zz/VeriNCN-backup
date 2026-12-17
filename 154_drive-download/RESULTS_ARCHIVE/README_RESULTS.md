# RESULTS_ARCHIVE — 历史实验结果摘要层

## 复制范围

本目录从 `E:/Z/后续实验结果_20261018/` 的 43 个实验文件夹中复制了：

- 顶层 `README*`、`PROTOCOL.md`、`STATUS.json`、`C2C_*`、`*结果*`、`*分析*`、`DECISION*`、`AUDIT*`；
- `reports/`、`complete_analysis/`、`interim_analysis/` 等一层/两层内的 `.md`、`.json`、`.csv`；
- 单文件 <3MB；共 **939 个文件，约 22MB**。

**没有复制：**

- `.npz` / `.npy` 原始 scores、per-seed arrays；
- `.pt` / `.pth` / `.gz` checkpoint/weights；
- 大 cache、feature bank、BUDDY features；
- 原始图数据、图片/PDF；
- `controller.log`/training logs（除非以 `.md`/`.json` 摘要形式存在）。

需要原始 per-seed scores/weights 时，去 `E:/Z/后续实验结果_20261018/<ID>/` 对应文件夹；本快照只用于阅读和方向判断。

## 先读什么

1. `EXPERIMENT_HISTORY.md` — 43 个实验的总表：状态、关键结果、判定/教训。
2. `FAILURES_AND_STOPPED.md` — 明确失败/停止/NO_GO 的实验与原因，避免重复。
3. `46_ASNC_6DS_20261022/README_FIRST.md` — 当前方向（ASNC，6 数据集，validation-only；LCN 降为消融）。
4. 对应 ID 文件夹中的 `README*` / `C2C_FINAL_REVIEW.json` / `complete_analysis/*.md`。

## 状态阅读规则

- `STATUS.json` 有时是**历史快照**（例如 36 的 launch 8/243、37 的 194/243、43 的 0/9）；以 `C2C_FINAL_REVIEW.json`、`README_结果已完成.md`、`complete_analysis/` 或 `COMPLETE_DATA_INDEX.json` 为最终状态。
- `43_L3_RESP_SET_COLLAB100_20261021` 正在运行；本目录的 `RESP_SET_collab_STATUS_snapshot.json`/progress 是快照，不是最终结果。
- 29/33 是用户停止/改方向；不是科学完成。
- 36 是 OOM 失败后 resource-only repair 重跑；最终 216/216，但失败记录保留。
- 12 SEAL 是 non-official pilot；不能当官方 SEAL 性能。
- 24 Link-MoE 是 2-expert 适配版，不是完整作者 roster。

## 目录结构

`RESULTS_ARCHIVE/` 保留原 43 个文件夹的编号和相对路径。例如：

```
RESULTS_ARCHIVE/
├── EXPERIMENT_HISTORY.md
├── FAILURES_AND_STOPPED.md
├── README_RESULTS.md
├── 01_BUDGET20_20epoch_validation/
│   ├── README...
│   ├── reports/...
├── ...
├── 42_L3_RESP_SET_PAPER_AUDIT_20261021/
│   ├── README_FIRST.md
│   ├── RESP_SET方法说明.md
│   ├── POST_REVIEW_SYNTHESIS.md
│   ├── AUDIT_DECISION.json
└── 43_L3_RESP_SET_COLLAB100_20261021/
    ├── PROTOCOL.md
    ├── C2C_HANDOFF.md
    └── reports/...
```

## 原始归档

`E:/Z/后续实验结果_20261018/`

- `01–14`：BUDGET20、CAP20、TEST20、classical、paper_analysis、V4.2/V4.3/V4.4/V4.5、BUDDY、SEAL、I1 attribution、Link-MoE router。
- `15–24`：L2/L1 continuation、ELPH、frozen test、OGBL collab、Link-MoE 2-expert。
- `25–38`：L3 候选探索（大量 NO_GO/STOPPED/scoped）。
- `39–43`：L3 redirection、ResponseGraph、RAW_SET、RESP_SET audit、RESP_SET collab（running）。

本快照的 `INNOVATION_POINTS.md` 已把这些历史归纳成当前论文创新点；先读它，再读历史细节。
