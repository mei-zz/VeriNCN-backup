# L3 下一步：独立新颖性、可行性及交叉审查

日期：2026-10-22。只读已有源码、协议、结果和公开一手文献；未连接服务器、未训练、未读取 test、未修改历史模型或论文。本文件采用 Research Ideation 的问题—证据—差异—反证框架。它是研究讨论，不是期刊录用判断。

## 1. 当前能够保留什么

46 的响应角色联合删除可以保留为有范围的增强。PubMed 对 RESP_SET 的 AP +0.002963、AUC +0.000175，均 3/3；对同容量 FULL_EVENT 的 AP +0.000247（2/3）、AUC +0.000291（3/3）。Cora 对 RESP_SET 的 AP、AUC、MRR 均值均略低。这支持“某些网络上，响应角色组提供额外判别信息”的工作假设；没有证明普适高阶机制，更没有证明整套系统对 NCNC/BUDDY 的差距都来自新 L3。

关键历史反证：38 的 ROLE_SIZE_ONLY 在 Cora/AP、CiteSeer/MRR/AP 超过旧 ROLE_COALITION。该 SIZE 由度数/CN 决定。46 换成响应符号象限后，角色大小不再只是经典 CN，但仍可能是最重要的竞争解释。46 缺少严格匹配新四象限角色 count/proportion 的 SIZE 控制。ROLE_MEAN 包含部分这种信息，不等于独立排除了它。

所以，不建议为了复杂公式继续叠一个更大的网络。下一步需要说明：**哪一种旧 token 集合及现有 group-J 无法识别的信息，被新编码稳定地利用了？** AP 可以作为主要指标，不要求 MRR 同时变好，但不能在结果出来后从无数指标和小群中只保留赢的一项。

## 2. 已核实的方法近邻：区别和边界

