# Reviewer 2

本报告完成后冻结。仅独立读取统一 review_packet 与其中源码、CSV、协议、完整性记录，未读取其他审稿报告或此前分析。采用 nature-reviewer 的证据指针与严重度框架，判断门槛依用户 Q2/Q3 链接预测期刊的模块设计需求设定。

## Review setup

- **Input scope** RESP_SET 的定义、区别与模块级实证支持，没有全文。
- **Assessment boundary** 当前只有 CiteSeer 同一既有 FINAL validation 的三训练 seed。未执行训练、访问 test、修改源码或指标。对照结果从 ALL_PER_SEED.csv 重算差值，并从 ALL_EPOCH_CURVES.csv 重算尾段均值。没有把完整性 JSON 当作本报告独立执行过的校验。
- **Shared manuscript claim summary** 用候选边遮蔽后的逐邻居解析删除响应和集合上下文，替换原独立加性 L3 头；原 r 仍进入 I2。评估它能否成为第三项方法设计。
- **Visible evidence base** 五个新臂的源码与预先协议，八方法三 seed 六指标 CSV，均值曲线、配对比较、2×2 交互、资源记录及 INTEGRITY 两文件。
- **Missing materials affecting confidence** 包内没有完整宿主依赖、实际缓存/逐 epoch 原始打分或完整论文，不能独立重新验证宿主实现和全部训练轨迹。INTEGRITY 给出已执行校验的记录。没有 RESP_SET 的第二网络结果。IGLP 全文未成功获取。

## Overall assessment

RESP_SET 的方法定义足够明确，可以作为带边界的第三项方法设计采用。它既不是原 r 的简单改名，也不是已经证明具有普适优势的全新集合网络。当前可成立的结论是，在给定宿主、CiteSeer 固定候选验证设置和100轮预算下，新增分支带来配对的 MRR、AUC 与 CE 收益，完整系统具备对外竞争力；删除响应相对于匹配 RAW_SET 的独立价值主要体现为局部 AUC 收益。

当前不能定稿声称跨网络泛化、跨预算一致优越、删除响应改善所有排序指标或真实事件关系是必要机制。无需让所有指标胜出，也无需另开独立图划分才能保留本模块。

对图链接预测、属性与结构融合及候选边局部表征的读者，这一模块有实际意义。其价值在于以可复查的属性上下文变化构造附加预测信号，并用对称集合读出接入宿主。

## 方法是什么，与原 r 的区别

原 r=q−b 是一个全局压缩的属性匹配差，分别比较跨端点上下文一致性与端点自身上下文一致性。新模块对每个端点的每个邻居事件，计算删去该事件前后 Δq 与 Δb，连同四项结构/一致性元数据送入共享编码器。它先形成端点集合和共同事件集合的均值，再将上下文与每个事件的隐向量混合，最后用两端池化向量之和及绝对差输出加性 logit。

因此区别来自保留事件级响应分布、分别处理 Δq/Δb、非线性集合上下文和可学习读出。Δr=Δq−Δb 不是第三种独立信息。RESP_SET 没有使用 RG 的真实 ego 边与一对一共享身份消息。代码 response_runner.py 第35至47行直接实现1169参数头，第73至75行移除原33参数头并保留 gate_original_r_preserved。response_event_ops.py 的 tokens 函数计算候选遮蔽与删除后的归一化变化。

## Major strengths

1. RAW_SET 补齐了响应/原始属性与图/集合聚合的2×2设计。与只比较 RESP_SET 和 RAW_G 相比，它能分离输入替换与聚合替换。raw_set_runner.py 的 RawSet.added_delta 使用 RESP_SET forward，同时 Cache 使用 RAW_G 输入。
2. 新臂采用相同初始化、参数量、训练预算和训练负样本序列。源码包含逐 epoch negative_hash 断言，协议规定固定100轮，没有以最佳验证 checkpoint 替代该端点。INTEGRITY_RAW_SET.json 记录这些条件匹配及打分重放误差。
3. RESP_SET 对 M0 的100轮配对 MRR 差为 +0.006542，三 seed 全正，范围 +0.001606 至 +0.014293；AUC 三 seed 全正，均差 +0.000602；CE 三 seed 全降，均差 −0.033550。这是有用的范围化组件信号，不能因 AP 没有改善而一并否定。
4. 对 NCNC，100轮 MRR/AP/AUC 三 seed 全胜；对 BUDDY 也三 seed 全胜，尽管 CE 明显更差。尾段外部比较仍保留 MRR/AP/AUC 收益。应保留这部分完整方法竞争力。

## 关键效应核对

以下均为 RESP_SET 减控制，CE 越低越好。末两列按50、60、70、80、90、100轮均值计算，仅为同一训练过程的预算敏感性描述。

