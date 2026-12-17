# CiteSeer seed0 机制筛选结果（2026-10-22）

## 协议

- 主机：plain NCNC（GCN64 + incn1cn1），**不含**论文的 R-HSPE/DSR/gate 宿主。
- 数据：canonical CiteSeer train/valid；1:20 验证负例；无 test。
- 训练：每个正例 20 个固定训练负例，batch 512，100 epochs，BCE；无 early stopping。
- 归一化只用训练候选；所有 arm 共享同一初始化种子与宿主。
- 结果路径：`results/citeseer/{arm}/seed0_n20_e100/result.json`。

## 100-epoch 验证（seed0）

| Arm | MRR | AP | AUC | CE | Hits@10 |
|---|---:|---:|---:|---:|---:|
| M0 | 0.726935 | 0.658818 | 0.873014 | 0.189938 | 0.881057 |
| RESP_SET（6 维响应） | 0.782261 | 0.692870 | 0.925185 | 0.156434 | 0.933921 |
| RAW_SET（6 维原始余弦） | 0.817560 | 0.741916 | 0.929875 | 0.137953 | 0.938326 |
| MIX_SET（8 维响应+原始） | 0.827594 | **0.753275** | 0.959800 | 0.130864 | 0.986784 |
| MIX_RAND（打乱 raw 两列，同容量） | 0.785034 | 0.707352 | 0.944949 | 0.142432 | 0.982379 |
| **RG_SET（响应门控 raw）** | **0.839459** | 0.750030 | **0.961693** | **0.124934** | 0.982379 |
| RG_RAND（打乱响应两列，同容量） | 0.816621 | 0.749900 | 0.955337 | 0.132283 | 0.986784 |

## 关键配对

- **RG_SET − RAW_SET**：MRR +0.021899、AP +0.008114、AUC +0.031818、CE −0.013019；四项全正。
- **RG_SET − RESP_SET**：MRR +0.057198、AP +0.057160、AUC +0.036508、CE −0.031500；四项全正。
- **RG_SET − MIX_SET**：MRR +0.011865、AUC +0.001893、CE −0.005930；AP −0.003245（略低于 MIX）。
- **RG_SET − RG_RAND**：MRR +0.022838、AUC +0.006356、CE −0.007349；AP +0.000130（基本持平）。响应门控与事件的对应关系有贡献。
- **MIX_SET − MIX_RAND**：MRR +0.042560、AP +0.045923、AUC +0.014851、CE −0.011568；raw 列与事件的对应关系有贡献。
- **RESP_SET − RAW_SET**：全部四项为负；在此 plain 主机上响应输入不优于原始余弦。

## Seed1 复核（CiteSeer，20 训练负例，100 epochs）

| Arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| RAW_SET | 0.831022 | 0.753929 | 0.958096 | 0.126863 |
| RG_SET | 0.831824 | 0.763739 | 0.957082 | 0.128659 |
| RG_RAND | 0.818084 | 0.754265 | 0.954439 | 0.137564 |

- **RG_SET − RAW_SET**：MRR +0.000802、AP +0.009810、AUC −0.001014、CE +0.001796；MRR 基本打平，AUC/CE 略差。seed0 的 +0.0219 MRR 没有复现。
- **RG_SET − RG_RAND**：MRR +0.013740、AP +0.009474、AUC +0.002643、CE −0.008905；四项全正，说明响应门控与事件的对应关系仍有一致贡献。
- 结论：RG_SET 相对“打乱响应”的控制稳定，但相对 RAW_SET 的总体增益不稳定；不能把 RG_SET 作为主候选。

### MIX_SET seed1

| Arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| RAW_SET | 0.831022 | 0.753929 | 0.958096 | 0.126863 |
| MIX_SET | **0.846772** | **0.766784** | **0.963812** | **0.122433** |
| RG_SET | 0.831824 | 0.763739 | 0.957082 | 0.128659 |

- **MIX_SET − RAW_SET**：MRR +0.015750、AP +0.012856、AUC +0.005716、CE −0.004430；四项全正。
- **MIX_SET − RG_SET**：MRR +0.014947、AP +0.003045、AUC +0.006730、CE −0.006225；四项全正。
- **MIX_SET 已 2/2 seeds（seed0、seed1）四项全胜 RAW_SET**；MIX_RAND seed1 已出：0.8251/0.7435/0.9568/0.1296，MIX_SET 四项全胜 MIX_RAND。

### Cora seed0（20 训练负例，100 epochs）

| Arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| RAW_SET | 0.834413 | 0.745983 | 0.957241 | 0.118185 |
| MIX_SET | **0.838919** | **0.753804** | 0.957125 | **0.110825** |
| MIX_RAND | 0.836008 | 0.737983 | 0.949751 | 0.122852 |

- MIX_SET − RAW_SET：MRR +0.004506、AP +0.007821、AUC −0.000116（基本持平）、CE −0.007359；3 胜 1 平，无回退。
- MIX_SET − MIX_RAND：MRR +0.002911、AP +0.015822、AUC +0.007374、CE −0.012027；四项全胜。
- Cora 的 AUC 已接近饱和（0.957），MIX 的增益主要体现在 MRR/AP/CE。

### 当前 MIX_SET 证据汇总

| 数据集/seed | MRR vs RAW | AP vs RAW | AUC vs RAW | CE vs RAW | vs MIX_RAND |
|---|---|---|---|---|---|
| CiteSeer seed0 | +0.010034 | +0.011356 | +0.029925 | −0.007117 | 四项全胜 |
| CiteSeer seed1 | +0.015750 | +0.012856 | +0.005716 | −0.004430 | 四项全胜 |
| Cora seed0 | +0.004506 | +0.007821 | −0.000116 | −0.007359 | 四项全胜 |
| 合计 | 3/3 正 | 3/3 正 | 2/3 正 + 1 平 | 3/3 正 | 3/3 四项全胜 |

