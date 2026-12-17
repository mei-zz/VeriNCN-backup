# Link-MoE router-swap record（2026-10-18，validation-only）

## 一句话结论

**DSR 的 candidate router 不是独特、必要的路由机制。** 在冻结的 B3 host + R/G/P experts 上，一个 Link-MoE-style post-hoc gate 在 balanced loss + rich inputs 下，Cora/PubMed 超过 DSR_JOINT，CiteSeer 持平。I2 应改写为具体的 joint residual-fusion 架构，并披露 Link-MoE 重叠；不能主张 routing novelty 或 routing necessity。

## 关键数字（MRR，10 seeds，validation）

| Arm | Cora | PubMed | CiteSeer |
|---|---:|---:|---:|
| DSR_JOINT | 0.787320 | 0.936430 | 0.888483 |
| FIXED | 0.789156 | 0.928510 | 0.857232 |
| DSR_POSTHOC_BAL（6 维 context） | 0.800006 | — | 0.864352 |
| LM_GATE_S_BAL（rich inputs，small） | 0.810077 | — | 0.880153 |
| **LM_GATE_W_BAL（rich inputs，wide）** | **0.818216** | **0.940672** | **0.888015** |
| LM_GATE_W（Link-MoE 10× neg） | 0.785942 | 0.926641 | 0.859543 |

- DSR_JOINT − FIXED：Cora −0.001835（n.s.）；PubMed +0.007920（10/10，Holm 0.0352）；CiteSeer +0.031251（10/10，Holm 0.0352）。
- LM_GATE_W_BAL − DSR_JOINT：Cora +0.030895（10/10）；PubMed +0.004242（9/10）；CiteSeer −0.000469（n.s.）。Secondary/exploratory，但方向跨三个数据集一致。
- 10× negative loss 使 gate 塌缩到 G/P；balanced loss 才真正使用 R/G/P 组合。10× gate 在三个数据集上都 ≈ FIXED。

## 归因

1. **Loss 是决定性的**：10× → balanced 在 Cora +0.0323、PubMed +0.0140、CiteSeer +0.0285。
2. **Rich inputs 重要**：balanced 6 维 DSR context 在 CiteSeer 仍低于 DSR_JOINT（−0.0241，0/10）；rich-input wide gate 才追平。
3. **Capacity 有帮助但非唯一**：small balanced gate 已在 Cora 超过 DSR_JOINT（+0.0228），CiteSeer 仍低（−0.0083）；wide gate 才追平。
4. **DSR_JOINT router 本身是 diverse 的**（Cora/PubMed/CiteSeer 熵约 1.00/0.93/0.54），不是塌缩；但其增益可被 prior-art-style gate 复现/超过，说明 joint training 不是唯一路径，6 维 context/83 参数是限制。
5. **Expert 残差高度相关**（R-G 0.78–0.97），mixture 的互补性有限；Cora 上 fixed/G-only 已与 DSR_JOINT 持平。

## I2 写法决策

- 不写“candidate routing 是我们的创新”或“DSR router 必要/优于 prior-art gating”。
- 保留的窄结论：DSR_JOINT 相对 fixed fusion 在 PubMed/CiteSeer 有显著增益，Cora 无增益；I2 是**具体 joint residual-fusion 架构**，router 是可替换的设计选择。
- 若要保留 I2 作为 positive module：写成 “jointly trained residual fusion”，并报告 Link-MoE-style balanced gate 作为 competitive alternative；Cora/PubMed 上它更强这一点必须保留。
- 最强正向证据仍是 I3（context contrast）与 20 epoch 预算效应；I1 null/conditional；I2 conditional architecture result。

## 文件

| 文件 | 内容 |
|---|---|
| `LINKMOE_ANALYSIS_ZH.md` | 完整分析、对比、归因、I2 写法结论 |
| `SUMMARY.md` / `SUMMARY.json` | 10-seed 汇总、37 个 seed/query contrasts、gate 权重 |
| `PROTOCOL.md` | 冻结协议 |
| `linkmoe_routing.py` | gate 实现与运行 |
| `summarize.py` | 汇总与配对统计 |
| `dsr_weights.py` / `dsr_weights.log` | DSR_JOINT validation 权重诊断 |
| `results_json/results/.../result.json` | 30 个 per-seed 结果（原始 score NPZ 在服务器） |

服务器：`/home/ubuntu/DCDLP-main/LINKMOE_ROUTING_20261018/`

## 边界

- Validation only；无 test、无新 split；20-epoch fixed-candidate-pool B3 checkpoint。
- Balanced gate 是 post-hoc、rich inputs、1,507 params，不是官方 Link-MoE baseline；10× loss 是 Link-MoE 配方，balanced 是诊断。
- Secondary balanced contrasts 是看到 10× collapse 后追加的 exploratory family，未纳入 primary Holm；方向跨数据集一致。
- Seeds 是固定图上的优化重复；query-level CI 描述性（shared negatives）。
- 本记录不修改 V4.5；正式写作仍待用户决定。