|一手来源|实际机制|限制本项目的宽主张|本项目仍可能成立的具体区别|
|---|---|---|---|
|[SubgraphX, ICML 2021](https://proceedings.mlr.press/v139/yuan21c.html)|探索重要子图，以 Shapley 衡量子图贡献及交互|邻居群、删除与贡献分配都不是新思想|解析 q/b 上下文响应作为预测事件输入，而非解释一个已训练 GNN|
|[Shapley–Taylor, ICML 2020](https://proceedings.mlr.press/v119/sundararajan20a.html)|将价值分解到交互子集，使用离散导数和背景平均|二阶差分和高阶协同公式不是新算子|固定响应角色条件下的具体 LP 表示；不能把单个差分叫完整 Shapley 指数|
|[MAGE, ICML 2024](https://arxiv.org/abs/2405.14352)|Myerson–Taylor 以连通准则处理图上的 coalition 和高阶交互，找正负重要 motif|结构感知 coalition、signed interaction 都已有直接近邻|无需反复执行 GNN 的解析预测特征；不能声称发明结构交互或公理化分配|
|[NORA, WWW 2024](https://arxiv.org/abs/2403.08333)|用梯度近似删除节点引起的训练 GNN 预测改变|删除响应/节点影响不是新任务|精确计算 raw-attribute neighborhood functional 的双响应，不是估计 GNN 输出影响|
|[NCN/NCNC, ICLR 2024](https://arxiv.org/abs/2302.00890)|结构指导的表示池化与缺失共同邻居补全|常见邻居、局部结构聚合并非 L3 独占|响应事件而非仅公共邻居结构计数|
|[LPFormer, KDD 2024](https://arxiv.org/abs/2310.11009)|候选条件的 pairwise encoding 与 attention|加 attention 或候选条件本身不能支撑新颖性|输入响应对象及其可辨认内容，而不是 attention 名称|
|[PREM-SEAL, 2026 官方 OA 全文](https://link.springer.com/article/10.1007/s44443-026-00849-6)|删非端点节点产生局部子图视图，冻结 SEAL 编码，边级多视图融合|局部删除、多视图聚合、低结构支持链接收益已有|解析语义函数的事件响应/群体余项，不执行每个视图的子图 GNN|

以上区分来自论文摘要/方法全文可读内容；MAGE 核实至作者 arXiv 摘要及其明确给出的结构约束交互定义，未声称逐一复现全文所有变体。没有发现同式不等于保证原创。下一轮通过性能对照也不能替代投稿前完整文献审查。

## 3. 交叉审查候选一：角色条件的逐成员 add-back，首选但有前置条件

保持现有四个响应符号角色，不调整阈值。令端点邻域向量和为 S，w 所属角色为 C，Z_C 为组内属性向量和，R=S−Z_C。对两个现有函数分别计算：

F_q(z)=0.5 x_otherᵀ z/||z||，F_b(z)=0.5 x_selfᵀ z/||z||，F(0)=0。

旧单删：d_w=F(S)−F(S−x_w)。新增条件边际：a_w=F(R+x_w)−F(R)。新增上下文变化：k_w=a_w−d_w；q/b 两通道分别保留。k 是该成员在“同角色成员缺席”与“完整邻域”两种背景下贡献的差，保持事件身份输入 SET。

### 为什么优先于再加一个 group summary

46 把同一组的 Jq/Jb 广播给所有成员；它不能区分组内谁在竞争、谁在补充。k_w 直接保留个体与角色外背景的关联。它只需角色向量和以及每成员点积，成本大致线性于事件量，不需要每次重跑 NCNC，也不需要全邻居 O(degree²) 配对。其潜在预测价值是：某些相似单删响应事件，离开同角色成员之后会表现出不同的替代性/条件支撑。这个解释是可验证假设，不是已证病因。

### 审稿风险

- 两种背景下 marginal contribution 的差仍是经典 cooperative-game 思路。不得命名为新 Shapley/Owen 值；没有按它们的背景分布或排列定义进行平均。
- 所有非线性最终来自 normalize(sum) 的几何曲率。应称“解析语义上下文响应”，不能升级为真实链接形成的因果协同、原生超图高阶关系。
- k 不一定比 J 多判别信息；须给出可实现、PSD Gram 的属性图反例，并严格保持旧 event tokens、group J、角色大小等输入不变。只在抽象 token 表里设几个数字不够。
- 若 C 是 singleton，a=d，因此 k=0；这不是有效新信息。若 R=0，应预声明是否排除完整角色，不可事后按结果选择。
- 交叉代数审查进一步收窄：**|C|=2 时，两个成员的 k 都精确等于46的同组 J**，没有新成员差异；C 为整个邻域时，k 可由已有 raw own/cross 与单删响应恢复。因此，相对46真正需审查的新增信息仅在 **proper 角色 |C|≥3**，不能把所有非零 k 都计入新信息覆盖。
- 局部余向量接近零时有数值放大风险；统一 epsilon 和空集语义，报告退化比例。

### 必要反证

1. **新四象限 SAME_ROLE_SIZE**：保持响应角色与 proper 条件，用 count/proportion 的同容量编码；不要复用旧 common/private SIZE 数字充当对照。
2. **within-role correspondence shuffle**：每端点每角色内部置乱 k 的成员对应。保持旧 event tokens、角色大小、组 J，以及新增 k 的多重集，仅破坏哪个原 token 配哪个 k；报告真实变化及角色内至少二个可异质成员的覆盖。
3. **相同信息接口的普通上下文控制**：额外输入 role-group/remaining-context 的普通 cosine 或均值统计，保持头容量和训练预算。若能解释收益，保留实用组件，但缩小“专属非加性机制”的说法。
4. 现有 RESP_SET、46 COALITION 与 FULL_EVENT 均需保留。只有外部系统胜 NCNC 不够证明新的 k 值得加入。

注意：给控制提供计算 k 的全部充分几何量后，理论上它当然可以恢复 k，不能一面承认 k 是确定解析式，一面要求它超出所有同信息 MLP 的可表示能力。合理问题是固定预算下这种解析编码是否提供实用归纳偏置，而非不可能的信息创造。

## 4. 交叉审查候选二：同端不同角色组的 signed 二阶差分，备选

I_ab=F(S)−F(S−Z_a)−F(S−Z_b)+F(S−Z_a−Z_b)，q/b 分开。最多四角色六对，保留关联而非只压缩为平均绝对值。

可识别差别：46 只看每个单组删除；不同组共同删除的余向量范数涉及组间几何，未必由单组 J 恢复。可以先做 Gram 反例和真实覆盖审查。

但优先级低于 k_w：这是标准离散二阶导，概念上离 Shapley–Taylor/MAGE 很近；项目37 PAIR_SYNERGY 已做同端二删，只是对象从 top-four 个体换成 role groups，不能宣传为新二阶机制。每组摘要仍可能丢掉最重要的成员差异；极端删除会清空余集，解释不稳定。若所有两组覆盖整个邻域，F(0)=0 会把该项退化为已知端点/单组投影组合，须查代数退化。**不建议和 k_w 同时开两套大矩阵，再选最好的一套。**

补充交叉代数结论：只有两个非空角色时，两组 union 即整个邻域，该 I 由空集值、完整值及单组删除值恢复；要讨论超出单组信息的候选，至少需要三个非空角色，并核对对应条件输入实际已经包含哪些量。仅报告 I 非零比例不足以证明新信息覆盖。

## 5. 明确拒绝/降级清单

- 仅加更多 set 层、attention、普通门控：成熟架构，且旧 RG 真图消息未建立胜 SET 的必要性。
- 再换 role 数量、按验证调阈值或温度：会扩大已反复使用 validation 上的搜索，机制没有变。
- 重新包装旧 PAIR_SYNERGY、SHARED_COMPENSATION、TAYLOR_REMAINDER：37 已完整训练，不能当全新方向。
- cross-endpoint q/b 对独立端点邻域同时删除的“交互”：若函数是两侧可加分解，二阶余项恒零。
- 再做 generic ranking/hard negative 充当 L3 机制：V35A 已有直接负面历史，优化目标改变不等于语义编码创新。
- 以强外部 baseline 的总体差距证明新 branch 独立必要：已有 L1/L2 和宿主贡献的混淆未消失。
- 仅因某一个新指标略涨就声明新机制成立；所有固定指标/种子/数据集应完整保留，能够写范围化收益，不需要全指标取胜。

## 6. 独立建议

**首选：仅推进角色条件逐成员 add-back 的无训练可行性检查，包含同旧信息不同 k 的可实现反例、真实有效覆盖、置乱变化率及 SIZE/普通上下文反证。通过之后才预声明一套有限训练。**

这条路线能把论文故事从“一个差值太简单”推进到“个体证据在角色背景变化下的上下文依赖”；故事有明确计算对象，成本可控，有可失败的预测。不能保证指标更高，也不能保证足以成为 Q2/Q3 的独立贡献。若它在同容量 SIZE/普通上下文下没有可用增量，保留现有 RESP 与46的范围化正信号，停止该扩展，不通过更多角色/指标扫描延续叙事。

NOVELTY_VERDICT: INCREMENTAL_DISTINCT_DESIGN_POSSIBLE_NOT_PRIORITY_CONFIRMED

PREFERRED_CANDIDATE: ROLE_CONDITIONED_MEMBER_ADD_BACK

MANDATORY_EXTRA_CONTROL: SAME_RESPONSE_ROLE_SIZE_AND_WITHIN_ROLE_MEMBER_CORRESPONDENCE

TRAINING_EXECUTED_BY_THIS_REVIEW: NO