| 控制 | 100轮 ΔMRR | 100轮 ΔAP | 100轮 ΔAUC | 100轮 ΔCE | 尾段 ΔMRR | 尾段 ΔAP |
|---|---:|---:|---:|---:|---:|---:|
| M0 | +0.006542 | −0.000890 | +0.000602 | −0.033550 | +0.002641 | −0.008019 |
| RAW_SET | +0.000492 | +0.005329 | +0.002230 | −0.004765 | −0.004798 | −0.002030 |
| RG | +0.004856 | +0.002700 | +0.000738 | −0.002128 | +0.003567 | +0.000493 |
| 原L3 NO_SOC | +0.001278 | −0.018291 | +0.001984 | −0.046321 | −0.003164 | −0.025528 |
| NCNC | +0.023239 | +0.044636 | +0.003878 | −0.033539 | +0.024435 | +0.038278 |
| BUDDY | +0.033056 | +0.020438 | +0.011765 | +0.047390 | +0.030442 | +0.014134 |

证据位置为 ALL_PER_SEED.csv 的 arm/seed 与六指标，ALL_EPOCH_CURVES.csv 的 arm/epoch，以及 SET_PAIRED_CONTRASTS.csv 的 candidate/control/metric、tail_delta 字段。所有数字保留符号，未筛选有利 seed。

## Major Concerns

### R2-M1

- **Severity** Major
- **Blocking** No，对限定的局部设计结论不阻断；若声称删除响应具有稳定独立排序优势，则该结论未建立。
- **Axis** mechanism-evidence
- **Claim pointer** REVIEW_PACKET.md 方法定义与要求回答“哪些作用被对照支持”“第三项方法设计”。
- **Evidence pointer** ALL_PER_SEED.csv，RESP_SET/RAW_SET/M0/NO_SOC 各 seed；SET_PAIRED_CONTRASTS.csv，RESP_SET 对 RAW_SET 的 mrr/ap/auc/ce 与 tail_delta；FACTORIAL_INTERACTION.csv 的 mrr 行。
- **Concern** 外部优势、附加分支收益和响应输入收益是三个不同层次。M0 的 MRR 已达0.909283，而 NCNC 为0.892586，所以完整系统对 NCNC 的 +0.023239 不能全记在新分支名下。匹配 RAW_SET 后，RESP_SET 的100轮 MRR 只高0.000492，三个配对中仅一个为正，配对差标准差0.003122；尾段 MRR 反低0.004798。100轮 CE 均值改善也仅来自一个配对胜出，尾段方向反转。可保留的是 AUC 在100轮三 seed 全正，尾段均值仍高0.001237，以及100轮 AP 的局部改善。
- **Why it matters** 这是新分支贡献与机制归因的核心边界。M0 参数少1169个且与宿主共同重训，其比较支持“加上该分支的系统收益”，不能单独证明解析删除响应是原因。RAW_SET 的等参数控制对此更有判别力。
- **Resolution test** 立即用同一张表分别报告整体外部比较、对 M0 的分支贡献、对 RAW_SET 的输入替换效应，将响应独立收益限定到所支持指标。不要以显著性门槛替代效应解释。若坚持主张稳定排序优势，则需要预先固定预算下的匹配控制重复支持；当前材料不能提供此结论。

### R2-M2

- **Severity** Major
- **Blocking** No，对 CiteSeer 局部结果不阻断；“泛化已证明”的说法受阻。
- **Axis** experimental-design
- **Claim pointer** REVIEW_PACKET.md 问题“是否能现在定稿声称泛化已证明”，以及仅 CiteSeer 完成训练的实验边界。
- **Evidence pointer** REVIEW_PACKET.md 实验事实段；response_runner.py 第12行 DS='citeseer'、第93至98行固定评估点；ALL_EPOCH_CURVES.csv 的 RAW_SET/RESP_SET 各 epoch。
- **Concern** 三个训练 seed 共享同一既有 validation，227正 query 与每 query 20个候选负例，不能当作三个独立网络或新泛化样本。当前不存在跨网络实证，也没有不同总训练预算的独立设计。固定100轮保护了本轮端点公平性，但 RESP_SET 在10/20/30/40轮 MRR 均低于 RAW_SET，50至90轮五个记录点也均低于 RAW_SET，只有100轮均值略反超。这说明“100轮终点表现”与“跨训练预算一致优势”需要分开。反复使用同一 validation 的研发选择偏差仍存在。
- **Why it matters** 单网络局部正效应可以保留，但不足以支持把响应编码推广为一般网络规律。尾段六点共享训练轨迹，不能把 n=3 扩成18。
- **Resolution test** 当前即可将论文结论限定到 CiteSeer 与既有验证协议，报告固定100轮及既定尾段，注明重复使用 validation。若论文希望主张跨网络适用，最有判别力的新增证据是在另一已有网络协议上比较 RESP_SET、M0、RAW_SET，固定预算与配对条件，不要求全部指标胜出，也不要求新开独立图划分。该实验需另行授权，本报告未执行。

### R2-M3

