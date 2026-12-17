# 条件逐成员 add-back：最终新颖性与可行性判定

2026-10-22。独立审查补充，基于 NOVELTY_REVIEW.md、主agent无标签训练缓存覆盖统计及 CONDITIONAL_COUNTEREXAMPLE.json。本agent未连接服务器、训练或访问test。

## 决定

**值得作为唯一下一项有限实验。通过的是可检验研究假设，不是“创新已经成立”。** 不同时展开跨角色 I、更多角色阈值或 loss 变体。

当前最合理的叙事是：**同一个邻居在完整邻域和同角色成员缺席的背景中，提供的预测证据可能不同；按成员保留这种条件变化，可以补充单删和整组删除摘要。** 这是对现有响应集合的具体深化，不能称发明交互算子、因果链接机制或通用 Shapley/Owen 归因。

## 为什么通过前置门槛

主agent报告的 train-cache 无标签统计：proper role 大小≥3 的唯一候选覆盖 Cora31.37%、PubMed34.82%；按 seed0–2 实际训练出现次数加权分别44.70–45.36%、63.04–63.09%。512个无标签候选样本中的相应角色，K非恒定比例为 Cora99.17%（840组）、PubMed100%（1305组）。它们不是已测收益，但消除了“真正有效只占极少数”的明显可行性风险。512候选的组统计不能冒充全cache精确比例。

size2 的 K=J 数值误差小于4.4e−9，验证了代数退化，而不是把它误计成新信息。

六邻居 PSD Gram 图例中，两实例 Gram 最小特征值0.63/0.43；原完整8D事件token与group J最大差约1.11e−16，新 K最大差0.0053113。这是一个可实现的实值属性星形图例，说明 **旧事件token及组J不能普遍唯一决定 K**。

反例边界必须原样保留：属性可带符号，不是 binary bag-of-words 属性反例；完整节点属性和 GNN embeddings 会变化，因此没有证明整个 NCNC+I1+I2 宿主不可恢复 K，也没有证明这些差别和标签相关。

角色间 I 同样可能有不低覆盖，不能因叙事需要声称它必然稀疏。选择 K 的理由是成员级信息对象、自然复用既有SET及可实现反例更直接，不是已经用稀疏门槛否定 I。

## 仍然最危险的普通解释

K的计算涉及 ||R+x_w||，其中包含 Rᵀx_w。因此，新信息可能主要是 **成员与角色外余群的普通语义一致性**。所谓“反事实”“高阶”词汇不能让这个事实消失。

比较普通role-conditional cosine/余群均值的同容量MLP是必要的。若它达到相同收益，仍可保留解析 K 作为低成本归纳偏置或具体编码实现，但不得声称发现普通语义几何无法表达的新相互作用原理。若控制拥有全部充分几何量，它在表示上可以恢复K；不应要求数学上不可能的“完全同信息但不可恢复”。

此外，符号角色大小可能独立含有信息；旧38已证SIZE可解释部分ROLE效应，新实验必须把新四象限size/proportion控制补上。

## 唯一下一实验的最低控制集

1. 当前46 COALITION及原RESP_SET：复用完全相同协议记录，避免把同等容量/初始化差异误当方法收益。
2. 新K模型：明确是否以两列K替换46两列J，还是追加；不可为不同臂改变信息和头尺寸又称单变量比较。
3. within-role K成员对应置乱：保持旧token、组J、角色及大小、新K多重集，破坏 K与原事件对应；报告实际改变率。若比较模型不显式输入J，仍应在缓存审查时保持它不变。
4. 同容量新四象限size/proportion模型。
5. 同容量普通余群cosine/均值模型；需要区分“多一点背景属性”与“解析条件响应”有效。

训练前固定重点AP/AUC，同时完整保存MRR、Hits、CE及逐种子结果。允许有范围指标收益，不要求所有指标所有数据集取胜。若主要结果只在事后挑选的小群或某个seed出现，保留探索性记录，不把它写成已有稳健支撑。

## 投稿主张上限

当前仅可写：**提出并检验角色条件的成员响应编码，补充现有单事件/群摘要的表示信息。** 性能和机制尚待训练。

若新K在预定指标上胜过size、普通余群几何、置乱且跨种子方向一致：可写“该具体编码及成员对应提供有控制支持的判别增量”，并如实限制数据集范围。

若只胜旧RESP/外部模型而未胜普通几何：可写具体解析编码/系统设计有效；不要声称条件交互必要。

若不胜size或置乱：保留46 PubMed等已有正信号，停止K这条分支，不以更改role数/epsilon/指标继续救援。

SUBSEQUENT_EXPERIMENT: ROLE_CONDITIONED_MEMBER_ADD_BACK_ONLY

NOVELTY_STATUS: SPECIFIC_INCREMENTAL_DESIGN_PLAUSIBLE_NOT_PRIORITY_CONFIRMED

THEORY_STATUS: OLD_EVENT_AND_GROUP_SUMMARY_NONDETERMINATION_ONLY

PERFORMANCE_STATUS: NOT_YET_TESTED

GUARANTEE_OF_ORIGINALITY_OR_PUBLICATION: NO

## 已核实近邻文献

经典离散交互与背景边际贡献已有：[Shapley–Taylor](https://proceedings.mlr.press/v119/sundararajan20a.html)、[MAGE](https://arxiv.org/abs/2405.14352)。子图coalition与图扰动也已有：[SubgraphX](https://proceedings.mlr.press/v139/yuan21c.html)、[PREM-SEAL](https://link.springer.com/article/10.1007/s44443-026-00849-6)。本项目的可审查差异是解析双通道成员条件响应作为链接预测输入，不能从未检索到同式推导原创保证。详细与NCNC、LPFormer、NORA及项目37/38的区别见NOVELTY_REVIEW.md。
