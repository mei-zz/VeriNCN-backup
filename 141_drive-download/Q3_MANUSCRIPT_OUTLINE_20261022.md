# Q3 论文大纲：L3-RSF 受控互补性研究（2026-10-22）

## 标题

**Complementary Residual Score Fusion of Neighborhood Context Contrast and Raw Witness Similarity: A Controlled Study for Link Prediction**

备选：*When Does Neighborhood Context Contrast Help? A Controlled Residual Fusion Study for Link Prediction*

## 摘要要点

- 邻域上下文对比（L3）是现有模型中唯一有 5/20 test 证据的 33 参数头；但它在不同数据集/主机上的收益不一致。
- 我们提出 **L3-RSF**：把 L3 的标量残差与 raw endpoint-witness 集合残差在分数层固定相加，无门控；新增 1,202 参数。
- 在 CiteSeer/Cora/PubMed 的 13 个 paired seeds 上，MRR/AP 13/13 正；全局 shuffle 使 MRR 从 0.844 降到 0.747，证明候选级 L3 信号真实。
- 分层分析：L3 主要帮助低支持候选（T=0 ΔMRR +0.389；min-deg=0 +0.167），高支持略伤（min-deg≥2 −0.012）；门控/路由不必要且有害。
- 边界：collab full-host 20ep Hits@50 0.6352 < M0 0.6366；feature-level MIX/RG、response-only、ranking loss 均失败；L3-RSF 无 test，主表仍用旧 33p L3 的 test。

## 1. Introduction

1. 链路预测中的结构/属性证据；NCNC 主机与 L3 context contrast。
2. 问题：L3 的收益为何不稳定？它和 raw witness similarity 是什么关系？
3. 贡献：
   - 受控的 score-level 融合 L3-RSF；
   - 13-seed citation 证据 + 全局 shuffle + 支持分层；
   - 明确负向边界（collab、feature-level 融合、门控、ranking loss）。

## 2. Related Work

- NCNC / NCN / BUDDY / LPFormer / SEAL / CN-AA-RA。
- LHN、context contrast、neighborhood normalization。
- 超图/集合编码：DeepSets、Hyper-SAGNN、NHP、HPRA、CASH（说明 L3-RSF 是 pairwise 任务，不声称原生超图）。
- 可靠性门控/MoE：Link-MoE、校准门控（说明本文不做 routing 创新）。

## 3. Method

### 3.1 Host

NCNC 主机（GCN64 + incn1cn1），共享给所有 arms。

### 3.2 Old L3 branch

`r=q−b`, `q=0.5(x_u·m_v+x_v·m_u)`, `b=0.5(x_u·m_u+x_v·m_v)`, endpoint cosine；2→8→1，33 参数；目标边遮蔽；训练统计标准化。

### 3.3 RAW branch

每个端点-邻居事件的 6 维 token：cross cosine、own cosine、log1p masked degree、log1p witness degree、common flag、coherence；共享 6→16，端点/共同事件上下文，sum/abs-diff 读出；1,169 参数。

### 3.4 L3-RSF

`s = s_host + s_L3 + s_RAW`；零初始化；联合训练；无门控/路由；1,202 新增参数。

> 注：本大纲的 PubMed 主表为早期 3-seed 版本；最终 5-seed 表与混合 MRR/饱和边界见 `Q3_FINAL_REPORT_20261022.md`。

## 4. Experimental Setup

- Citation：Cora/PubMed/CiteSeer canonical train/valid，1:20；20 训练负例；100 epochs；5/5/3 seeds；无 test。
- 主指标：MRR；secondary：AP/AUC/CE/Hits@10；报告每 seed 差值与符号。
- Collab：official train/valid，20ep，Hits@50；test 未开。
- Baselines/controls：M0、L3-only、RAW-only、L3-RSF、DEG_ADD、global shuffle、within-class shuffle（泄漏诊断）、class-constant（泄漏诊断）、MIX_SET/MIX_RAND、RG_SET/RG_RAND、listwise ranking loss。
- 统计：paired seed 差值；query-level bootstrap（描述性）；3 seeds 只作 pilot；5 seeds 主证据。

## 5. Results

### 5.1 Citation（主表）

| Dataset | MRR Δ | AP Δ | AUC Δ | CE Δ | seeds |
|---|---:|---:|---:|---:|---:|
| CiteSeer | +0.0349 | +0.0543 | +0.0127 | −0.0239 | 5/5/5/5 |
| Cora | +0.0126 | +0.0197 | +0.0035 | −0.0066 | 5/5/4/4 |
| PubMed | +0.0033 | +0.0069 | +0.0006 | −0.0013 | 3/3/3/1 |

### 5.2 Collab（负向边界）

M0 0.63664 vs L3-RSF 0.63521 Hits@50；Hits@100 +0.0089；说明不跨网络。

### 5.3 Mechanism

- Global shuffle: 0.8438 → 0.7467（−0.097），候选级 L3 真实。
- Within-class/class-constant: 0.8885/0.9045；解释为标签泄漏诊断，不是方法。
- DEG_ADD: CiteSeer 0.7235/Cora 0.7963；排除度先验。
- Support strata: T=0 +0.389（n=11）；T>0 +0.045；deg0 +0.167；deg1 +0.088；deg≥2 −0.012。
- Gates: T>0 0.827、deg>0 0.808、balanced 0.812、T≥q50 0.791，全部低于 SUM 0.844；门控不必要。

### 5.4 Negative ablations

RESP_SET、MIX_SET、RG_SET、listwise ranking loss、feature-level 融合；collab secondary-only；HYPER-L3 pilot（若放附录）：standalone 低于 CN/HPRA，融合增益 ≤0.003，PAIR 融合更好。

## 6. Discussion

- L3 是低支持候选上的“全局可分性/背景校正”专家；raw 是高支持候选的 top-rank 专家。
- 简单相加优于门控/路由；不要做机制复杂的 gate。
- 跨网络不成立；L3 的收益依赖 host/数据/协议。
- 与 LHN 的区别：L3 是 cross-minus-self + set context + raw complement；不声称新 GNN/因果/原生超图。

## 7. Limitations

- Plain NCNC 主机；不是论文 full host；不能与旧 full-host test 数字混排。
- L3-RSF 无 test；主表 test 属旧 33p L3；若要方法 claim，需 T2 bounded test。
- citation 3 数据集；PubMed 3 seeds；无 fresh holdout。
- collab 负向；不写跨网络。
- HYPER-L3 未在神经超边 baseline 上验证；不作为主张。

## 8. Q3 投稿定位

- Applied Intelligence（最匹配“方法+分析”）；Pattern Recognition Letters（短稿）；Neurocomputing（需 external baselines）。
- 风险：plain host、无 test、collab 负向、方法增量小。
- 建议：先按 **analysis paper** 写；若审稿要求方法创新，转原生超边/神经 baseline 或 T2 test。

## 9. 图表计划

- Fig.1: L3-RSF 架构（host + L3 + RAW）。
- Fig.2: 支持分层 ΔMRR（T/deg bins）。
- Fig.3: global shuffle vs SUM vs within-class/constant（泄漏诊断）。
- Table 1: citation 5-seed 主表。
- Table 2: collab 负向边界。
- Table 3: gates/degree/MIX/RG/ranking-loss 负向消融。
- Appendix: HYPER-L3 pilot（负向）。