MIX_SET 是目前唯一在 2 个数据集、3 个 data-seed 点上对 RAW_SET **没有指标回退**（Cora AUC 持平）且对同容量 MIX_RAND 四项全胜的候选；Cora seeds1–2、PubMed 待跑。

## Query-level paired bootstrap（seed0，10k 重采样，描述性）

| 对比 | 平均 MRR 差 | 95% CI | 好/平/差 |
|---|---:|---|---|
| RG_SET − RAW_SET | +0.021899 | [−0.005927, +0.049792] | 39/167/21 |
| RG_SET − RG_RAND | +0.022838 | [−0.001661, +0.049066] | 32/174/21 |
| MIX_SET − RAW_SET | +0.010034 | [−0.014627, +0.035174] | 30/171/26 |
| **MIX_SET − MIX_RAND** | **+0.042560** | **[+0.013161, +0.071927]** | 46/164/17 |
| RG_SET − MIX_SET | +0.011865 | [−0.010416, +0.034814] | 26/182/19 |

- 只有 **MIX_SET − MIX_RAND** 的 query-level CI 排除 0；说明“raw 两列与事件的对应关系”有可检测贡献。
- MIX_SET − RAW_SET 的点估计为正但 CI 跨 0；RG_SET 与 RAW/RG_RAND 的 CI 也跨 0。227 个 query + 单 seed 不足以宣称稳定优势。
- 需要多 seed/多数据集；不要把 seed0 的点估计写成显著结论。

## 曲线稳定性（seed0）

- **MIX_SET − MIX_RAND**：从 epoch 10 起，MIX_SET 的 MRR/AP/AUC 在大多数评估点高于 MIX_RAND；100 epoch 四项全胜。融合 raw 与 response 的收益较稳定。
- **RG_SET − RG_RAND**：epoch 10–90 两者非常接近，RG_RAND 在 epoch 20/30 的 MRR/AP 甚至更高；只有 epoch 100 的 RG_SET 明显拉开（MRR +0.023）。因此 RG_SET 的最终优势可能是 checkpoint/seed 特定的，不能仅凭 seed0 的 100-epoch 结果宣称门控机制稳定。
- 结论：**MIX_SET 是更稳的下一轮候选**；RG_SET 保留为“响应门控”消融/备选，需多 seed 确认其 100-epoch 优势是否可复现。

## Per-query 行为（seed0，227 个验证 query）

- RG_SET − RAW_SET：**39 个 query 排名变好，167 持平，21 变差**；平均 rank 变化 −0.581。
  - RAW_SET 排名 4–10 的 18 个 query：RG 好 13、差 5，平均 rank −1.444。
  - RAW_SET 排名 11–20 的 14 个 query：RG 好 13、差 1，平均 rank −8.214。
  - RAW_SET 排名 1–3 的 195 个容易 query：RG 好 13、差 15，平均 rank +0.046（基本不变/略差）。
- RG_SET − RG_RAND：32 好、174 持平、21 差；说明响应门控与事件的对应关系有贡献。
- 解释：RG_SET 主要救回 RAW_SET 排名靠后的困难 query，而不是普遍抬高所有 query；这与“响应衡量 witness 重要性”的机制一致。227 个 query 不是独立图样本，需多 seed 确认。

## 解释与边界

1. 这是**跨主机压力测试**，不是论文数字复现；plain NCNC 主机的绝对 MRR 明显低于论文 full host。
2. RESP_SET 的响应特异优势在此主机上不成立，与既有审计“只 AUC 稳定”一致，提示该优势对宿主/训练协议敏感。
3. RG_SET 的结构性假设是“解析删除响应衡量 witness 重要性，原始余弦衡量兼容性”；响应门控保留了强 raw 信号，因此比 response-only 更稳。
4. 当前只有 seed0 + CiteSeer；**不能**据此写跨数据集/跨 seed claim。下一步：CiteSeer seeds1–2、Cora、PubMed、以及 collab full host。
5. 所有结果均为 validation；未打开 test。RG_SET 的 1,176 参数与 RAW_SET 的 1,169 参数差 7 个，MIX 为 1,201；同容量对照已包含。

## 最终更新（2026-10-22 晚）

- **Cora seed2 反向**：RAW_SET 0.853292/0.764433/0.960714/0.107741；MIX_SET 0.830347/0.742461/0.957570/0.112302；MIX 四项全低于 RAW。Cora 三 seed 平均 MIX−RAW：MRR −0.0047、AP 0.0000、AUC −0.0010、CE −0.0034。
- **collab MIX 20ep**：Hits@50 0.62676 < M0 0.63664，secondary-only。
- 因此 MIX_SET 不是稳健候选；RG_SET 也不稳定。响应特征方向停止，论文回到 T1。详见 `PIVOT_DECISION_20261022.md`。

## 当前判断

- **MIX_SET 是首选下一轮候选**（状态 `SCREEN_POSITIVE_NEEDS_MULTI_SEED`）：四项指标全超 RAW_SET，且对 MIX_RAND 的收益跨 epoch 较稳定。
- **RG_SET 是备选/门控消融**：seed0 的 100-epoch MRR/AUC/CE 更高，但对 RG_RAND 的优势在 20–90 epoch 不稳定，需多 seed 判断。
- RESP_SET 从“主方法”降级为“response-only 消融”；若 collab full host 也不支持，则论文主方法需要改写为 MIX_SET 或回到 T1/T2 的旧 L3 证据。
- 目前所有结论仅 CiteSeer seed0；不能写跨数据集/跨 seed claim。
