# Reviewer 1

评审冻结日期为2026-10-21。本报告独立形成，只读取统一review_packet及其源码、CSV、协议与完整性记录，并自行检索原始文献。未读取其他评语，未训练、未读取test、未修改源码和指标。预先强调方法定义、具体新颖性和数学实现一致性。评价目标为Q2/Q3链接预测论文中的L3设计，不评价完整稿录用率。

## Overall assessment

RESP_SET可以现在占据论文第三项方法设计的位置，条件是把贡献写成“基于解析邻居删除响应的候选边集合校正器”，保留局部证据边界。数学和所给实现基本一致，确实区别于原标量r及其33参数独立头，不能因采用MLP与均值集合层就判定没有方法贡献。现有证据足以保留完整候选系统，并给出有限的独立组件信号；不足以宣布响应特征普遍优于原属性相似度，也不足以宣布跨数据集泛化已证明。当前投稿证据尚未定稿。

感兴趣的读者是研究属性图链接预测、候选边条件化邻域信息和低参数解码校正的研究者。实际价值在于用可精确计算的邻居响应构造可学习输入；是否比既有邻居重要性方法更有价值仍需精确定位。

## 方法是什么

在遮蔽候选边后的邻域上，原r把双向cross-context一致性q减去端点自身context一致性b，最后只保留一个标量。RESP_SET分别计算每个端点—邻居事件删除时q和b的变化，以二元响应及四个结构/一致性元数据构成token，保留响应的分布和端点归属。共同邻居对应两个事件，删除一个事件只改变该侧上下文，并不等于从整图删除该邻居。随后用端点全事件均值和候选共同事件均值更新token，再对两端池化，使用和与绝对差构造交换对称的加性logit。

具体实现检查依据为response_event_ops.py的tokens/build，response_runner.py的features/aggregate/Head.forward/Cache/make，raw_set_runner.py的RawSet.added_delta。dq/db的0.5系数与只变动一侧上下文吻合；目标边对邻居和范数的扣除吻合；共同事件均值以两侧共同事件总数为分母，共同标记关闭时该通道归零。共享变换、均值聚合及对称读出保证数学上的事件置换不变与端点交换不变，不需要声称新的不变性定理。参数计算112+784+273=1169，与Head.__init__断言一致。

该分支没有真实ego拓扑消息，也没有共同邻居的一对一身份消息。RG才使用它们。RESP_SET保留共同性标记及共同事件汇总，因此也不宜称为“完全不使用结构”。原r仍在I2门控中存在；移除的是原独立加性L3。宿主与新增头共同训练，所以M0对比估计的是新增设计及其联合训练效果，不是冻结宿主上的纯推理增量。

## Major strengths

- 输入、参数、初始化和100轮负采样轨迹有配对审计。INTEGRITY_PREVIOUS.json与INTEGRITY_RAW_SET.json记录评分重算误差接近机器精度，以及输入和轨迹一致。这里核对的是审计记录和源码，未重新执行训练或独立重算全部分数。
- RG/RAW_G/RESP_SET/RAW_SET完成了响应与原始相似度、图消息与集合聚合的2×2控制，解释力明显强于只比较RESP_SET和M0。RAW_SET与RESP_SET结构和参数完全相同。
- 固定100轮和公开逐seed及尾段结果减少了最佳轮次选择的歧义。用户允许不同指标有取舍，现有取舍值得报告。

## 哪些作用得到支持

所有差值依据SET_PAIRED_CONTRASTS.csv的candidate/control/metric字段，数值为candidate减control。MRR/AP/AUC越高越好，CE越低越好。

| 比较 | 当前可支持的结论 | 不能推出的结论 |
|---|---|---|
| RESP_SET对M0 | 固定100轮MRR提高0.006542、AUC提高0.000602、CE下降0.033550，均3/3 seed同向；AP下降0.000890 | 所有指标改善；响应内容本身排除了容量与联合优化作用 |
| RESP_SET对RAW_SET | 同结构同参数下AUC提高0.002230，3/3 seed同向；AP均值提高0.005329，2/3同向 | 响应稳定改善排名。MRR只提高0.000492且1/3 seed胜出，尾段差值为−0.004798 |
| RESP_SET对RG | MRR均值提高0.004856、2/3 seed同向 | 真实ego边或身份消息在一般情况下无用；集合方案普遍更优 |
| RESP_SET对NO_SOC即原L3参考 | AUC提高0.001984、CE下降0.046321，均3/3同向 | 全面替代性胜出。AP下降0.018291且0/3胜出，MRR尾段差值为−0.003164 |
| RESP_SET对NCNC/BUDDY | MRR、AP、AUC均3/3 seed较优，支持完整系统在本协议下的竞争力 | 这些优势全部来自L3。M0本身已具有强宿主优势；对BUDDY的CE反而较差 |

INDEPENDENT_COMPONENT_SIGNAL取“局部”，因为RESP_SET对RAW_SET的AUC提供同容量下响应输入的支持，但MRR、CE及尾段不统一。FACTORIAL_INTERACTION.csv的MRR交互为−0.001017，AUC为+0.001397，各有seed反向，不能据此宣称稳定正协同。

