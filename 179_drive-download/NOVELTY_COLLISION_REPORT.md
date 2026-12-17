# NOVELTY_COLLISION_REPORT

结论：已有原理重合风险高；RACE尚无通过P3对照的新增性能证据，不足以宣布新颖性。以下区分已读公式与访问受限部分。

1. **Link-MoE** §4.1 Eq1：Y_uv=sigmoid(sum_o G(h_uv)_o E_o(A,X)_uv)，§4.2将CN/AA/RA、ShortestPath/Katz/PPR及x_u⊙x_v送入双分支门控，§4.3冻结已训练专家后训练融合。其“不同候选需要不同结构/属性信息”与本题高度相邻。RACE的候选条件融合不能当新问题；若有贡献，须由条件残差的具体约束及相对同输入P3的收益支持。本文未声称Link-MoE已有本项目完全相同残差公式。[全文公式](https://arxiv.org/html/2402.08583v1#S4)

2. **ICLR 2024 Revisiting Link Prediction: a data perspective** 主文Eq1分别表达局部结构概率与远距离属性项beta_uv；§3.3讨论全局/局部结构及属性兼容关系，附录B将PPR作为pi_u(v)+pi_v(u)，并比较cosine/Euclidean属性距离；§4.1提出结构和属性分开的SEAL编码。不能宣称首次发现全局结构补足局部缺失或属性/结构不兼容。其潜空间假设不自动证明本项目所有图都满足。[全文](https://arxiv.org/html/2310.00793v3)

3. **PPR扩散**：Lofgren/Banerjee/Goel §2.2 Lemma1给出pi_s(t)=d_t/d_s*pi_t(s)；§2.3的push残差是计算PPR误差/未传播质量，不等于本项目条件解释残差e−g(c)。PPR本身及双向/近似计算不是创新。[原文公式](https://arxiv.org/html/1507.08705v1#S2.SS2)

4. **条件残差学习**：Chernozhukov等DML的PLR设D=m0(X)+V，先用辅助样本拟合m0，再用V_hat=D−m_hat(X)构造正交化估计；§3使用cross-fitting。这说明残差化与交叉拟合为成熟技术，但DML估计因果/结构参数的正交得分不自动成为链接预测排序损失，也不给相关图查询自动提供独立样本渐近保证。本项目不得只换变量名就声称原创或因果去偏。[§1及§4.1](https://arxiv.org/html/1608.00060v7)

5. **QRel**：核实论文为Relation-sensitive QKV Scoring for link prediction in heterogeneous graphs，DOI 10.1016/j.patcog.2026.114502；出版页面介绍关系条件QKV和按(source,relation)合法尾候选做局部softmax、解耦编码与评分。**方法完整公式未取得：出版社全文403，SSRN页面不可访问，未找到可核验的作者代码。** 因此只记录范围相邻，不捏造其Q/K/V投影或断言公式完全相同/完全不同。期刊卷期显示2026年12月，当前可见出版页面不据此倒推未核实的首发日期。[出版社](https://www.sciencedirect.com/science/article/pii/S0031320326014664)

另外，P4的e−g(c)在给定c及固定g时是可逆重参数化，不增加原始输入信息量。对线性解释器与线性融合头，假设类等价已在本地代数检查复现。若未来收益仅由不同惩罚或额外参数引起，贡献应表述为归纳偏置/正则化，而非发现宿主完全无法访问的新信息。

不以摘要完成QRel公式级去重；该项状态UNRESOLVED。本次没有论文原创性通过结论。
