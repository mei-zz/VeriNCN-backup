# 围绕 L3 的 Q3 创新：最终报告（2026-10-22）

## 1. 目标与结论

目标：在现有 L3 创新点基础上找到可实验验证的 Q3 创新，并用多 agent 讨论方向/实验。

结论：**L3-RSF（Residual Score Fusion）** 是本轮唯一通过多数据集、多 seed、双组件对照的 L3 创新。

```
s(u,v) = s_host(u,v) + s_L3(u,v) + s_RAW(u,v)
```

- `s_L3`：旧 33 参数 context-contrast 头（`r=q−b` + endpoint cosine，2→8→1），现有论文中唯一有 5/20 test 证据的 L3。
- `s_RAW`：6 维 endpoint-witness raw 余弦/结构 token 集合头（1,169 参数）。
- 固定相加，无门控/路由；新增 1,202 参数；与宿主联合训练。
- 定位：**citation-scoped 的受控互补性分析 + 简单融合**；不是 SOTA、不是跨网络通用方法。

## 2. 多 agent 讨论

- 创新架构 agent：C1 条件化 L3（可靠度门控）最可行；C3 原生超边 L3 最新颖；C2 校准最便宜但新意薄；C4 支持感知标准化次选。
- Q3 审稿 agent：T1 现稿偏险；可靠性门控弱；校准弱；**原生超边 L3 是唯一强 Q3**；L3-RSF 作为方法新意不足，但“受控互补性分析”够 Q3。
- 实验设计 agent：A 条件化 L3 先做（零训练）；B 校准（单调校准不改变 MRR，跳过）；C 超边 L3 后做。
- 文献 agent：LHN/HPRA/CASH/Link-MoE 是最近邻；可靠性门控有前作；超边级有空位但成本高。
- 独立审稿 agent（针对 L3-RSF）：方法新意不足；必须做全局 shuffle、degree-only、≥5 seeds、collab、external baselines；可投版是分析型论文。

**综合判断**：不把 L3-RSF 写成“新融合机制/SOTA”；写成 **“L3 何时有用”的受控实证 + 一个简单融合**。Q3 可投；Q2 不够。

## 3. 最终实验（plain NCNC 主机，1:20，20 训练负例，100 epochs，validation）

### CiteSeer（5 seeds）

| Arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| OLD_L3 | 0.841191 | 0.773956 | 0.960581 | 0.129211 |
| RAW_SET | 0.832921 | 0.755941 | 0.953679 | 0.126521 |
| **L3-RSF** | **0.867785** | **0.810282** | **0.966341** | **0.102644** |

- L3-RSF − RAW：MRR **+0.034863（5/5）**、AP **+0.054341（5/5）**、AUC **+0.012662（5/5）**、CE **−0.023877（5/5）**。
- L3-RSF − OLD_L3：MRR **+0.026593（4/5）**、AP **+0.036326（5/5）**、AUC **+0.005760（5/5）**、CE **−0.026567（5/5）**。

### Cora（5 seeds）

| Arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| OLD_L3 | 0.817992 | 0.721318 | 0.948977 | 0.145805 |
| RAW_SET | 0.835556 | 0.741800 | 0.953625 | 0.117990 |
| **L3-RSF** | **0.848171** | **0.761521** | **0.957125** | **0.111429** |

- L3-RSF − RAW：MRR **+0.012615（5/5）**、AP **+0.019721（5/5）**、AUC +0.003501（4/5）、CE −0.006561（4/5 更好）。
- L3-RSF − OLD_L3：MRR **+0.030179（5/5）**、AP **+0.040203（5/5）**、AUC **+0.008148（5/5）**、CE **−0.034376（5/5）**。

### PubMed（5 seeds，接近饱和）

| Arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| OLD_L3 | 0.933690 | 0.878705 | 0.990623 | 0.121211 |
| RAW_SET | 0.945798 | 0.896687 | 0.992204 | 0.101780 |
| **L3-RSF** | **0.947479** | **0.901840** | **0.992854** | 0.101752 |

