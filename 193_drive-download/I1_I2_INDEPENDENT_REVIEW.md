# L1／L2 独立证据审查

日期：2026-10-22；审查角色：独立组件审稿人。工作区 DCDLP-main。目标按 Q2/Q3 期刊的可解释、可复现贡献判断，不要求每个数据集、每个指标全面显著。本文先独立阅读旧报告、源代码和数值 CSV，未阅读本轮其他 agent 的新稿。无训练、无 SSH、无 test 数据加载或重新评分、无论文及历史结果修改。

## Part 1 [Manuscript Quality Diagnosis]

### Summary

**L1 和 L2 都可保留为具体方法设计，其中 L1 有新宿主中的条件性排序收益，L2 有更明确的语义条件融合性能证据；二者尚不能包装为两个已证实不可替代的信息机制。** 早期 STATE.json 的“L1 完全无增量／L2 只有无证路由”不是当前完整状态；后续 18–20 和 22 实验确实增加了正向证据，但强解释仍受 count、sum、shuffle 对照限制。

### 审查依据与数值复核

- 读取 `13_I1_ATTRIBUTION_20261018`、`14_LINKMOE_ROUTING_20261018`、15–20 的完整报告；直接重算 18、20 的 `reports/ALL_PER_SEED.csv` 配对差值及种子胜数，不只采信交接结论。
- 检查本地代码 `L2_JOINT_OPTIMIZATION_20261019/runner.py`、`L2_COMPONENT_ABLATION_20261019/runner.py`、`L1_IN_NEW_FUSION_20261019/runner.py` 的实际 arm 和参数口径。
- 阅读 V34A 已纠正 `FINAL_REPORT.md` 与 `03_CONTROLS/ACTIVE_CAPACITY_AUDIT.json`。旧 `GENERATED_PRE_RANK_AUDIT` 版本不作为结论依据。
- 22 及统一数据包的已完成 test 结果仅引用既有汇总；没有载入 test 输入或 scores 进行再分析。
- 旧 `CODEX_HANDOFF_20261019/STATE.json` 混有后来更新的 L3 与更早的 L1/L2 状态，应按有日期的实验记录解释，不能当作单一当前真相。

## L1：R-HSPE

### 当前设计与真正区别

从训练图生成星形超边，对候选端点相关的超边对编码 rank／size token；6→8 编码、mean/max 池化、token/support count 上下文、标量残差。声明 75 参数，原结构 3 个输入通道恒零，原始审计记为 51 个结构活跃参数。此差异在 20 的新宿主 count 替换代码中也明确保留。

它是**原图生成的候选结构表示**。V34A 更正后记录：Cora、PubMed、CiteSeer 的 train/discovery/confirmation 共 9 个缓存、524,802 个候选的独立 source token 与 weighted-projection token SHA256 完全匹配。原先 `rank_reconstruction_exact=false` 是报告生成程序错把训练结果比较当成特征重建比较。正确结论：rank token 可由该加权图表示精确恢复。仍可能比特定 CN/AA/RA/count 等低阶摘要丰富，但不能声称获得原始图所没有的原生超图信息。

### 原有不利证据确实存在

旧 D_CONTEXT 宿主、10 个 seed、20 epoch validation：FULL−COUNT MRR 为 Cora +0.003163、PubMed +0.000461、CiteSeer +0.000054，区间跨 0；5 epoch 三份数据的平均差值都负。旧 20 epoch test 的 FULL−COUNT 也接近零。这限制“普遍必要性”，但不是证明所有宿主均不可用。

Cora 旧宿主 T>0 子群 +0.017110、9/10 种子正向值得保留为诊断；T=0 负向，以及 count 标准化在零处非零的差别，意味着不能把这个分层直接写成 token 信息的因果解释。

### 后续强化证据改变了“完全无用”的判断

新 CONTRAST_JOINT 宿主，3 个种子、20 epoch validation，CSV 重算如下。正值表示 FULL 更好；CE 负值更好。

| 数据集 | FULL−COUNT MRR | 胜数 | FULL−NO_R MRR | 胜数 | FULL−COUNT AP | FULL−COUNT AUC |
|---|---:|---:|---:|---:|---:|---:|
| Cora | +0.001121 | 2/3 | +0.004912 | 3/3 | +0.006625（2/3） | −0.001271（0/3） |
| PubMed | +0.000732 | 1/3 | −0.001463 | 0/3 | +0.002356（2/3） | +0.000101（1/3） |
| CiteSeer | +0.008971 | 2/3 | +0.006315 | 2/3 | +0.003667（1/3） | −0.000242（2/3） |

重要分布：CiteSeer FULL−COUNT MRR 的三个差值是 **+0.029089、−0.006759、+0.004582**。这支持“部分设置有用”，但平均值主要受 seed0 的较大改善推动，不能写成三个种子稳定重复。Cora 的 AUC 则三种子均低于 count。5 epoch 三数据集仍均值偏向 COUNT，说明需要明确预算。

新 count 模型 2→6→7→1 也是 75 个声明参数，但原 R 为 51 个结构活跃参数，因此是**声明容量匹配**，不是有效函数类完全相等。新宿主 NO_R 删除的是残差分支，router 仍保留相关结构统计，不等于删除全部 L1 信息。

