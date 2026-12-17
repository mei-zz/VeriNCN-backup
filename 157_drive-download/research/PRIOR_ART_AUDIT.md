# JSC3 文献审计

检索于 2026-11-10。证据缺口是候选级概率边际保持、稀疏支撑协方差和缺失侧反馈是否已有同构实现。检索使用原作者预印本与会议/期刊原文，结合项目既有台账去重。未发现可核实的完全同构工作，检索覆盖并非排他证明。

| 文献 | 核查范围 | 直接重叠、差异与威胁 | 实现 |
|---|---|---|---|
| Wang、Yang、Zhang，NCNC，ICLR 2024 | §5.2 与官方实现 | 高。软共同邻居补全与期望池化是主干已有结构。原版没有在此处声明候选完全独立。V3 需验证固定边际下的额外协方差。 | [论文](https://arxiv.org/html/2302.00890) · [官方代码](https://github.com/GraphPKU/NeuralCommonNeighbor) |
| Zhou、Wan、Du，IECNC，DSE 2025 | §3 方法 | 高。利用邻居概率的信息熵衡量不确定性并更新表示。概率不确定性概念已有，V3 只比较合法联合及对应稀疏支撑。 | [出版社全文](https://link.springer.com/article/10.1007/s41019-024-00267-6) |
| Kim 等，PULL，AAAI 2025 | §3 与源码入口 | 高。对未观测边建潜变量，交替构建期望图和更新预测器。全局期望图传播与目标候选内固定边际的联合统计不同，潜变量补边本身已有。 | [全文](https://arxiv.org/html/2405.11911) · [源码](https://github.com/snudatalab/PULL) |
| Dong、Guo、Chawla，CORE，ACM TKDD 2026 | §3.1–3.2、附录 B.2/C.6 | 高。全图 Complete 后按目标链路局部 Reduce，显式来源编码，编码器共享。V3 不生成修改后的传播图，候选间边只约束候选概率耦合。 | [全文](https://arxiv.org/html/2404.11032) · [DOI](https://doi.org/10.1145/3789200) |
| Xu、Lai，IGLP，KBS 2026 | 摘要与可见 Method 段 | 高且待核。ANA/CNA 已覆盖目标边条件邻居聚合和重叠。出版页完整方法访问受限，不能确定是否包含相关回写。 | [出版社](https://www.sciencedirect.com/science/article/pii/S095070512600818X) |
| Wang、Wang、Zhang，OCN，NeurIPS 2025 | §4–5 与引用表 | 高。不同阶数邻域重叠的正交化和归一。V3 的差异是同一阶候选之间固定边际的概率协方差，不是高阶共邻计数去重。 | [全文](https://arxiv.org/html/2505.19719) · [会议](https://proceedings.neurips.cc/paper_files/paper/2025/hash/f48686238fdf27b68eb8cc2f9abe9097-Abstract-Conference.html) |
| Yao 等，CICN，JoCS 2025 | 出版摘要及可见方法概述 | 中。目标为 3-clique 高阶预测，按共邻聚类互信息编码结构。对组级交互主张形成先例。完整公式未核完。 | [出版社](https://www.sciencedirect.com/science/article/pii/S1877750324003065) |
| Ma 等，Link-MoE，NeurIPS 2024 | 方法和专家分配 | 高。目标边条件的专家混合已存在。V3 的结构归因必须落在缺失腿的侧别回写与图支撑依赖。 | [全文](https://arxiv.org/html/2402.08583) |
| Li 等，MaskGAE，2023；Liu 等，DyGMAE，2025 | 方法与官方摘要 | 高。遮蔽边并恢复、结构/多尺度遮蔽已有先例。V3 的辅助监督是支撑内配对似然，尚无独有收益。 | [MaskGAE](https://arxiv.org/abs/2205.10053) · [DyGMAE](https://proceedings.mlr.press/v286/liu25b.html) |
| Graphs with correlated edges 与因子 Copula | 期刊方法与模型 | 高。相关二元边与条件独立潜因子均有统计学先例。V3 只验证目标边局部的可见见证支撑、固定边际和反馈接口，不能把 Bernoulli 混合当原创。 | [Correlated edge processes](https://academic.oup.com/jrsssa/article/186/3/441/7083542) · [Factor Copula](https://doi.org/10.1007/s11336-013-9387-4) |
| Varin、Reid、Firth，2011 | 配对复合似然综述 §2 | 高。Pairwise composite likelihood 作为估计手段已有。V3 的 NLL 为有效边对上平均二元 NLL。 | [作者稿](https://utstat.toronto.edu/reid/research/varin_reid_firth.pdf) |
| Zaheer 等，Deep Sets；Lee 等，Set Transformer | 方法 | 高。一阶集合池化和通用集合交互皆已有。对照包含同架构参数的一阶候选残差。 | [Deep Sets](https://proceedings.neurips.cc/paper_files/paper/2017/hash/f22e4747da1aa27e363d86d40ff442fe-Abstract.html) · [Set Transformer](https://proceedings.mlr.press/v97/lee19d) |

从 NCNC 向后追踪至 OCN §3/§5.1 及 CORE §3.1。反向检索以 witness covariance、candidate-conditioned correlated Bernoulli、structure-guided masking 为关键词，交叉检查相关边过程、复合似然及近年的掩码工作。IGLP/CICN 公式访问限制仍影响结论，外部强基线公平复跑待筛选后安排。