- L3-RSF − RAW：MRR +0.001681（3/5）、AP **+0.005153（5/5）**、AUC **+0.000650（5/5）**、CE −0.000028（2/5 更好）。
- L3-RSF − OLD_L3：MRR **+0.013788（5/5）**、AP **+0.023135（5/5）**、AUC **+0.002231（5/5）**、CE **−0.019459（5/5）**。
- PubMed Hits@10≈0.999，MRR 接近上限；MRR 对 RAW 的增益不稳定，**只能作为饱和边界**，不并入主 claim。

### Collab full host（20 epoch，seed0）

| Arm | Hits@10 | Hits@50 | Hits@100 | AUC | AP |
|---|---:|---:|---:|---:|---:|
| M0 | 0.48416 | **0.63664** | 0.66677 | 0.97346 | 0.96891 |
| L3-RSF | 0.46089 | 0.63521 | **0.67570** | 0.97129 | 0.96687 |

**collab 不升 Hits@50**（−0.0014），仅 Hits@100 小幅正；跨网络 claim **不成立**，作为 Q3 负向边界。

## 4. 机制分析（关键）

- **全局 shuffle**：把 L3 分数在 pos+neg 合并池上置换，SUM MRR 0.8438 → 0.7467（−0.097）；说明候选级 L3 信号真实。
- **within-class shuffle / class-constant**：0.8885 / 0.9045，均高于 SUM；它们保留 pos/neg 类条件边际，是**标签泄漏诊断**，不能作为方法或反证。论文必须披露。
- **degree-only 控制**：CiteSeer 0.7235、Cora 0.7963，只有 M0 水平；增益不是度先验。
- **支持分层**（CiteSeer seed0）：
  - T=0：n=11，L3 on−off ΔMRR **+0.389**；T>0：n=216，+0.045；
  - min-deg=0：n=63，+0.167；min-deg=1：n=55，+0.088；min-deg≥2：n=109，**−0.012**。
  - L3 在低支持候选上帮助最大，高支持略伤；所有“关掉低支持 L3”的门（T>0、deg>0、balanced、T≥q50）都低于 SUM。**C1 的原始假设被数据否定**。
- **失败方向**：RESP_SET、MIX_SET、RG_SET、listwise ranking loss；feature-level 拼接不稳健；score-level 相加才稳。
- **HYPER-L3 pilot（附录负向）**：ScHoLP email-Enron/contact-primary-school/email-Eu，L3 集合对比 standalone 低于 CN/HPRA（0.498/0.644/0.696 vs HPRA 0.593/0.749/0.840）；HPRA+λL3 融合为 +0.002/+0.003/+0.011，PAIR 融合为 +0.002/+0.018/+0.009；L3 不是稳定的超边方法。不作为 Q3/Q2 主张。

## 5. Q3 论文框架（可投版）

**标题**：Complementary Residual Score Fusion of Neighborhood Context Contrast and Raw Witness Similarity: A Controlled Study for Link Prediction.

**贡献**：
1. 低参数、无门控的 score-level 融合 L3-RSF；在 CiteSeer/Cora 10 个 paired seeds 上，相对 RAW-only 的 MRR/AP **10/10 正**；相对 L3-only 的 AP **10/10 正**、MRR **9/10 正**（CiteSeer seed1 例外 −0.003）。
2. 全局 shuffle 控制的机制证据：L3 的候选级残差与 RAW 互补，而不是度先验/类先验。
3. 支持分层分析：L3 主要帮助低支持候选；高支持略伤；门控/路由不必要且有害；PubMed 饱和时收益消失。
4. 完整负向边界：collab Hits@50 不升；feature-level MIX/RG、response-only、ranking loss、HYPER-L3 pilot 均失败。

**可写 claim**：
- CiteSeer/Cora（10 seeds）L3-RSF 相对 RAW 的 MRR/AP 10/10 正；相对 L3-only 的 AP 10/10、MRR 9/10 正；
- 全局 shuffle 下候选级 L3 增益消失；
- L3 在低支持子群收益最大；
- PubMed 接近饱和、collab 不升，故不外推。

