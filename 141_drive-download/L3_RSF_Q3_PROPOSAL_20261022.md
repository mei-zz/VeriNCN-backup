# L3-RSF：围绕 L3 的 Q3 候选（2026-10-22）

> **最终更新**：完整 5-seed/3 数据集结果、global shuffle、支持分层、collab 负向边界与 Q3 论文框架见 `Q3_FINAL_REPORT_20261022.md`。本文件保留早期 3-seed 版本作为过程记录。

## 方法

**L3-RSF（Residual Score Fusion）**：

```
s(u,v) = s_host(u,v) + s_L3(u,v) + s_RAW(u,v)
```

- `s_L3`：旧 33 参数 context-contrast 头，输入 `[r=q−b, endpoint cosine]`，2→8→1；这是现有论文中唯一有 5/20 test 证据的 L3。
- `s_RAW`：6 维 endpoint-witness raw 余弦/结构 token 的集合编码头（RAW_SET，1,169 参数）。
- `s_host`：NCNC 主机；两个头零初始化、与宿主联合训练。
- 固定相加，不引入门控/路由；总新增参数 1,202。

## 动机（有数据支撑）

- 旧 L3 在 plain 主机上 AUC 0.956–0.964，但 MRR 0.811；RAW 的 MRR 0.818–0.831，但 AUC 0.930–0.958。两者信号互补：L3 偏全局可分性，RAW 偏 top-rank。
- 旧 33p L3 有 test 证据（5/20），但单独在 plain 主机/新一轮 collab 上主指标不升；RAW 在 plain 主机上主指标更强。融合保留两者。

## 已验证结果（plain NCNC，1:20，20 训练负例，100 epochs，validation）

### CiteSeer

| Arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| RAW seed0 | 0.8176 | 0.7419 | 0.9299 | 0.1380 |
| **SUM seed0** | **0.8639** | **0.7876** | **0.9610** | **0.1136** |
| RAW seed1 | 0.8310 | 0.7539 | 0.9581 | 0.1269 |
| **SUM seed1** | **0.8554** | **0.8071** | **0.9672** | **0.1094** |
| **SUM seed2** | **0.8712** | **0.8056** | **0.9664** | **0.1032** |
| OLD_L3 seed0 | 0.8110 | 0.7440 | 0.9564 | 0.1631 |
| DEG_ADD seed0 | 0.7235 | 0.6402 | 0.8709 | 0.1720 |

### Cora

| Arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| RAW seed0/1/2 | 0.8344/0.8211/0.8533 | 0.7460/0.7093/0.7644 | 0.9572/0.9472/0.9607 | 0.1182/0.1299/0.1077 |
| **SUM seed0/1/2** | **0.8489/0.8322/0.8601** | **0.7531/0.7522/0.7687** | 0.9579/0.9514/0.9560 | 0.1121/0.1148/0.1086 |
| DEG_ADD seed0 | 0.7963 | 0.7378 | 0.9396 | 0.1027 |

### PubMed

| Arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| RAW seed0 | 0.9454 | 0.8952 | 0.9925 | 0.1084 |
| **SUM seed0** | **0.9493** | **0.9029** | **0.9929** | 0.1087 |

## 关键观察

- **SUM 在 CiteSeer 3/3、Cora 3/3 的 MRR/AP 上均超过 RAW**；Cora AUC 2/3 正、CE 2/3 正；PubMed seed0 MRR/AP/AUC 正、CE 持平。
- **DEG_ADD 只有 M0 水平**，说明 SUM 的增益不是单纯度先验。
- **SHUFFLE 异常高（CiteSeer 0.9236）**：当前 shuffle 是 batch 内、按类分组的置换，保留了类条件 L3 分布，可能产生类条件伪影；这不是有效的 candidate-specific 控制，必须改成**全局候选人池置换**后再判断。论文中必须修正，不能把 SHUFFLE 当反证或证据。
- OLD_L3 单独在 plain 主机上 MRR 不如 RAW，但 AUC/AUC 高；SUM 同时保留两者，符合“互补”假设。
- MIX_SET（feature-level 拼接）在 Cora seed2 反向；SUM（score-level 融合）在 Cora 3/3 MRR/AP 正，说明 score-level 融合更稳。

## Q3 定位

**标题草案**：Complementary Residual Score Fusion of Neighborhood Context Contrast and Raw Witness Similarity for Link Prediction.

**贡献**：
1. 识别并验证 L3 的“全局可分性专家”角色与 RAW 的“top-rank 专家”角色互补。
2. 一个无门控、低参数的 score-level 融合，跨 3 个 citation 数据集的主指标稳定优于 RAW/L3 单独。
3. 完整控制：L3-only、RAW-only、M0、degree-only、全局 shuffle、MIX/MIX_RAND、collab 20/100；并披露响应头/feature-level 融合的负结果。

**边界**：
- 旧 33p L3 有 test；**L3-RSF 本身没有 test**。论文只能写 validation-only 的融合证据；若要把 L3-RSF 作为最终方法，需要 T2 新 bounded test。
- 不能说“first/universal/causal”；LHN/HPRA/CASH/Link-MoE 是最近邻。
- collab 尚未验证 L3-RSF；需要 20-epoch full-host screen；若 collab Hits@50 不升，融合 claim 收窄到 citation。

## 下一步实验（必须）

1. 完成 PubMed seeds1–2 SUM/RAW，形成 3 数据集 ×3 seeds 表。
2. 全局 shuffle 控制：把 L3 分数在整个候选池（pos+neg）上置换，重算 Hits/MRR；替代当前 batch 内 shuffle。
3. degree-only 已在 CiteSeer/Cora seed0 做了；补 seeds1–2。
4. L3-only 补 Cora/PubMed seed0–2（旧 33p 头）。
5. collab full host 20-epoch：L3-RSF vs M0/RAW/L3-only；主指标 Hits@50；若正向再考虑 100。
6. 统计：每 seed 差值、符号、query-level bootstrap；3 seeds 只能 pilot，需 ≥5 seeds 才能写稳健。

## 当前判断

**保留 L3-RSF 作为 Q3 主候选**（状态 `SCREEN_POSITIVE_NEEDS_GLOBAL_SHUFFLE_AND_PUBMED`）。它不是 RESP/MIX/RG 的换皮：用旧 test-validated 的 33p L3 作为独立分数专家，与 RAW 在分数层融合；已在 2 个数据集 6 个 seeds 的 MRR/AP 上稳定正。下一步先补 PubMed 与全局 shuffle，再决定是否写 Q3。
