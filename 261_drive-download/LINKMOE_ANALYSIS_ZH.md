# Link-MoE router swap — 最终结果分析（2026-10-18）

Validation only；10 seeds；无 test、无新 split。所有 arms 共用冻结的 B3 20-epoch host + R/G/P experts，只训练路由权重。

## 1. 最终 MRR（mean ± SD，10 seeds）

| Arm | Cora | PubMed | CiteSeer |
|---|---:|---:|---:|
| HOST（无结构残差） | 0.750178 ± 0.029902 | 0.902309 ± 0.010264 | 0.833074 ± 0.020573 |
| DSR_JOINT（现有联合 router） | 0.787320 ± 0.021165 | 0.936430 ± 0.002669 | 0.888483 ± 0.009069 |
| FIXED（1/3） | 0.789156 ± 0.020736 | 0.928510 ± 0.003441 | 0.857232 ± 0.011818 |
| DSR_POSTHOC（6 维 context，10× neg） | 0.786564 ± 0.018116 | 0.926850 ± 0.004537 | 0.855635 ± 0.010386 |
| DSR_POSTHOC_BAL（6 维 context，balanced） | 0.800006 ± 0.017056 | — | 0.864352 ± 0.010441 |
| LM_GATE_S（rich inputs，10× neg） | 0.787320 ± 0.018526 | 0.926075 ± 0.005650 | 0.858378 ± 0.011116 |
| LM_GATE_W（rich inputs，10× neg） | 0.785942 ± 0.019142 | 0.926641 ± 0.003833 | 0.859543 ± 0.012117 |
| LM_GATE_S_BAL（rich inputs，balanced） | 0.810077 ± 0.014239 | — | 0.880153 ± 0.009181 |
| **LM_GATE_W_BAL（rich inputs，balanced）** | **0.818216 ± 0.017057** | **0.940672 ± 0.002101** | **0.888015 ± 0.007750** |

注：PubMed 的 `DSR_POSTHOC_BAL` / `LM_GATE_S_BAL` 未运行（PubMed balanced run 使用的是较早脚本）；Cora/CiteSeer 的完整 ablation 已运行。`LM_GATE_W_BAL` 在三个数据集上都有。

## 2. 关键配对对比（seed-level，10 seeds）

### 预声明 primary（Holm over 18 tests）

| Dataset | A − B | Delta | Wins | 95% CI | exact p | Holm |
|---|---|---:|---:|---|---:|---:|
| Cora | DSR_JOINT − FIXED | −0.001835 | 4/10 | [−0.006423, +0.003108] | 0.4785 | 1.0000 |
| PubMed | DSR_JOINT − FIXED | **+0.007920** | 10/10 | [+0.006122, +0.009683] | 0.0020 | **0.0352** |
| CiteSeer | DSR_JOINT − FIXED | **+0.031251** | 10/10 | [+0.026454, +0.035827] | 0.0020 | **0.0352** |
| PubMed | LM_GATE_W(10×) − DSR_JOINT | −0.009789 | 0/10 | [−0.012577, −0.007066] | 0.0020 | 0.0352 |
| CiteSeer | LM_GATE_W(10×) − DSR_JOINT | −0.028941 | 1/10 | [−0.036353, −0.019581] | 0.0039 | 0.0586 |
| Cora | LM_GATE_W(10×) − DSR_JOINT | −0.001379 | 5/10 | [−0.011692, +0.008110] | 0.7988 | 1.0000 |

结论：DSR_JOINT 相对 fixed fusion 在 **PubMed/CiteSeer** 显著更好，在 **Cora** 不显著。Link-MoE 原始 10× negative loss 的 gate 在 PubMed/CiteSeer 明显差于 DSR_JOINT。

### Balanced-loss 诊断（post-hoc secondary，未纳入 primary Holm）