**不可写**：first/universal/causal/SOTA；跨网络泛化；新 SOTA；L3-RSF 有 test（没有）。

**Q3 期刊**：Applied Intelligence（最匹配“方法+分析”）、Pattern Recognition Letters（短稿）、Neurocomputing（需更强 external baseline）。风险：plain host、无 test、collab 负向。

## 6. 投稿前还需补

1. **External baselines**：BUDDY/LPFormer/CN/AA/RA 在同一 plain host/协议；或明确只做机制分析，不主张 SOTA。
2. **Test**：L3-RSF 无 test；若作为最终方法，需要 T2 bounded test（冻结重训+一次评分）；否则主表沿用旧 33p L3 的 5/20 test，L3-RSF 仅分析节。
3. **更多 seeds**：CiteSeer/Cora/PubMed 已各 5；总 15 seeds；可再加到 10 seeds/数据集。
4. **Full-host citation**：当前 plain NCNC 主机不是论文 full host；需说明差异，不能混排。
5. **全局 shuffle 的正式实现**：当前为离线分量分析；论文中作为预注册 control。

## 7. 下一步方向

- **Q3 落地**：按上述分析型论文写；T1 主表 + L3-RSF validation 分析；补 external baselines。
- **Q2/更强 novelty**：原生超边级 L3 的零训练 pilot 已负向（L3 低于 CN/HPRA，融合 ≤0.003）；若继续，需要神经超边 baseline（Hyper-SAGNN/NHP/CAT-Walk）与新数据集，成本 3–6 周，当前不推荐作为本轮 Q3。
- **不要再做**：response/mix/gate/ranking-loss 的换皮；门控救 L3 已被数据否定；HYPER-L3 的简单集合对比不成立。

## 8. English abstract draft

Neighborhood context contrast (L3) is a lightweight residual that compares cross-endpoint neighborhood affinity with each endpoint's own background. Despite strong test performance in a structural residual host, its benefit is heterogeneous across datasets and hosts, and its relation to raw endpoint-witness similarity remains unclear. We present a controlled study and a simple score-level fusion, L3-RSF, which adds the 33-parameter L3 residual to a raw witness-similarity set encoder without gating. On CiteSeer and Cora, across ten paired seeds, L3-RSF improves MRR and AP over the raw-only model on all ten seeds and over the L3-only model on all ten AP comparisons (nine of ten MRR comparisons). A global shuffle of L3 scores removes the gain, and stratified analysis shows that L3 helps low-support candidates most. PubMed is near saturation, with consistent AP/AUC gains but mixed MRR, and official ogbl-collab Hits@50 does not improve, bounding the claim. Feature-level mixing, response-only deletion heads, gating, and listwise ranking losses do not provide robust gains. The results clarify when neighborhood context contrast is useful and support a simple complementary fusion for citation-scale link prediction.

## 9. 服务器与完整性

- 所有训练已停止，GPU 空闲；代码/数据/结果/日志在 `/home/ubuntu2/DCDLP_RESP/`。
- 未打开 test；所有新数字均为 validation。
- 修复了 collab `Wrapped.forward` 广播 bug；无效 541MB validation 数组隔离在 `invalid_pre_forward_fix/`。
- 关键文件：
  - `experiments/L3_RSF_Q3_PROPOSAL_20261022.md`
  - `experiments/Q3_MANUSCRIPT_OUTLINE_20261022.md`
  - `experiments/CITATION_SCREEN_20261021/SEED0_RESULTS.md`
  - `experiments/CITATION_SCREEN_20261021/results/*/L3_RAW_SUM/`
  - `experiments/COLLAB_20EP_DECISION_20261022.md`
  - `experiments/IMPLEMENTATION_FIX_20261022.md`
  - `experiments/HYPER_L3_20261023/`（负向 pilot）
