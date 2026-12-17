# 后续实验结果汇总（2026-10-18）

本文件夹是 2026-10-17 至 2026-10-18 新增实验结果的本地汇总副本。原始归档 `E:\Z\论文与实验完整总结_20261017` 未被修改；模型 checkpoint 仍保留在服务器，未复制到本地。

## 一、最重要的结果：20 epoch test

270 个预声明 20 epoch checkpoint，一次授权 test 评分；10 seeds；canonical 1:20 test candidates。

| 数据集 | 5 epoch 完整模型 | 20 epoch 完整模型 | 20−5 | vs D_COS（20 ep） | vs DSR（20 ep） | vs COUNT（20 ep） |
|---|---:|---:|---:|---:|---:|---:|
| Cora | 0.735255 | **0.815154** | +0.079899 | +0.013252（10/10；Holm 0.0410） | +0.017844（9/10；0.0547） | −0.000229（4/10；n.s.） |
| PubMed | 0.901430 | **0.941374** | +0.039944 | +0.006743（10/10；0.0410） | +0.009097（10/10；0.0410） | +0.000329（6/10；n.s.） |
| CiteSeer | 0.885437 | **0.912040** | +0.026603 | +0.010162（10/10；0.0410） | +0.026791（10/10；0.0410） | +0.001185（6/10；n.s.） |

- 20−5 epoch 全部 10/10，Holm p=0.0293。
- I3 对 D_COS 在三个 test 数据集上均 10/10、Holm 0.0410。
- 完整模型对 DSR 在 Cora 为 9/10、Holm 0.0547（不显著）；PubMed/CiteSeer 10/10、Holm 0.0410。
- COUNT_CONTEXT 与完整模型基本等价；I1 仍非必要。后续零训练 attribution 进一步确认：完整 token 相对 count/coverage 没有可复现的总体增量（见 `13_I1_ATTRIBUTION_20261018/`）。
- 同容量 ROUTER_SHUFFLE_CONTEXT / GLOBAL_CAP_CONTEXT 与完整模型差异均不显著；I2 仍应写成融合架构，而不是已证实的路由机制。
- 完整模型 20 epoch test 高于 LPFormer 100 epoch 参考（0.753097/0.906113/0.852296）在三个数据集上；但预算 20 vs 100、PPR/masking/CE 约定不同，不是 equal-compute 优势。

## 二、CN / AA / RA test

确定性、只用训练邻接、无种子、一次评分；CE 是 raw-score logistic loss，不是校准概率。

| 数据集 | CN | AA | RA |
|---|---:|---:|---:|
| Cora | 0.468820 | 0.481154 | 0.480205 |
| PubMed | 0.344143 | 0.345482 | 0.345369 |
| CiteSeer | 0.401002 | 0.402467 | 0.402467 |

结果远低于 20 epoch 完整模型；外部 test 参考现在是 LPFormer + 确定性 CN/AA/RA。NCN 仍为 validation-only。

## 三、20 epoch validation 与容量匹配

- 完整模型 20 epoch validation MRR：0.822200 / 0.944141 / 0.917796；5 epoch 为 0.734278 / 0.907353 / 0.886435。
- 20 epoch validation 中完整模型对 DSR +0.034880/+0.007711/+0.029313（10/10；Holm 0.0293）；对 D_COS +0.013159/+0.005235/+0.011337（CiteSeer Holm 0.082）。
- CAP20：完整模型 − ROUTER_SHUFFLE_CONTEXT = +0.003251/+0.001062/+0.002442（7/10, 7/10, 6/10；Holm 0.102/0.199/0.223）；完整模型 − GLOBAL_CAP_CONTEXT = +0.003700/+0.002563/+0.008103（7/10, 8/10, 9/10；Holm 0.223/0.059/0.059）。均不显著。

## 四、文件结构

