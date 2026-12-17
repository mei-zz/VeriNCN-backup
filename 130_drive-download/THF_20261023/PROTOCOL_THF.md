# THF — 训练内部时序特征泄漏的识别与修复（预注册 2026-10-23，方案 A）

## 诊断

ogbl-collab 为时序图（训练边年份 1963–2017，验证 2018）。训练时，每条训练正样本 (u,v) 的
消息传递图与结构特征都在**包含未来年份边**的完整训练图上计算（例如 1990 年的边能"看见"
2016 年的合作）；而验证正样本只能看到 ≤2017 的图。训练特征分布与验证特征分布因此不一致，
且训练正样本的闭合结构被未来边系统性夸大（SPW 实验已证明该温暖先验是承重的）。

## 修复（方案 A：年同质 batch + 年前缀图）

- 每个 epoch：按年份分块（block = 同一年份的训练边出现），块顺序随机打乱（固定种子），
  块内再随机打乱，按 8192 切成 batch（尾块可不满）。
- 每个 batch（年份 y）的消息传递图 = **min-year < y 的唯一边的前缀图**（年内无序，取严格
  早于 y；与同宿主 maskinput 一致，batch 正样本的边从前缀图中剔除）。
- 预测器结构特征随同一前缀邻接计算——编码器与预测器特征同时去泄漏。
- 负样本、优化器、学习率、初始化、100 epoch、3 seeds 与冻结 M0 相同；正样本不加权。
- 评测不变（验证特征本来就只用 ≤2017 图）。

## 对照

`THF_SHUF`：把出现级年份标签随机打乱（RandomState(7)），用同一套机制（同样的块大小分布、
同样的前缀图规模分布、同样的 batch 组成结构）重跑。**THF − THF_SHUF 隔离"时序诚实"与
"年块状 batch"两个因素。**

## 判定

1. Primary：unseen H@50 Δ(THF−M0) ≥ +0.005 且 2/3 seeds 为正。
2. Specificity：unseen H@50 Δ(THF−THF_SHUF) ≥ +0.005（pooled 配对 bootstrap CI 不含 0）。
3. Kill（任一）：primary 失败；unseen CN≥1 层 H@50 相对 M0 掉超 0.02；整体 MRR 掉超 0.005。
成功 = primary + specificity 同时满足。若 primary 过而 specificity 失败 → 效果来自 batch
结构而非时序诚实，记 null。

## 纪律

test 不开；固定 epoch 100；每 arm 3 seeds；不再迭代变体（本轴一次性，失败即回到
PACE 诊断论文）。THF 定位：诊断（训练内部时序特征泄漏）+ 修复（年前缀图），引用
Horen et al. (WSDM 2024, target-link inclusion)、TGAT/TGN/TGL 为机制邻近文献。