| Dataset | A − B | Delta | Wins | 95% CI | exact p |
|---|---|---:|---:|---|---:|
| Cora | **LM_GATE_W_BAL − DSR_JOINT** | **+0.030895** | 10/10 | [+0.019693, +0.042965] | 0.0020 |
| PubMed | **LM_GATE_W_BAL − DSR_JOINT** | **+0.004242** | 9/10 | [+0.002152, +0.006555] | 0.0059 |
| CiteSeer | LM_GATE_W_BAL − DSR_JOINT | −0.000469 | 6/10 | [−0.005264, +0.004314] | 0.8887 |
| Cora | DSR_POSTHOC_BAL − DSR_JOINT | +0.012685 | 10/10 | [+0.008661, +0.017066] | 0.0020 |
| CiteSeer | DSR_POSTHOC_BAL − DSR_JOINT | −0.024132 | 0/10 | [−0.029386, −0.018103] | 0.0020 |
| Cora | LM_GATE_S_BAL − DSR_JOINT | +0.022757 | 9/10 | [+0.014811, +0.029541] | 0.0039 |
| CiteSeer | LM_GATE_S_BAL − DSR_JOINT | −0.008331 | 2/10 | [−0.012846, −0.003538] | 0.0176 |
| Cora | LM_GATE_W_BAL − DSR_POSTHOC_BAL | +0.018210 | 9/10 | [+0.009982, +0.028370] | 0.0039 |
| CiteSeer | LM_GATE_W_BAL − DSR_POSTHOC_BAL | +0.023663 | 10/10 | [+0.020213, +0.027248] | 0.0020 |

结论：balanced loss 下，rich-input Link-MoE-style gate 在 **Cora 和 PubMed 显著超过** DSR_JOINT，在 **CiteSeer 持平**。即使对这三个数据集做 Holm（3 tests），Cora/PubMed 仍然显著（约 0.006/0.018）；但该 family 是看到 10× collapse 后追加的，必须标注为 exploratory。

## 3. 归因：loss、inputs、capacity

### 3.1 Negative loss 是决定性的

10× negative loss（Link-MoE 原配方）使 gate 接近 one-hot / 塌缩：

| Dataset | LM_GATE_W(10×) | LM_GATE_W_BAL | Δ(balanced − 10×) |
|---|---:|---:|---:|
| Cora | 0.785942 | 0.818216 | **+0.032274** |
| PubMed | 0.926641 | 0.940672 | **+0.014031** |
| CiteSeer | 0.859543 | 0.888015 | **+0.028472** |

10× gate 在三个数据集上都 ≈ FIXED，不能超过 DSR_JOINT；balanced gate 在 Cora/PubMed 超过 DSR_JOINT。gate 权重熵：10× 为 0.006–0.027（Cora/PubMed），balanced 为 0.046–0.053；10× 基本塌缩到 G/P，balanced 才真正使用 R/G/P 的组合。

### 3.2 Rich inputs 重要

同为 balanced loss：

| Dataset | DSR_POSTHOC_BAL（6 维 DSR context，83 params） | LM_GATE_W_BAL（pair summary + 12 structural，1,507 params） | Δ |
|---|---:|---:|---:|
| Cora | 0.800006 | 0.818216 | **+0.018210**（9/10） |
| CiteSeer | 0.864352 | 0.888015 | **+0.023663**（10/10） |

在 CiteSeer，6 维 context + balanced loss 仍显著低于 DSR_JOINT（−0.024132，0/10）；只有 rich-input gate 才能追平 DSR_JOINT。说明 DSR 的 6 维 context 本身不足以表达 Link-MoE-style gate 所需的 pair/结构信息。

### 3.3 Capacity 有影响，但不是唯一因素

LM_GATE_S_BAL（187 params）vs LM_GATE_W_BAL（1,507 params）：

| Dataset | S_BAL | W_BAL | Δ(W−S) |
|---|---:|---:|---:|
| Cora | 0.810077 | 0.818216 | +0.008139 |
| CiteSeer | 0.880153 | 0.888015 | +0.007862 |

Small balanced gate 已在 Cora 超过 DSR_JOINT（+0.022757，9/10），但在 CiteSeer 仍低于 DSR_JOINT（−0.008331，2/10）；wide gate 才追平。Capacity 帮助 close the gap，但 rich inputs 是主要因素。

### 3.4 DSR_JOINT router 本身是 diverse 的

DSR_JOINT 的 validation 权重（10 seeds 平均）：

| Dataset | R/G/P mean weights | mean max | mean entropy |
|---|---|---:|---:|
| Cora | 0.328 / 0.411 / 0.261 | 0.495 | 1.002 |
| PubMed | 0.235 / 0.315 / 0.450 | 0.534 | 0.931 |
| CiteSeer | 0.226 / 0.626 / 0.148 | 0.773 | 0.540 |