## 文献核对与可主张的新颖性

下列比较为本人依据原文的推断，具体差异不等于已证明全球首创。

| 先例及核实范围 | 重合与明确差异 |
|---|---|
| [Deep Sets](https://arxiv.org/html/1703.06114v3)，§2.2、Lemma 3、§3及Appendix C | 共享token映射、集合汇总和上下文更新属于既有集合建模范式。RESP_SET的可讨论差异在解析双响应事件、分端点/共同事件条件化及其链接预测组合，不能把均值更新层单独包装为新的集合神经网络。 |
| [GraphSAGE](https://arxiv.org/html/1706.02216v4)，§3.1–3.3 | 邻域mean和共享变换已有先例。RESP_SET是在候选边条件下处理响应事件；它没有使用原图邻居隐藏状态的多跳GraphSAGE传播。使用同类mean算子不足以判定等价。 |
| [NORA](https://arxiv.org/html/2403.08333v3)，§3.2式(2)(3)、§4 | NORA评估从全图删除节点造成的已训练GNN预测变化，并作梯度近似。RESP_SET精确计算固定属性上下文统计q/b的一侧单事件删除响应，再将响应作为可训练预测输入。对象、删除操作、响应量和用途有实质区别；删除敏感性思想本身已有先例。 |
| [LPFormer](https://arxiv.org/html/2310.11009v4)，§3.1–3.5，尤其式(4)(5) | 目标边条件化的邻居相关性、结构与属性联合利用已有明确先例。LPFormer用注意力及PPR位置编码；RESP_SET输入解析删除响应、使用固定均值上下文与对称加性头。不能声称首次候选边条件化或首次结合共同邻居与属性。 |
| [SEAL](https://arxiv.org/abs/1802.09691)，本轮仅核实摘要 | 原始摘要已明确候选边局部子图学习启发式。RESP_SET不执行该种局部子图GNN。SEAL原文逐式细节本轮未审，不能据摘要宣称彻底排除全部等价变体。 |
| [PREM-SEAL](https://link.springer.com/article/10.1007/s44443-026-00849-6)，§3–4 | 多个随机删节点视图、冻结SEAL编码器及视图级聚合，与RESP_SET的解析响应token和联合训练加性头不同。这里没有进行扰动后预测稳定性实验，不能借删除响应名称直接宣称扰动鲁棒性。 |
| [IGLP](https://www.sciencedirect.com/science/article/pii/S095070512600818X)，官方摘要、引言与section snippets | 可核实其面向目标链接的邻居重要性、ANA、CNA及结构/特征融合，与本模块问题动机高度接近。完整方法公式未取得，直接打开曾返回403。其重要性是否等价于当前Δq/Δb及具体聚合关系为unknown，既不能判定已重复，也不能判定已排除。 |

## Major Concerns

### R1-M1

- Severity为Major。Blocking为Yes，仅针对“已完成具体新颖性审查、可以定稿主张独立方法贡献”的强结论，不阻止采用候选L3。
- Axis为novelty-significance。
- Claim pointer为REVIEW_PACKET.md“方法区别”“是否能现在定稿”及“可自主检索的相关工作入口”。
- Evidence pointer为response_runner.py::Head.forward、response_event_ops.py::tokens；IGLP官方摘要/Introduction/Method snippets；Deep Sets §2.2与Appendix C；LPFormer §3.2式(4)(5)。
- Concern为方法的若干要素具有清楚先例，真正可争取的贡献是解析双响应与候选边条件化集合读出的具体组合。IGLP在最接近的动机与模块层面重合，而其完整公式尚不可核实。当前既没有依据否定该组合，也没有依据把新颖性定稿。
- Why it matters为如果贡献只写成“更重视有用邻居、共同邻居与属性融合、集合均值聚合”，相邻先例已覆盖该叙述，论文第三项设计的区别会失焦。
- Resolution test为取得IGLP完整方法，按输入、删除对象、响应定义、聚合、读出与训练方式逐项对照，并以实际差异重写贡献句。若合法渠道仍不可获得，保留unknown，删除排他性或首创表述；这不强制增加训练。

### R1-M2

- Severity为Major。Blocking为No，对有限局部效果不构成阻断；若坚持“响应普遍优于原始特征/响应与集合稳定协同”，则该强机制结论尚不能成立。
- Axis为mechanism-evidence。
- Claim pointer为REVIEW_PACKET.md“哪些作用被对照支持”。
- Evidence pointer为SET_PAIRED_CONTRASTS.csv中RESP_SET/RAW_SET的mrr、auc、ce及tail_delta字段；RESP_SET/M0的ap字段；FACTORIAL_INTERACTION.csv全部metric行。
- Concern为原始相似度集合头已经保留了大部分MRR提升，而响应输入主要呈现AUC局部支持；CE固定轮均值改善由单个seed驱动，尾段方向相反。因素交互同样不稳定。三个配对seed提供方向证据，不能替代稳定效应或机制证明。
- Why it matters为整系统外部优于NCNC/BUDDY并不识别解析响应、集合更新和宿主三者各自贡献。
- Resolution test为把主要发现限定为本协议下的指标取舍，保留完整2×2表和逐seed/尾段。无需强制所有控制全面胜出。只有作者坚持更强机制结论时，才需要额外针对性对照或重复；现有数据不支持“已证明普适协同”。

### R1-M3

- Severity为Major。Blocking为Yes，仅针对“泛化已证明/提交证据已完备”，不针对CiteSeer局部结果及方法槽位。
- Axis为claim-moderation。
- Claim pointer为REVIEW_PACKET.md“是否能现在定稿声称泛化已证明”。
- Evidence pointer为REVIEW_PACKET.md“当前RESP_SET仅在CiteSeer完成训练，尚无其collab结果”“相同既有FINAL validation，227个正query、每query20个预设负候选”；response_protocol.md::Budget, metrics and storage的Reusedvalidationselectionbiasdisclosed。
- Concern为三个seed都使用相同图和既有validation，不能视为三个独立数据集；尾段六检查点也不是六独立重复。验证集经历候选设计比较后的选择性不可由输入哈希排除。当前能够支持的是该验证协议下的局部证据。
- Why it matters为推广到不同图/域的适用性以及最终测试表现均未评估，Q2/Q3定位不改变该证据边界。
- Resolution test为现在明确写明探索性validation结果，停止“泛化已证明”表述。如果最终论文需要跨数据一般性，再在既有collab等不同数据条件下按固定协议补RESP_SET及核心M0/RAW_SET对照。无需强制新盲图划分，也不要求跨域全部胜出；最终test应由另外授权阶段处理，本报告不请求或执行test。

## Minor Comments

### R1-m1

- Severity为Minor，Blocking为No。Axis为writing-clarity。
- Affected element为最终方法定义的token变换和空集约定。
- Evidence pointer为response_runner.py::prepare/Cache/aggregate及response_event_ops.py::tokens。
- Issue为packet写h=ReLU(Wt+a)，实际Cache先按seed使用训练事件发生频率加权的mean/std标准化六个token槽；数值实现还对接近零范数使用阈值。只写空集合为零没有明确非空零和向量。零属性节点也保持零向量。
- Required correction为显式写入标准化后的tilde t、仅训练统计、标准差截断、零属性/零范数/空池规则。它们不改变设计定位，但应让论文公式与实现完整对应。纯方法主体可以固定，无需为此重开候选搜索。

### R1-m2

- Severity为Minor，Blocking为No。Axis为reproducibility。
- Affected element为源码包独立复现和资源表。
- Evidence pointer为response_runner.py导入event_ops与SOC_ATTRIBUTION100_20261020/runner.py，raw_set_runner.py导入父runner；RUN_COST.csv的arm字段。
- Issue为本packet源码是审查快照，不是自包含运行包。RUN_COST.csv没有RAW_SET行，因此还不能完整比较五臂成本。
- Required correction为最终提交时给依赖版本/路径映射及数据入口，并补已有RAW_SET成本或明确未收集。不能据当前训练秒数宣称整体算法相对图聚合更省时；预处理与缓存成本需说明是否计入。

## 技术失败与准备状态

未发现本次提供源码中足以推翻RESP_SET数学定义的矛盾。需要处理的是R1-M1的具体先例定位，以及R1-M2/R1-M3对机制和泛化表述的限制。R1-m1需落实为正式公式细节。R1-M1和R1-M3的Blocking是对投稿定稿强声明的限定，不是“局部增益不存在”的判断。

按共同五轴评估，originality为有具体操作差异但最相邻IGLP仍unknown；scientific importance为链接预测领域内有限、实际的组合改进候选；interdisciplinary readership不作为本次Q2/Q3模块的门槛；technical soundness为所给数学实现基本一致、实验控制较好但效应局部；readability为可写清楚，需避免把事件删除称为整图节点删除。临床、人体伦理和实验动物问题不适用；全文叙事和期刊最终匹配未评估。

## 七项判断

```json
{
  "METHOD_DEFINITION": "可正式固定",
  "SCOPED_PERFORMANCE": "可保留",
  "INDEPENDENT_COMPONENT_SIGNAL": "局部",
  "NOVELTY_STATUS": "已有明确差异但待完整审查",
  "PAPER_L3_METHOD_SLOT": "可采用带边界",
  "SUBMISSION_EVIDENCE_READY": "否",
  "MINIMAL_NEXT_ACTION": "固定RESP_SET为候选L3并补齐标准化、事件删除和空集定义；取得IGLP完整方法逐式对照；将结果限定为CiteSeer既有validation的局部增益，若论文保留跨数据泛化表述，再按既有协议补collab同宿主M0/RAW_SET对照，报告所有指标而不要求全面胜出。"
}
```

报告至此冻结。后续综合不得回写本报告来制造一致性。