- **Severity** Major
- **Blocking** No，可先采用操作定义；新颖性优先权尚不能定稿。
- **Axis** novelty-significance
- **Claim pointer** REVIEW_PACKET.md 方法区别与“是否能作为论文第三项方法设计正式采用”。
- **Evidence pointer** response_runner.py 第32至47行；response_event_ops.py 的 tokens；[Deep Sets 原始论文摘要](https://arxiv.org/abs/1703.06114)；[NORA 原始论文摘要](https://arxiv.org/abs/2403.08333)；packet 给出的 IGLP 官方入口访问返回403。
- **Concern** 集合不变性和共享编码后池化已有明确先例；节点删除影响也已有先例。RESP_SET 与已核实 NORA 的操作区别是，它计算候选遮蔽后的局部属性统计解析变化并用于预测附加分支，而 NORA 近似删除节点造成的已训练 GNN 预测变化。这个区别足以支撑清楚的方法定位，尚不足以证明组合新颖性或最接近工作不存在同类构造。未取得 IGLP 全文时，不能把“未见相同公式”变为排除重合的证据。
- **Why it matters** Q2/Q3 模块设计可以采用成熟集合算子，但应把贡献放在响应对象、表示组织与实证适用性，而不是给集合均值换名。新颖性审核应与局部性能判断分开。
- **Resolution test** 完成最近邻工作的方法级对照，至少按删除对象、被影响量、是否需重跑预测器、事件特征、聚合与训练目标比较，优先取得 IGLP 完整方法。完整方法暂不可得时保留不确定性并避免首创、因果或新GNN算子宣称。

## Minor Comments

### R2-m1

- **Severity** Minor
- **Blocking** No
- **Axis** reproducibility
- **Affected element** 方法公式与实际训练输入。
- **Evidence pointer** response_runner.py 第25至30行、第49至53行；raw_set_runner.py 的 RawSet.__init__。
- **Issue** packet 定义了物理意义上的原 token，但真实模型输入是按训练事件频率计算的 seed 特异逐列标准化 token。响应与 RAW 第一二槽各自拟合分布，后四槽保持相同构造。正式方法只写原 token 将漏掉复现细节。
- **Required correction** 写明训练频率加权均值/标准差、标准差截断1e−8与冻结用于验证，区分零空集合规则和标准化后的数值。共同标志的控制流使用原始布尔标志。

### R2-m2

- **Severity** Minor
- **Blocking** No
- **Axis** figures-and-tables
- **Affected element** 结果表对 Hits 与 CE 的解释。
- **Evidence pointer** ALL_PER_SEED.csv 的 hits20 全部为1.0，hits10；REVIEW_PACKET.md 每 query 20负候选；SET_PAIRED_CONTRASTS.csv 的 RESP_SET/BUDDY ce。
- **Issue** Hits20 在此21候选设置中已经完全饱和，不能提供额外区分力。Hits10 单 seed 一个 query 对应约0.004405，均值小差不应描写为大幅提升。RESP_SET 的 CE 比 BUDDY 三 seed 均差，CE 改善也不等同于完整校准验证。
- **Required correction** 保留六指标，并标注候选集规模、饱和与方向，排序表现与验证 CE 分开表述。

## Technical failings that need to be addressed before the case is established

对于“明确的集合响应附加模块，在当前 CiteSeer 协议具有局部效用”这一有限命题，未发现阻止采用的已证实技术失败。R2-M1 要求纠正贡献归因，R2-M2 要求限制泛化陈述，R2-M3 要求完成方法级先例审查。若把命题扩大为稳定排序优势或泛化已证明，则现有材料不足。

## Assessment against target criteria

- 原创性有可描述的操作差异，最近邻全文审核未完成。
- 技术可靠性方面，源码定义自洽，匹配控制有价值，完整性记录支持执行一致性；本 packet 不能独立重放所有依赖和缓存。
- 实证价值方面，完整系统外部排序竞争力明确，新分支对 M0 的 MRR/AUC/CE 有局部信号，响应输入相对 RAW_SET 的优势偏向 AUC。
- 可读性方面，应以“候选边局部属性响应的集合编码”解释模块，避免真实事件图、因果删除影响或全新集合算子等扩大措辞。
- 不采用 Nature 的跨学科广泛兴趣门槛，也不据此估计整稿录用概率。

## Recommendation posture

可以现在固定方法并正式采用为第三项设计，保留匹配控制和全部负结果。当前不宜把模块证据包视为投稿证据已全部闭合，更不能定稿宣称泛化已证明。最小的即时动作是改正归因与预算边界，并完成最近邻方法全文核查；第二网络配对比较仅在论文要承担跨网络结论时成为关键新增实验，不是保留当前局部收益的前提。

## 七项判断

```json
{
  "METHOD_DEFINITION": "可正式固定",
  "SCOPED_PERFORMANCE": "可保留",
  "INDEPENDENT_COMPONENT_SIGNAL": "局部",
  "NOVELTY_STATUS": "已有明确差异但待完整审查",
  "PAPER_L3_METHOD_SLOT": "可采用带边界",
  "SUBMISSION_EVIDENCE_READY": "否",
  "MINIMAL_NEXT_ACTION": "先按M0、RAW_SET与外部方法三层对照修订贡献归因，报告100轮与既定尾段的反向结果，并取得最近邻IGLP完整方法做逐项比较；若保留跨网络泛化主张，再另行授权在一个已有第二网络协议上完成RESP_SET/M0/RAW_SET配对固定预算比较。无需强制所有指标胜出或新独立图划分。"
}
```