联合训练的 DSR router 不是塌缩的；它在 PubMed/CiteSeer 确实学到了 candidate-specific 的混合。但其增益可以被 balanced-loss、rich-input 的 post-hoc Link-MoE-style gate 复现/超过，说明 **joint training 不是唯一路径**，DSR 的 6 维 context/83 参数限制了它。

### 3.5 Expert 残差高度相关

R-G / R-P / G-P 平均相关：

| Dataset | R-G | R-P | G-P |
|---|---:|---:|---:|
| Cora | 0.899 | 0.665 | 0.757 |
| PubMed | 0.776 | 0.660 | 0.841 |
| CiteSeer | 0.968 | 0.793 | 0.760 |

三个结构 expert 高度相关；mixture 的可用互补性有限。这解释了为什么 10× gate 容易塌缩到单专家，也解释了为什么 fixed fusion 在 Cora 已经和 DSR_JOINT 持平。

## 4. 对 I2 写法的直接结论

**DSR 的 candidate router 不是一个独特、必要的路由机制。**

- Link-MoE 已经占据“pair-conditioned expert gating”这一 prior art；本实验进一步显示，一个 Link-MoE-style gate 在 balanced loss + rich inputs 下可以在 Cora/PubMed 超过 DSR_JOINT，在 CiteSeer 持平。因此 I2 不能写成“新的路由机制”或“路由必要性”。
- 仍然成立的窄结论：
  1. DSR_JOINT 相对 fixed fusion 在 PubMed/CiteSeer 有显著增益（10/10，Holm 0.0352），Cora 无增益；
  2. 该增益依赖**联合训练 + 具体 residual-fusion 组合**，但 router 本身可以被 prior-art-style gate 替换/超过；
  3. I2 应写成“具体的 joint residual-fusion 架构（NCNC + R/G/P + 小 router）”，并明确披露 Link-MoE 重叠；router 是设计选择，不是创新点。
- 不建议的写法：
  - “candidate routing is our novelty”；
  - “DSR router is necessary / superior to fixed fusion” without dataset qualification；
  - “Link-MoE is weaker” —— 本实验不是官方 Link-MoE baseline，不能得出这个结论。
- 如果要保留 I2 作为 positive module，最诚实的表述是：**jointly trained residual fusion** 在 PubMed/CiteSeer 有条件增益；Cora 上 fixed/G-only 已经足够；Link-MoE-style gate 是 competitive alternative，且 balanced-loss 版本在 Cora/PubMed 更强。
- 论文当前最强的正向证据仍是 **I3（context contrast）** 与 **20 epoch 预算效应**；I1 是 null/conditional；I2 是 conditional architecture result，router replaceable。

## 5. 边界

- Validation only；`test_accessed=false`；无新 split。
- 基座是 BUDGET20 20-epoch fixed-candidate-pool B3 checkpoint，不是原生 20-epoch 重采样。
- Balanced gate 是 post-hoc、rich inputs、1,507 params；不是官方 Link-MoE baseline。10× loss 是 Link-MoE 配方；balanced loss 是诊断。
- 10× gate 的塌缩与 balanced gate 的增益都是在本实验的 frozen B3 experts + training-only gate pool 下观察到的；不能外推为 Link-MoE 的普遍性能。
- Seeds 是固定图上的优化重复；query-level CI 是描述性的（shared negatives）。
- Secondary balanced contrasts 是看到 10× collapse 后追加的 exploratory family，未纳入 primary Holm；但方向在三个数据集上一致（Cora/PubMed 胜，CiteSeer 平）。

## 6. 结果文件

- 服务器：`/home/ubuntu/DCDLP-main/LINKMOE_ROUTING_20261018/`
  - `results/{dataset}/seed_{seed}/result.json`
  - `results/{dataset}/seed_{seed}/validation_scores_{arm}.npz`
  - `SUMMARY.md`, `SUMMARY.json`
  - `logs/`
- 本地分析副本：`E:/Z/后续实验结果_20261018/14_LINKMOE_ROUTING_20261018/`
- 协议/代码：`PROTOCOL.md`, `linkmoe_routing.py`, `summarize.py`, `dsr_weights.py`
