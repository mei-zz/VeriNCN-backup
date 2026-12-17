# Q2 六数据集论文实验协议（2026-10-23）

## 1. 创新点

**SC-L3 / Support-Conditional Context Contrast for Cold-Start Link Prediction**

- 冷启动/低支持候选：使用 33 参数 L3（`r=q−b` + endpoint cosine）作为背景校正专家。
- warm/高支持候选：使用 L3-RSF（host + L3 + RAW）。
- 支持条件化规则：`k_min≤2` 用 L3；`k_min≥3` 用 L3-RSF（0 新参数；可选平滑权重）。
- Q2 卖点：新任务/协议 + 低支持机制 + 可部署规则 + 完整负向边界，不追 SOTA。

## 2. 六个数据集

| # | 数据集 | 类型 | 节点/边 | 角色 |
|---|---|---|---|---|
| 1 | CiteSeer | citation | 3,327 / 4,730 | 主 |
| 2 | Cora | citation | 2,708 / 5,429 | 主 |
| 3 | PubMed | citation | 19,717 / 44,338 | 主 |
| 4 | Amazon-Computers | co-purchase | 13,752 / 245,861 | 扩展 |
| 5 | Amazon-Photo | co-purchase | 7,650 / 119,081 | 扩展 |
| 6 | Coauthor-CS | coauthor | 18,333 / 81,894 | 扩展 |

- citation 使用 canonical train；Amazon/Coauthor 用 85/15 边划分（固定 seed）；cold split 从 train 边构造。
- 不打开 citation/collab canonical test；cold positives 来自 train held-out；外部数据用自建划分。

## 3. Cold protocol

- 每个数据集：选 40% 的 `deg≥k+2` 节点为 cold（固定 split seed）；每个 cold 节点保留 **k 条 support 边**；其余 incident train 边移除并作为 cold positives；每正例 20 个 degree-matched nonedges。
- k=1,2,3；cold n：CiteSeer k1=1013、Cora k1=1634、PubMed k1=14,155；Amazon/Coauthor 见 `COLD/data2_cold`。
- 分层：cold-cold（两端 cold）vs cold-warm；k=1/2/3；warm no-regression 用 canonical/15% warm valid。

## 4. Arms / 消融

### 内部
- M0（NCNC host，无新头）
- OLD_L3（33p，r+cos）
- RAW_SET（1,169p，raw token）
- L3_RAW_SUM（RSF，1,202p）
- **SC_L3**（支持条件化 L3/RSF，0 新参数）
- COS_ONLY（同容量 33p，r 置零）— 纯 endpoint cosine 控制
- DEG_ADD（degree prior）— 度先验控制
- L3_SHUFFLE（r 事件打乱）— 机制控制
- L3_SHRINK（可选：EB 方差收缩，41p）— 统计估计器对照

### 外部
- CN / AA / RA（classical，确定性）
- BUDDY（强 GNN baseline，官方代码；cold observed graph 上重训）
- NCNC（host；M0 即 NCNC）
- LPFormer（若时间允许；不作硬门槛）

## 5. 预算与指标

- 主表：**20 epochs**，5 seeds（citation 100 epochs 作为敏感性；Amazon/Coauthor 20–50 epochs 视单 fit 时间）。
- 主指标：**cold MRR**（k=1/2/3 汇总与分层）。
- 次指标顺序：Hits@10 → AP → AUC → CE → warm MRR。
- 报告：mean±sd、每 seed 差值、seed 胜率、query-level bootstrap 95% CI；cold-cold/cold-warm 分层。
- 不按结果挑 seed/epoch/指标；所有 adverse 结果保留。

## 6. Keep / Pivot 规则

**KEEP（Q2 主方法）**：
- SC-L3 / L3 在 cold MRR 上超过 M0/RAW/COS/DEG 的至少 4/6 数据集，且每个 ≥3/5 seeds 同号；
- cold-cold 子群效应 ≥ cold-warm；
- warm MRR 不回退超过 0.005；
- 至少 1 个外部 baseline（BUDDY/CN/AA/RA）在 cold 上被 L3/SC-L3 超过，且纯 cosine/degree 不能解释。

**SCOPED（Q3）**：
- 仅 2–3 个数据集；或仅 k=1；或只赢 cos/degree 但输 RAW/M0；或 warm 回退。

**PIVOT**：
- ≥3/6 数据集无提升，或 cos-only/degree 追平，或 warm 明显回退 → 子 agent 分析原因，考虑回 Q3 L3-RSF/T1。

## 7. 执行顺序

1. 完成 citation 3 数据集 cold seeds/PubMed（进行中）。
2. 完成 Amazon/Photo/Coauthor cold split 与 1-seed cold1 pilot。
3. 加 CN/AA/RA、COS/DEG/SHUFFLE、SC-L3。
4. 5 seeds 主表 + BUDDY 外部。
5. 子 agent 分析结果；若 KEEP，写 Q2；否则回 Q3。

## 8. 当前状态（2026-10-22 16:10）

**实验已完成，判定 SCOPED(Q3)。** 完整结果、主表、分层 bootstrap、外部 baseline 与边界分析见 `experiments/Q2_6DATASETS_RESULTS_20261023.md`。

- 6 数据集 cold1 主表：citation/PubMed 3 seeds，Amazon/Photo/Coauthor 2 seeds。
- 内部消融：M0 / OLD_L3 / RAW / RSF / SC_L3 / COS_ONLY / L3_SHUFFLE / DEG_ADD；citation 3 seeds，扩展集 1 seed。
- 外部：CN/AA/RA 在 6 数据集 cold1（MRR .12–.20）；BUDDY 未适配。
- 支持度边界：citation cold1–3（k=1/2/3），cold3 已补到 3 seeds。
- 未做：BUDDY、新数据集 warm no-regression、5 seeds。均为明确缺口，不冒充完成。

**结论摘要**：L3 在 citation/PubMed（3/6 数据集）上稳健超过 host（+0.054–0.067 MRR, 3/3 seeds）并在 cosine 之上再提供 +0.015–0.030；在 Amazon/Coauthor（3/6）上增益由 endpoint cosine 解释、且 seed 不稳定。SC-L3 与 RSF 是负结果。按预注册 KEEP 规则（≥4/6 稳健、warm 不回退、外部强 baseline）不满足 KEEP，判 SCOPED；不建议在该方向继续加 seed 冲 Q2。

- 服务器：P100 16GB；代码 `experiments/CITATION_SCREEN_20261021/runner.py`；数据 `CITATION_DATA/*_cold*`；结果 `results/*_cold*`。
