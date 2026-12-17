# COSI_NOVELTY_AND_COLLISION_AUDIT

检索工具未挂载独立arXiv/CrossRef MCP，本轮以arXiv、PMLR及作者站原始全文核对。下表依据正文公式，不以摘要判全式重合；访问日期2026-10-24。

| 先行工作/全文 | 正文位置 | 核对式 | 判断 |
|---|---|---|---|
| [HeIHNN](https://arxiv.org/pdf/2401.15587) | §4.1.2 Eq2, §4.3 Eq11 | A_he=H^T H; normalized hyperedge-graph convolution | 超边重叠关系与关系传播已有明确先行；候选条件冻结残差与其全局编码器不同，不能据此声称完整公式相同或完全不重复。 |
| [Shapley-Taylor Interaction Index](https://proceedings.mlr.press/v119/sundararajan20a/sundararajan20a.pdf) | Eq2–6 | delta_ij F(T)=F(T+ij)-F(T+i)-F(T+j)+F(T); weighted subset aggregation | 四项二阶差分是成熟算子。COSI若用该式不构成新算子；不做其加权聚合也不能自称Shapley-Taylor指数。 |
| [A Game-Theoretic Algorithm for Link Prediction](https://arxiv.org/html/1912.12846v1) | §2.1 Eq1; §2.2 Eq2–4 | group closeness nu(S)=sum f(dist(S,v)); semivalue averaging of non-additive pair marginal contributions | 协同/博弈交互用于链接预测已有直接先行。其玩家和价值函数与候选支撑残差不同；具体F和rho需另比，不能仅凭研究任务称新。 |
| [OCN](https://arxiv.org/html/2505.19719v1) | §4.1–4.2, §6 | higher-order CN vectors from powers of A; Gram-Schmidt / polynomial filtering plus normalization | 多阶支撑冗余及高阶CN结构已有针对性处理。不是同一离散二阶残差；但“更多高阶邻居/去冗余”本身不能成为新主张。 |
| [NCN / NCNC](https://arxiv.org/pdf/2302.00890) | Eq6,8–11 | endpoint Hadamard plus common-neighbor embedding sum; NCNC uses predicted soft completion weights P_uij | 候选结构集合池化、节点属性及缺失邻居补全已有先行；预测的补全权重不是读取隐藏真边。未见论文这些式子等同于本轮特定rho差分，但不能从此推断完整新颖。 |
| [Link-MoE](https://arxiv.org/html/2402.08583v1) | §4 Eq1–3 | Y_ij=sigmoid(sum_o G(h_ij)_o E_o(A,X)_ij); two-branch softmax gate | 候选条件多证据加权融合及冻结专家后训练门已有先行。COSI若仅重命名自适应加权，不能称特殊非加性；显式关系乘积也仍需普通双线性强控制。 |
| [Factorization Machines / bilinear](https://www.ismll.uni-hildesheim.de/pub/pdfs/Rendle2010FM.pdf) | §III-A Eq1–3 | bias + sum_i w_i x_i + sum_{i<j}<v_i,v_j>x_i x_j | 二阶乘积及低秩参数化已有。sum rho_ij z_i^T W z_j属于结构掩码双线性家族；新价值若有，只能来自明确的支撑/关系构造及超过M2的证据。 |
| [Set Attention / Set Transformer](https://proceedings.mlr.press/v97/lee19d/lee19d.pdf) | §2 Eq3–5; §3.1 Eq6–10; §3.2 Eq11 | MAB; SAB(X)=MAB(X,X); induced attention and pooling | 集合成员间显式关系建模、配对及更高阶交互不新。这里Set Attention指文中的SAB模块，不虚构另一篇同名论文；结构rho与非加性F需单独规定后才能判完整碰撞。 |

**结论：成熟算子及框架重合已明确；完整COSI全式新颖性NOT_CONFIRMED。** 未得到“完全不重复”的证据，也未声称所有候选条件结构交互都与某一篇完全相同。当前实际停止依据是独立信息探针不通过，而不是仅因有相关文献就否定。