| 文件夹 | 内容 |
|---|---|
| `01_BUDGET20_20epoch_validation/` | 210 个 20 epoch validation run（7 arms × 3 数据集 × 10 种子）；`reports/` 含六指标、配对统计和报告；`training/` 含每个 run 的 result.json 与 epoch-5/20 评分 NPZ；协议与 20 epoch 汇总 |
| `02_CAP20_capacity_routing/` | 60 个容量匹配路由 run（ROUTER_SHUFFLE_CONTEXT / GLOBAL_CAP_CONTEXT）；reports 与逐 run 结果 |
| `03_TEST20_20epoch_test/` | 270 个 20 epoch test 结果；`test/` 含每个 checkpoint 的 result.json 与 scores.npz；`reports/` 含 test 六指标、21 项配对统计、20−5 test 对比；授权与 checkpoint manifest |
| `04_CLASSICAL_TEST_CN_AA_RA/` | CN/AA/RA test 的 9 个确定性结果、scores.npz、报告与授权 |
| `05_paper_analysis/` | per-query 统计、B2 vs B3 探索性检验、LPFormer validation budget、外部基线审计 |
| `06_V4_2_manuscript/` | V4.2 英文工作稿、revision notes、图/表、LPFormer/外部基线分析 |
| `07_run_audit_records/` | 本轮启动、预检、状态、失败重试与审计记录 |
| `08_REVIEW_AND_PAPER_V4_3/` | 审稿式自查、V4.3 工作稿、verified test20 表、引用/QA |
| `09_BUDDY_BASELINE_20261018/` | BUDDY 20/100 epoch 外部基线、per-seed、协议与检索记录 |
| `10_BUDDY论文修订V4_4/` | 加入 BUDDY 后的 V4.4 工作稿与外部比较表 |
| `11_REVIEWER_DRIVEN_COMPLETION_20261018/` | reviewer-driven 补充实验、I1×I2 factorial、V4.5 工作稿 |
| `12_SEAL_PILOT_20261018/` | **SEAL-style pilot (non-official recipe, validation only)**；工程记录，**不支持 SEAL 性能结论** |
| `13_I1_ATTRIBUTION_20261018/` | 零训练 I1 rank/count attribution；总体无增量，Cora-only T=0/T>0 符号翻转 |
| `14_LINKMOE_ROUTING_20261018/` | Link-MoE-style gate vs DSR router；balanced gate 在 Cora/PubMed 超过 DSR_JOINT、CiteSeer 持平；I2 路由非必要 |

## 五、完整性

- `result.json` 总计 549 个：BUDGET20 210 + CAP20 60 + TEST20 270 + classical 9。
- validation 评分 NPZ 540 个（210×2 + 60×2）；test/classical scores NPZ 279 个（270 + 9）。
- 20 epoch test：270 个唯一 checkpoint；test positive/negative 哈希与原始正式 test 一致；全部 finite；无 test 结果选择。
- CAP20：60 个唯一 checkpoint；所有 run 的初始化、schedule 前 5 epoch、trace parity 通过；ROUTER_SHUFFLE_CONTEXT 的 epoch-5 validation 与 08 参考一致。
- CN/AA/RA：训练邻接只用于特征；test 标签只用于指标；无调参。

## 六、边界（必须和结果一起引用）

- 20 epoch 负采样是 **固定候选总体扩展**（前 5 epoch 冻结，epoch 6–20 从冻结负例池重采样），不是原生 20 epoch 重新采样。
- 20 epoch test 是原始正式 test 的 **复用**，不是新的盲测；所有结果按预声明 checkpoint 评分，无结果选择。
- 5 epoch test 仍是原始冻结协议；5 和 20 epoch 分开报告，不能混排。
- 种子是固定图上的优化重复，不是独立图样本。
- CN/AA/RA 是确定性启发式，无种子 SD；raw-score CE 不是校准概率。
- I1 attribution 是零训练、validation-only 的事后分析；T=0/T>0 分层与 rank 相关均为探索性，Cora-only 符号翻转不能推广。
- SEAL pilot 是非官方配方的工程/附录记录；其数值不支持 SEAL 性能结论，也不能与 100 epoch BUDDY/LPFormer 作 equal-compute 比较。
- Link-MoE 路由比较是 validation-only router swap，不是官方 Link-MoE baseline；balanced gate 是 post-hoc、rich inputs、1,507 params 的诊断，secondary contrasts 为 exploratory。
- I2 的 candidate router 不具备独特/必要优势；I2 只能写成具体 joint residual-fusion 架构，不能写成新路由机制。
- V4.2/V4.3/V4.4/V4.5 均为工作稿，不是投稿 PDF；正式写作尚未开始。