### 可以／不可以支撑的主张

**可以：**轻量候选结构编码；比计数更细的表达；在新融合宿主的部分数据和排序／AP 指标上有收益，尤其 CiteSeer 20 epoch 的平均 MRR。对目标期刊可作为系统的具体编码设计及有边界的表示贡献。

**不可以：**原图不可恢复的原生超图信息；R 必不可少；full token 跨数据／预算全面优于 count；75 个参数全部有效；原旧宿主 test 的结果等价于当前 RESP_SET 宿主下 L1 的最终消融。

**当前状态：RETAINED_CONDITIONAL_REPRESENTATION_CONTRIBUTION。** 不是删除 L1，也不是“已充分证实的第一主创新”。

## L2：语义条件多源结构残差融合

### 当前设计与实际变化

当前保留的是 `CONTRAST_JOINT`，不是旧 83 参数 DSR router。语义支路 11→16→16、结构支路 12→16→16、拼接后 32→16→3 softmax；router 1,523 参数，R/G/P 三分支 225、历史独立 L3 33，共新增 1,781 参数。旧 full 共新增 341；直接赢旧 full 不能排除容量和更丰富输入。

18 的 RICH／SUM／SHUFFLE 均使用相同 1,523 参数 router、共同初始化和配对负例／RNG 轨迹。RICH 将指定 contrast 输入换成重复 cosine，SUM 换为 q+b，SHUFFLE 在结构／cosine 桶内打乱 r 的对应。其余语义和结构输入仍存在，所以 SHUFFLE 不是打乱整个模型，也不是无语义版本。

### 十种子、20 epoch validation 的独立重算

| 数据集 | CONTRAST−旧 FULL MRR | −RICH MRR | −SUM MRR | −SHUFFLE MRR |
|---|---:|---:|---:|---:|
| Cora | +0.008494（9/10） | +0.001190（7/10） | +0.001417（8/10） | +0.000931（6/10） |
| PubMed | +0.003042（8/10） | +0.000401（8/10） | −0.000295（5/10） | −0.000289（4/10） |
| CiteSeer | −0.003214（2/10） | +0.001871（5/10） | +0.000902（6/10） | −0.000622（5/10） |

不是只有 MRR：Cora CONTRAST−RICH **AP +0.001383、AUC +0.000464，均 9/10 正向**；−SUM AP +0.001752、AUC +0.000422，均 8/10。可作为 Cora 上更一致的辅助支持，不需要声称所有指标都优。

同样必须说明新种子 3–9 的证据：CONTRAST−RICH MRR 分别 **+0.000423（4/7）、−0.0000316（5/7）、−0.000362（3/7）**。十种子总均值的正向不能表述为三个数据集都在扩展种子上重现。PubMed 5 epoch 对 rich/sum/shuffle 的差值较好（+0.001862/+0.001982/+0.001257），但那是单独的预算结果，不能混为 20 epoch 或用来事后挑 test epoch。

### 组件与系统支持

19 的 20 epoch FULL−NO_G MRR：Cora +0.007453（3/3）、PubMed +0.001646（3/3）、CiteSeer +0.004938（2/3）。FULL−NO_P：+0.002872（3/3）、−0.000037（2/3）、+0.000815（2/3）。说明图残差支路有用，路径支路较弱且条件化。删除分支同时减少参数，相关统计仍留在 router，不能据此证明独立来源必要性。

22 既有授权 20 epoch test（10 seeds）新版完整模型 MRR **0.815921/0.944374/0.913367**，比旧完整模型 **+0.000768/+0.003000/+0.001327**；PubMed 10/10 正向。它支持后续 L2 版本有实用增益。但两者容量不同，而且当前 test 对应旧 33 参数 L3，不能拿来充当现有 RESP_SET／角色增强系统 test。

14 的 Link-MoE 风格 router swap 是重要反证：旧 DSR 的 joint 对 fixed 在 PubMed/CiteSeer 有正向，但 balanced adapted LM_GATE_W 在 Cora/PubMed 可优于旧 DSR，在 CiteSeer相近。该记录不等于完整官方 Link-MoE 公平复现，也不等于当前新 router 已败给官方完整模型；它说明不能把 MoE、语义门控、负例平衡当独有原理。

### 可以／不可以支撑的主张

**可以：**一个具体的语义条件多源结构残差融合架构；对原小门控及部分同容量控制存在性能增量；Cora 的 AP/AUC 和部分 MRR、PubMed 的系统 test 改善值得保留。面向 Q2/Q3，可作为架构贡献，不因部分 null 删除。

**不可以：**增益已唯一归因于真实候选 r 对应；shuffle 或 sum 机制均被排除；超越所有融合方法；首次提出混合专家／语义门控；单凭整个系统赢 NCNC 或外部模型就证明 router 必要。

**当前状态：RETAINED_SCOPED_ARCHITECTURE_AND_PERFORMANCE_CONTRIBUTION；路由特异性机制仍 UNRESOLVED。**

### Current Strengths

1. 后续强化不是纯改名称：新 gate 结构、配对多种子、count／sum／shuffle／源删除对照都有代码和记录。
2. 两组件都存在应保留的局部收益，且 L2 的 Cora AP/AUC 与 PubMed test 改善比最早摘要更有说服力。
3. 负结果已充足，足以限定“图派生表示＋语义条件融合”的真实贡献，避免把模型说明依赖于三个不可替代创新的强叙述。

### Major Risks

- **高：把系统领先分摊给三个模块。** NCNC 强宿主、原语义、图统计已经贡献大部分性能；新组件必须用同宿主增量说明。
- **高：版本证据错配。** 旧 D_CONTEXT test、新 CONTRAST_JOINT test、100 epoch RESP_SET validation 是不同系统；单一论文主模型需要对应版本的表，而不是拼最好行。
- **中高：贡献题材与信息来源误称。** 图生成超边不形成新的观测信息；L2 与通用 MoE/多源融合有明显类别重合，贡献应落在具体表示、条件变量和实证，不宜宏大首创。
- **中：均值正向被误写成多数候选／种子稳定。** CiteSeer L1 的 seed0、L2 新种子衰减均是实例。非全胜并不废除模块，但应报告差值分布。
- **中：选择历史和指标切换。** 多轮相同 validation 的后续方向属于探索；可以用 AP/AUC 证明功能，但应先解释检索/分类任务意义，不能事后挑唯一正数并隐去原主要指标。

Readiness Rating：仅就 L1/L2 的**组件证据完备性**约 6/10，不是整篇论文录用概率。已经足以写出有边界的设计贡献，尚不足以声称两个机制均独立确立；评分不把缺乏普适显著性本身作为否决条件。

## Part 2 [Revision Roadmap]

### Priority 1 — Must Fix

1. **修正当前状态摘要。** 保留早期负结论作为历史，当前改成上述两个 retained scoped 状态；低工作量，无新增实验。收益：避免误把后续有用结果抹去，也避免反向过度升级。
2. **按冻结版本组织证据。** 当前 RESP_SET/后续增强 L3 的全部结果注明 validation-only；旧 test 只支持其实际模型版本。低工作量，无本轮新增实验。
3. **收窄独立机制主张。** L1 不写原生不可恢复超图信息；L2 不写真实 r 对应已唯一确立。低工作量，无新实验；不损失已观察性能价值。

### Priority 2 — High Leverage

- 当前更值得等 48 的已启动 L3 结果，不另起 L1 rank 或 L2 gate 搜索。L1/L2 是较稳定的宿主设计，当前不明显的 L3 增量不能仅靠继续增加 L2 复杂度解决。
- 将 L1 conditional MRR/AP、L2 Cora AP/AUC 作为已有证据使用，同时保留失败指标；工作量低，不需要再以“更多指标”名义重跑。
- 若将来冻结新完整系统，最终只做少量能区分其具体主张的必要同宿主消融；这是未来主模型确定后的事项，不是本轮建议启动的任务。

### Priority 3 — Easy Wins

统一命名：L1=rank-aware graph-derived encoding；L2=semantic-conditioned residual fusion；L3 当前候选另列版本。表注写清声明／活跃参数差别、固定图优化种子、20 个负例、旧 test 复用，以及旧／新预算的区别。

### Not Worth Prioritizing

不为了保证“三个都全赢”追加 rank pooling 救援、router 变体、全新划分或统计审计批次；不把当前 RUNNING 的 48 三个已完成模型当作全结果。本次报告未触发任何实验。

## 主要证据路径

- 本地源码根：`E:/我的资料库/Documents/Downloads/DCDLP-main/`。
- V34A：`result/innovation_strengthening/V34A_RHSPE_STRUCTURAL_NECESSITY/FINAL_REPORT.md`、`03_CONTROLS/ACTIVE_CAPACITY_AUDIT.json`。
- 归档根：`E:/Z/后续实验结果_20261018/`。
- 原 L1：`13_I1_ATTRIBUTION_20261018/I1_ATTRIBUTION_REPORT.md`。
- 新 L1：`20_L1_IN_NEW_FUSION_20261019/reports/ALL_PER_SEED.csv`、`RESULTS.json`；对应源码 `L1_IN_NEW_FUSION_20261019/runner.py`。
- 新 L2：`18_L2_JOINT_CONFIRM_20261019/reports/ALL_PER_SEED.csv`、`RESULTS_NEW_SEEDS_3_9.json`、`FINAL_REPORT.md`；对应源码 `L2_JOINT_OPTIMIZATION_20261019/runner.py`。
- 源消融：`19_L2_COMPONENT_ABLATION_20261019/reports/FINAL_REPORT.md`；对应源码 `L2_COMPONENT_ABLATION_20261019/runner.py`。
- 历史融合对照：`14_LINKMOE_ROUTING_20261018/SUMMARY.md`；负 support / mixed semantic：15、16 的 `reports/FINAL_REPORT.md`。
- 既有系统 test 汇总：`E:/Z/论文实验数据汇总_20261019/全部论文可用实验与数据分析总结_20261019.md`；原授权记录归档22。此引用不是新的 test 访问或授权。