## 七、I1 attribution 与 SEAL pilot 标记（2026-10-18 晚）

### I1 rank/count attribution（零训练，validation-only）

- 问题：完整 R-HSPE token 编码相对 count/coverage 替代是否真有增量？
- 回答：**没有可复现的总体增量。** 20 epoch ΔMRR `+0.003163/+0.000461/+0.000054`，三个 95% CI 全部跨 0；5 epoch `−0.002137/−0.002953/−0.009247`，PubMed/CiteSeer 的 query bootstrap CI 排除 0（描述性负结果）。
- 唯一清晰异质性：Cora 的 T=0 / T>0 符号翻转（T=0 `−0.0305`，T>0 `+0.0171`）；PubMed/CiteSeer 不出现；T>0 内部没有 rank 多样性剂量反应。
- 结论：I1 不能写成“已证实的性能必要性”；保留 V4.5 现有负面表述，定位为 rank-aware 表示/分析贡献 + Cora-specific 条件性诊断。见 `13_I1_ATTRIBUTION_20261018/`。

### SEAL-style pilot（固定标签）

- 标签：`SEAL-style pilot (non-official recipe, validation only)`。
- **不支持 SEAL 性能结论**；不得放入主文外部基线表，不得据此声称“SEAL 弱于/强于本方法”。
- 30/30 run 完成；validation only、无 test、无新 split。当前决定：暂不重跑。见 `12_SEAL_PILOT_20261018/`。

### Link-MoE 路由比较（validation-only，10 seeds）

- 问题：DSR 的 6 维 candidate router 是否比 Link-MoE-style pair-conditioned gate 更好？
- 回答：**没有独特路由优势。** 冻结 B3 host+R/G/P 上，balanced-loss + rich-input 的 Link-MoE-style gate：Cora **0.818216 vs DSR_JOINT 0.787320**（10/10）；PubMed **0.940672 vs 0.936430**（9/10）；CiteSeer **0.888015 vs 0.888483**（n.s.）。
- 10× negative loss（Link-MoE 原配方）使 gate 塌缩到 G/P，三个数据集都 ≈ FIXED；balanced loss 才真正使用 R/G/P。
- 归因：loss 决定性；rich inputs 重要（6 维 DSR context 在 CiteSeer 仍低 0.0241）；capacity 有帮助但非唯一；expert 残差高度相关（R-G 0.78–0.97）。
- I2 写法：不能主张 routing novelty/necessity；保留“joint residual-fusion 在 PubMed/CiteSeer 相对 fixed 有条件增益、Cora 无增益”的窄结论，并披露 Link-MoE 重叠。见 `14_LINKMOE_ROUTING_20261018/`。

## 八、服务器路径

- `/home/ubuntu/DCDLP-main/BUDGET20_20261017/`
- `/home/ubuntu/DCDLP-main/CAP20_20261017/`
- `/home/ubuntu/DCDLP-main/TEST20_20261018/`
- `/home/ubuntu/DCDLP-main/CLASSICAL_TEST_20261018/`
- `/home/ubuntu/DCDLP-main/PAPER_SEAL_BASELINE_20261018/`
- `/home/ubuntu/DCDLP-main/I1_ATTRIBUTION_20261018/`
- `/home/ubuntu/DCDLP-main/LINKMOE_ROUTING_20261018/`

服务器保留全部 checkpoint；本文件夹只包含结果、评分 NPZ、协议、报告和论文材料。
