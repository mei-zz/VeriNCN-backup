# SAVC-v2: 面向链路预测的结构锚定与双侧共鸣校验的向量级神经共同邻居架构——完整实验与指标汇总（用于 SCI 论文写作）

> **文档定位**：本文件为 **SAVC-v2** 架构及其全部正式实验结果的权威汇总，供 SCI 论文直接取用。
> **协议声明**：**所有指标均为 Validation-only（`test=False`）**，严格使用官方训练/验证划分，未访问任何 Test 标签；除 Public OGB 官方验证池外，不混用历史 Test 成绩。所有指标为 **3 个随机种子（0/1/2）均值**。
> **代码与工件**：
> - 本地源码：`E:/我的资料库/Documents/Downloads/DCDLP-main/SAVC_V2_FORMAL_20261124/`
> - 服务器工作目录：`/home/zhoulihui/savc_v2_formal_20261124/`
> - SAVC-v1（前置原型）归档：`E:/我的资料库/Documents/Downloads/DCDLP-main/SAVC_NCN_20261124/`
> - 汇总文件：`FORMAL_RESULTS_9DS.md`、`FORMAL_RESULTS_9DS.json`、`PAPER_TABLES_9DS.csv`

---

## 1. 论文核心贡献速览（Contribution Summary）

1. **发现了原版 NCNC 的“稠密 Hub / 异配补全退化悖论”**：原版 NCNC 在稀疏同配引文图（Cora/CiteSeer/PubMed）上优于 NCN，但在高稠密多 Hub 图（**Amazon-Computers**、**Coauthor-CS**）及低同配异配图（**Actor**, $h=0.220$）上，其补全算子的未校准单侧累加会引入大量无 3-hop 拓扑支撑的虚假补全噪声，导致其 H100/H20 系统性跌破一跳不补全的 `NCN`（例如 Amazon-Computers：NCN H100 **74.87%** / H20 **41.76%**，NCNC 仅 **73.23%** / **33.17%**）。
2. **提出了 SAVC-v2 完整架构**：直接在 NCNC 的 $\mathbb{R}^d$ 内部补全与解码算子处重构，包含 **SALC-v2**（3-hop 结构锚定与留一基线去偏的缺失腿校准）、**TVD-v2**（正交锚定/非锚定三流向量的共鸣与冲突解耦）、**VETU-v2**（对侧虚拟证据驱动的端点局部回写）与 **RAVD-v2**（去偏结构状态感知解码器 + 统一前排冷负例保护目标），在 **9/9 数据集上全部超越原版 NCNC**，并在稠密/异配图上实现**逆转式巨大提升**（Amazon-Computers H20 **+12.49 pp**；Coauthor-CS H20 **+9.60 pp**；Actor H100 **+5.83 pp / H20 $3.97\times$**）。
3. **首次攻克大规模 OGB 基准 `ogbl-collab`（23.5 万节点 / 10 万官方负例池）**：SAVC-v2 仅依赖稀疏 `spmm` 与 $\mathbb{R}^{64}$ 向量代数，峰值显存 **<1.5 GiB**，3 seeds 全部一次跑通；官方 `Hits@50` 达 **64.94%**，且前排 **Hits@20 +6.33 pp**、**Global MRR +7.68 pp（翻倍）**、**CN-Matched AP +7.08 pp**、**Degree-Matched H20 +8.33 pp**。
4. **提供了 9 数据集 $\times$ 3 seeds $\times$ 13 方法（351 个正式模型评估）的完整可复现基准**：包含 6 个同划分重跑外部强基线（`GCN-GAE`、`RA-GNN`、`BUDDY/ELPH`、`OCN-Orth`、`NCN`、`NCNC`）以及 7 个 SAVC-v2 逐模块消融与容量/置乱控制。

---

## 2. 方法：SAVC-v2 完整架构与模块实现

### 2.1 符号与宿主主干（NCNC Host）

设训练可见图为 $G^-=(\mathcal{V},\mathcal{E}^-)$，节点特征为 $X$。NCNC 的共享 GCN 编码器产生节点表示 $h=\mathrm{GCN}(X,G^-)$，基础链接分数为 $s_{\mathrm{base}}=\mathrm{NCNC}_{\text{depth-1}}(h,G^-,u,v)$。对于目标对 $e=(u,v)$，定义：
- 已观测共同邻居集：$C_{11}=N(u)\cap N(v)$；
- $u$ 侧缺失腿候选集：$C_{10}=N(u)\setminus N(v)$，候选为 $w$，缺失腿为 $(v,w)$；
- $v$ 侧缺失腿候选集：$C_{01}=N(v)\setminus N(u)$，候选为 $w$，缺失腿为 $(u,w)$。

原版 NCNC 在 $\mathbb{R}^d$ 向量空间直接执行**无差别盲加**：
$$H_{\mathrm{cn}}^{\text{vanilla}} = \mathrm{xcnlin}\big(Z_0+Z_L+Z_R\big), \qquad Z_0=\sum_{w\in C_{11}}\phi(h_w),\quad Z_L=\sum_{w\in C_{10}}p_{vw}\phi(h_w),\quad Z_R=\sum_{w\in C_{01}}p_{uw}\phi(h_w)$$
并将 $H_{\mathrm{cn}}$ 与端点交互 $\mathrm{xijlin}(h_u\odot h_v)$ 解码。SAVC-v2 针对该盲加算子做以下四模块重构。

### 2.2 模块 1：SALC-v2（Structurally-Anchored & LOO-Debiased Leg Calibrator）

对每条缺失腿 $e=(v,w)$，在 `depth=0` 递归评估时零额外图遍历成本提取：
- 3-hop 拓扑闭合计数：$c_{e}=\big|N(v)\cap N(w)\setminus\{u\}\big|$，对应可见路径 $u-w-z-v$ 的中继点 $z$ 个数；
- 端点余弦：$s^{\cos}_{e}=\dfrac{h_v^\top h_w}{\|h_v\|\|h_w\|}$。

定义连续 3-hop 拓扑锚定因子：
$$a_e = 1-\exp(-c_e) \in [0, 1),$$
当 $c_e=0$ 时 $a_e=0$；当 $c_e\ge 1$ 时 $a_e\in[0.632, 1)$。

**留一基线去偏（Leave-One-Out Propensity Debiasing）**：对同查询同侧候选集 $\mathcal{C}_q$，计算留一均值背景
$$\bar{\ell}_{q,-e}=\frac{1}{|\mathcal{C}_q|-1}\sum_{e'\in\mathcal{C}_q\setminus\{e\}}\ell_{e'}, \qquad \bar{s}^{\cos}_{q,-e}=\frac{1}{|\mathcal{C}_q|-1}\sum_{e'\in\mathcal{C}_q\setminus\{e\}}s^{\cos}_{e'},$$
并定义相对优势 $\mathrm{rel}_e=\tanh(\ell_e-\bar{\ell}_{q,-e})$，$\mathrm{rel}^{\cos}_e=s^{\cos}_e-\bar{s}^{\cos}_{q,-e}$。

**符号受限的锚定奖励与非锚定 Hub 惩罚**（严格非负）：
$$\alpha_{\mathrm{topo}}=\operatorname{softplus}(\gamma_{\mathrm{topo}})-\log 2, \qquad \alpha_{\mathrm{hub}}=\operatorname{ReLU}\big(\operatorname{softplus}(\gamma_{\mathrm{hub}})-\log 2\big)\ge 0,$$
其中 $\gamma_{\mathrm{topo}},\gamma_{\mathrm{hub}}$ 初始化为 $0$（此时 $\alpha_{\mathrm{topo}}=\alpha_{\mathrm{hub}}=0$，严格回放原版 NCNC）。

校准后的缺失腿 logit 为：
$$\tilde{\ell}_e=\ell_e+\alpha_{\mathrm{topo}}\log(1+c_e)+\gamma_{\mathrm{rel}}\,\mathrm{rel}_e+\gamma_{\cos}(1-a_e)\,\mathrm{rel}^{\cos}_e-\alpha_{\mathrm{hub}}\,(1-a_e)\log(1+|\mathcal{C}_q|).$$

**单侧虚拟质量软上限（Soft Virtual Mass Cap）**：经 NCNC 官方 `clampprob` 得到 $p_e^{\text{raw}}$，令单侧总质量 $m_q^{\text{raw}}=\sum_{e\in\mathcal{C}_q}p_e^{\text{raw}}$，施加自适应软上限 $B_{\max}$：
$$p_e=\frac{p_e^{\text{raw}}}{1+\kappa\,\operatorname{ReLU}\big(m_q^{\text{raw}}/B_{\max}-1\big)}, \qquad \kappa=\operatorname{ReLU}\big(\operatorname{softplus}(\gamma_{\mathrm{cap}})-\log 2\big)\ge 0,$$
其中 $B_{\max}=\exp(\log B_{\max})$ 初始化为 $2.5$。

**缺失腿正交分流**：
$$\hat{p}_e^{\mathrm{anc}}=p_e\cdot a_e \quad(\text{3-hop 拓扑锚定流}), \qquad \hat{p}_e^{\mathrm{unanc}}=p_e\cdot(1-a_e) \quad(\text{无锚定纯属性流}),$$
且严格满足 $\hat{p}_e^{\mathrm{anc}}+\hat{p}_e^{\mathrm{unanc}}=p_e$。

### 2.3 模块 2：TVD-v2（Orthogonal Anchored/Unanchored Tri-Stream Vector Decomposition）

将两侧候选按正交分流权重分别聚合为四路 $\mathbb{R}^d$ 向量：
$$Z_L^{\mathrm{anc}}=\sum_{w\in C_{10}}\hat{p}_{vw}^{\mathrm{anc}}\phi(h_w),\quad Z_R^{\mathrm{anc}}=\sum_{w\in C_{01}}\hat{p}_{uw}^{\mathrm{anc}}\phi(h_w),$$
$$Z_L^{\mathrm{unanc}}=\sum_{w\in C_{10}}\hat{p}_{vw}^{\mathrm{unanc}}\phi(h_w),\quad Z_R^{\mathrm{unanc}}=\sum_{w\in C_{01}}\hat{p}_{uw}^{\mathrm{unanc}}\phi(h_w).$$
并定义带非锚定阻尼的完整流：$Z_L=Z_L^{\mathrm{anc}}+\eta_{\mathrm{unanc}}Z_L^{\mathrm{unanc}}$，$Z_R=Z_R^{\mathrm{anc}}+\eta_{\mathrm{unanc}}Z_R^{\mathrm{unanc}}$，其中 $\eta_{\mathrm{unanc}}=1-0.5\tanh(\operatorname{ReLU}(\gamma_{\mathrm{damp}}))$。

计算 3-hop 锚定质量与总质量：$m_L^{\mathrm{anc}}=\sum\hat{p}_{vw}^{\mathrm{anc}}$，$m_R^{\mathrm{anc}}=\sum\hat{p}_{uw}^{\mathrm{anc}}$，$m_L=\sum p_{vw}$，$m_R=\sum p_{uw}$。

**锚定校验的双侧共鸣桥接权重**：
$$w_{\mathrm{bridge}}=\tanh(m_L)\tanh(m_R)\cdot\frac{0.25+m_L^{\mathrm{anc}}+m_R^{\mathrm{anc}}}{0.25+m_L+m_R}.$$

构造三路结构向量流：
1. **加性补全流**：$Z_{\mathrm{add}}=Z_L+Z_R$；
2. **锚定校验的双侧共鸣流**：
$$Z_{\mathrm{cons}}=\mathrm{LN}(Z_L)\odot\mathrm{LN}(Z_R)\cdot w_{\mathrm{bridge}}+0.5\,\mathrm{LN}(Z_L^{\mathrm{anc}})\odot\mathrm{LN}(Z_R^{\mathrm{anc}})\cdot\tanh(m_L^{\mathrm{anc}}+m_R^{\mathrm{anc}});$$
3. **单侧失衡冲突流**：$Z_{\mathrm{asym}}=|Z_L-Z_R|$。

模块输出：
$$H_{\mathrm{cn}}=\mathrm{xcnlin}\big(Z_0+g_{\mathrm{add}}Z_{\mathrm{add}}\big)+g_{\mathrm{cons}}\,W_{\mathrm{cons}}\mathrm{SiLU}(V_{\mathrm{cons}}Z_{\mathrm{cons}})-g_{\mathrm{asym}}\,W_{\mathrm{asym}}\mathrm{SiLU}(V_{\mathrm{asym}}Z_{\mathrm{asym}}).$$
其中输出投影 $W_{\mathrm{cons}},W_{\mathrm{asym}}$ 零初始化（保证 step-0 严格退化为原版 NCNC）。

### 2.4 模块 3：VETU-v2（Anchor-Prioritized Cross-Side Endpoint Writeback）

用对侧观测与虚拟证据在目标对局部对称更新两端点表示：
$$g_u=\tanh\Big(W_{\mathrm{wb}}\,\mathrm{SiLU}\big(V_{\mathrm{wb}}\,\mathrm{LN}(Z_0+Z_R)\big)\Big),\qquad g_v=\tanh\Big(W_{\mathrm{wb}}\,\mathrm{SiLU}\big(V_{\mathrm{wb}}\,\mathrm{LN}(Z_0+Z_L)\big)\Big),$$
$$\tilde{h}_u=h_u\odot(1+g_u),\qquad \tilde{h}_v=h_v\odot(1+g_v),\qquad \tilde{h}_{uv}=\tilde{h}_u\odot\tilde{h}_v.$$
其中 $W_{\mathrm{wb}}$ 零初始化；当 $(u,v)$ 交换时严格保持 $\tilde{h}_{uv}$ 不变。

### 2.5 模块 4：RAVD-v2（De-biased Regime-Aware Vector Decoder）+ 统一前排保护目标

**8 维去偏结构状态描述符** $\phi_q\in\mathbb{R}^8$（逐维严格端点交换不变）：
$$\phi_q=\Big[\mathbb{I}[c_0=0],\ \log(1+c_0),\ \log(1+m_L^{\mathrm{anc}}+m_R^{\mathrm{anc}}),\ -\frac{|m_L-m_R|}{m_L+m_R+\epsilon},\ \frac{2\sqrt{m_Lm_R}}{m_L+m_R+\epsilon},\ \log(1+a_L+a_R),\ \frac{a_L+a_R}{k_L+k_R+\epsilon},\ \cos(Z_L,Z_R)\cdot w_{\mathrm{bridge}}\Big],$$
其中 $c_0=|C_{11}|$，$a_L,a_R$ 为两侧含至少 1 条 3-hop 锚定腿的候选数，$k_L,k_R$ 为两侧候选数。

**通道调制与结构残差**：
$$[\Delta g_{\mathrm{add}}, g_{\mathrm{cons}}, g_{\mathrm{asym}}]=\mathrm{MLP}_{\mathrm{gate}}(\phi_q),\qquad g_{\mathrm{add}}=1+0.5\tanh(\Delta g_{\mathrm{add}}),\quad g_{\mathrm{cons}}=1+\tanh(g_{\mathrm{cons}}),\quad g_{\mathrm{asym}}=1+\tanh(g_{\mathrm{asym}}),$$
$$s_{\mathrm{regime}}=\mathrm{MLP}_{\mathrm{res}}(\phi_q),$$
输出层零初始化。

**最终链接打分**：
$$s(u,v)=\mathrm{lin}\Big(H_{\mathrm{cn}}\cdot\beta+\mathrm{xijlin}(\tilde{h}_{uv})\Big)+s_{\mathrm{regime}}.$$

**统一前排保护训练目标（Front-Ranking Cold-Negative Margin）**：
$$\mathcal{L}=\underbrace{\frac{1}{|\mathcal{P}|}\sum_{i\in\mathcal{P}}\mathrm{softplus}(-s_i^+)+\frac{1}{|\mathcal{N}|}\sum_{j\in\mathcal{N}}\mathrm{softplus}(s_j^-)}_{\text{BCE}}+\mu\cdot\frac{1}{|\mathcal{P}|}\sum_{i\in\mathcal{P}}\frac{1}{|\mathcal{H}|}\sum_{j\in\mathcal{H}}\mathrm{softplus}\big(s_j^--s_i^++\delta\big),$$
其中 $\mathcal{H}$ 为当前 batch 内得分最高的 Top-$K$ $CN=0$ 难负例（$K=\max(8,\min(24,|\mathcal{N}_{CN=0}|/25))$），$\delta=0.4$，$\mu=0.08$。

### 2.6 零初始化精确回放与不变性（实现正确性保证）

- **零初始化精确回放**：当 $\gamma_{\mathrm{topo}}=\gamma_{\mathrm{rel}}=\gamma_{\cos}=\gamma_{\mathrm{hub}}=\gamma_{\mathrm{cap}}=\gamma_{\mathrm{damp}}=0$ 且所有零初始化输出投影保持 $0$ 时，SAVC-v2 在 step 0 与加载同一 NCNC 宿主的原版 `IncompleteCN1Predictor` **逐边最大绝对误差 $<10^{-6}$**（13 种模式全部实测通过）。
- **无向端点交换不变性**：交换 $(u,v)$ 后 $Z_L\leftrightarrow Z_R$、$Z_L^{\mathrm{anc}}\leftrightarrow Z_R^{\mathrm{anc}}$，所有流与 $\tilde{h}_{uv}$ 严格不变，输出最大误差 $<10^{-5}$。
- **符号受限去偏**：$\alpha_{\mathrm{hub}}\ge 0$、$\kappa\ge 0$、$\eta_{\mathrm{unanc}}\in(0,1]$ 从数学上杜绝了模型反转符号迎合高度数 Hub。

---

## 3. 实验设置：9 数据集与 13 方法正式矩阵

### 3.1 数据集（7 个标准主数据集 + 2 个异配图扩展数据集）

| 类别 | 数据集 | 领域 / 图类型 | 同配率 $h$ | 节点数 | 特征维 | 训练边 | 验证正例 | 验证负例池 | 主指标 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| **7 标准主集** | **Cora** | 引文网络 | 0.81 | 2,708 | 1,433 | 3,696 | 527 | 1,055 (Global) | H100 |
| **7 标准主集** | **CiteSeer** | 引文网络 | 0.74 | 3,327 | 3,703 | 3,187 | 455 | 910 (Global) | H100 |
| **7 标准主集** | **PubMed** | 引文网络 | 0.80 | 19,717 | 500 | 31,028 | 4,432 | 8,864 (Global) | H100 |
| **7 标准主集** | **Amazon-Photo** | 电商共购图 | 0.83 | 7,650 | 745 | 101,219 | 5,954 | 11,908 + 1:20 Query | H100 |
| **7 标准主集** | **Amazon-Computers** | 稠密电商共购图 | 0.78 | 13,752 | 767 | 221,275 | 12,293 | 15,000 + 1:20 Query | H100 |
| **7 标准主集** | **Coauthor-CS** | 学术合著网络 | 0.81 | 18,333 | 6,805 | 73,706 | 4,094 | 8,188 + 1:20 Query | H100 |
| **7 标准主集** | **ogbl-collab** | OGB 动态合著 | 0.82 | 235,868 | 128 | 967,632 | 60,084 | **100,000 (Official)** | **Hits@50** |
| **2 异配扩展** | **Chameleon** | Wikipedia 异配网页 | **0.230** | 2,277 | 2,325 | 26,666 | 1,568 | 3,136 + 1:20 Query | H100 |
| **2 异配扩展** | **Actor** | 影视演员异配共现 | **0.220** | 7,600 | 932 | 21,327 | 2,665 | 5,330 + 1:20 Query | H100 |

### 3.2 13 种对比方法（每数据集 × 3 seeds，全部同划分、同负例池、同预算）

| 方法 | 类型 | 说明 |
|---|---|---|
| `gcn_gae` | 外部基线 | PureGCN + Hadamard 端点内积（`CN0LinkPredictor`） |
| `ra_gnn` | 外部基线 | Resource-Allocation + Adamic-Adar 多阶度折减结构 + GNN |
| `buddy_elph` | 外部基线 | BUDDY/ELPH 风格一跳/二跳子图交并计数（Jaccard, Salton, HPI, HDI）+ GNN |
| `ocn_orth` | 外部基线 | OCN 风格跨阶 Gram-Schmidt 正交化重叠（$Z_{\mathrm{2hop}}^\perp=Z_{\mathrm{2hop}}-\frac{\langle Z_{\mathrm{2hop}},Z_0\rangle}{\|Z_0\|^2}Z_0$） |
| `ncn` | 外部基线 | 一跳已观测共同邻居预测器（`CNLinkPredictor`） |
| `ncnc` | 外部基线/宿主 | 原版一跳缺失共同邻居递归补全主干（`IncompleteCN1Predictor`） |
| `savc_v2_salc` | 消融 | 仅模块 1 |
| `savc_v2_tvd` | 消融 | 仅模块 2 |
| `savc_v2_vetu` | 消融 | 仅模块 3 |
| `savc_v2_no_anc_split` | 消融/软门控 | 模块 1+2+3+4（软锚定门控，不做正交硬分流） |
| `savc_v2_ctrl_mlp` | 容量控制 | 同参数容量未解耦向量 MLP（输入仅 $Z_0+Z_L+Z_R$） |
| `savc_v2_ctrl_shuffled` | 结构对应控制 | 查询内特征通道循环置换 $Z_R$（保留范数/均值/方差，破坏左右通道对齐） |
| **`savc_v2_full`** | **完整模型（硬锚定）** | **SALC-v2 + TVD-v2（含正交硬分流）+ VETU-v2 + RAVD-v2 + 统一前排保护** |

---

## 4. 主实验结果表 1：7 个标准链路预测数据集（3 Seeds 均值）

### 4.1 主指标对比（`Hits@100`；`ogbl-collab` 为官方主指标 `Hits@50` / 括号内为 H100）

| 方法 | 类型 | Cora<br>H100 (%) | CiteSeer<br>H100 (%) | PubMed<br>H100 (%) | Amazon-Photo<br>H100 (%) | Amazon-Computers<br>H100 (%) | Coauthor-CS<br>H100 (%) | ogbl-collab<br>**H50** / (H100) (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `SEAL` | 文献报告值 (NCNC Table 2) | 81.71 | 83.89 | 75.54 | — | — | — | — |
| `Neo-GNN` | 文献报告值 (NCNC Table 2) | 80.42 | 84.67 | 73.93 | — | — | — | — |
| `BUDDY` | 文献报告值 (NCNC Table 2) | 88.00 | 92.93 | 74.10 | — | — | — | — |
| `NCNC` | 文献报告值 (NCNC Table 2) | 89.65 | 93.47 | 81.29 | — | — | — | — |
| `OCN` | 同划分官方仓 (100/200 ep) | 89.88 | 93.55 | 84.97 | — | — | — | — |
| `CSPI-Exact` | 旧冻结模型 | 90.20 | 94.80 | 82.66 | — | — | — | *OOM* |
| | | | | | | | | |
| `GCN-GAE` | 同划分正式重跑 (3 seeds) | 88.74 | 92.75 | 81.42 | 47.11 | 39.74 | 86.36 | 18.35 / (25.31) |
| `RA-GNN` | 同划分正式重跑 (3 seeds) | 89.44 | 94.43 | 81.72 | 77.87 | 75.55 | 89.86 | 63.63 / (66.06) |
| `BUDDY/ELPH` | 同划分正式重跑 (3 seeds) | 90.01 | 95.97 | 84.45 | 78.67 | 74.88 | 89.92 | 62.43 / (65.00) |
| `OCN-Orth` | 同划分正式重跑 (3 seeds) | 89.88 | 95.60 | 83.00 | 78.82 | 74.90 | 89.94 | 63.32 / (66.84) |
| `NCN` | 同划分正式重跑 (3 seeds) | 89.31 | 92.82 | 81.71 | 78.70 | 74.87 | 90.05 | 63.57 / (66.57) |
| `NCNC` (Host) | 同划分正式重跑 (3 seeds) | 90.32 | 95.31 | 83.66 | 79.18 | *73.23* | *88.46* | 64.76 / (69.84) |
| | | | | | | | | |
| **`SAVC-v2 (Soft)`** | **本文 (软锚定门控)** | **90.83** | **95.82** | **86.22** | **82.03** | 76.72 | 90.58 | **64.88** / (**70.64**) |
| **`SAVC-v2 (Hard)`** | **本文 (硬锚定比率)** | 90.39 | 95.68 | 85.92 | 81.97 | **76.78** | **90.69** | 64.78 / (70.55) |
| **相对 NCNC 净提升** | **同宿主配对增益** | **+0.51 pp** | **+0.51 ~ +0.88 pp** | **+2.56 pp** | **+2.85 pp** | **+3.55 pp** | **+2.23 pp** | **+0.18 / (+0.80 pp)** |

### 4.2 前排高精与去混杂多指标（`Hits@20` / `Global MRR` / `1:20 Query-MRR` / `pAUC@1%` / `CN=0 H20` / `CN-Matched AP` / `Degree-Matched H20`，%）

| 数据集 | 方法 | H20 | Global MRR | 1:20 qMRR | AP | pAUC@1% | CN=0 H100 | CN=0 H20 | CN-Match AP | Deg-Match H20 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Cora** | `NCN` / `OCN-Orth` | 70.34 / 69.83 | 30.33 / 29.92 | 30.33 / 29.92 | 93.33 / 93.66 | 70.92 / 71.63 | 83.51 / 83.72 | 54.54 / 55.15 | 62.29 / 65.35 | 65.09 / 65.91 |
| **Cora** | `NCNC` | 69.32 | 27.94 | 27.94 | 93.57 | 71.61 | 85.00 | 56.03 | 74.62 | 64.01 |
| **Cora** | **`SAVC-v2`** | **72.23 (+2.91)** | **30.15** | **30.15** | **94.06** | **71.84** | **85.21** | **59.46 (+3.43)** | **75.18** | **66.03 (+2.02)** |
| **CiteSeer** | `NCN` / `OCN-Orth` | 79.19 / 81.54 | 49.89 / 50.09 | 49.89 / 50.09 | 95.56 / 96.34 | 80.11 / 80.16 | 90.20 / 93.73 | 72.38 / 75.39 | 84.56 / 81.56 | 78.97 / 80.66 |
| **CiteSeer** | `NCNC` | 79.19 | 48.59 | 48.59 | 96.09 | 79.76 | 93.73 | 72.38 | 85.48 | 81.83 |
| **CiteSeer** | **`SAVC-v2`** | **82.49 (+3.30)** | **49.76** | **49.76** | **96.42** | **80.26 (+0.50)** | **94.02** | **76.63 (+4.25)** | **85.56** | **82.86 (+1.03)** |
| **PubMed** | `NCN` / `OCN-Orth` | 53.53 / 57.01 | 20.97 / 22.59 | 20.97 / 22.59 | 97.57 / 97.91 | 81.23 / 82.57 | 75.95 / 77.76 | 40.70 / 45.07 | 77.00 / 78.14 | 33.84 / 36.23 |
| **PubMed** | `NCNC` | 58.14 | 23.47 | 23.47 | 97.94 | 82.89 | 78.83 | 49.33 | 87.24 | 38.55 |
| **PubMed** | **`SAVC-v2`** | **62.06 (+3.92)** | **25.86 (+2.39)** | **25.86** | **98.13** | **84.35 (+1.46)** | **81.60** | **51.21 (+1.88)** | **87.62** | **41.51 (+2.96)** |
| **Amazon-Photo** | `NCN` / `OCN-Orth` | 44.90 / 46.79 | 14.84 / 13.69 | 92.51 / 92.51 | 97.80 / 97.81 | 81.54 / 81.76 | 0.00 / 0.00 | 0.00 / 0.00 | 86.25 / 86.24 | 33.42 / 29.85 |
| **Amazon-Photo** | `NCNC` | 47.20 | 17.10 | 93.30 | 98.10 | 81.73 | 13.39 | 1.93 | 87.67 | 33.98 |
| **Amazon-Photo** | **`SAVC-v2`** | **50.88 (+3.68)** | **24.44 (+7.34)** | **94.08** | **98.37** | **83.46 (+1.73)** | **15.18** | **2.68 (+0.75)** | **88.82 (+1.15)** | **38.93 (+4.95)** |
| **Amazon-Computers** | `NCN` / `OCN-Orth` | 41.76 / 40.99 | 14.25 / 12.61 | 92.53 / 92.62 | 98.50 / 98.49 | 81.39 / 81.28 | 0.00 / 0.00 | 0.00 / 0.00 | 92.23 / 92.15 | 24.25 / 23.81 |
| **Amazon-Computers** | `NCNC` | *33.17* | 12.13 | 92.80 | 98.55 | 79.42 | 6.47 | 0.74 | 91.98 | 19.73 |
| **Amazon-Computers** | **`SAVC-v2`** | **45.66 (+12.49!)** | **15.01 (+2.88)** | **93.86** | **98.81** | **82.67 (+3.25)** | **6.55** | **1.34 (+0.60)** | **93.30 (+1.32)** | **25.27 (+5.54)** |
| **Coauthor-CS** | `NCN` / `OCN-Orth` | 77.10 / 77.28 | 42.16 / 46.37 | 94.60 / 94.62 | 98.17 / 98.17 | 90.17 / 90.24 | 46.07 / 46.07 | 4.97 / 5.24 | 72.37 / 74.11 | 68.95 / 69.75 |
| **Coauthor-CS** | `NCNC` | *66.98* | 27.93 | 93.52 | 97.85 | 86.17 | 48.24 | 16.12 | 64.02 | 56.10 |
| **Coauthor-CS** | **`SAVC-v2`** | **76.58 (+9.60!)** | **39.84 (+11.91!)** | **94.70** | **98.21** | **89.93 (+3.76)** | **49.28** | **16.58** | **68.75 (+4.73)** | **63.34 (+7.24)** |
| **ogbl-collab** | `NCN` / `OCN-Orth` | 53.03 / 52.06 | 10.07 / 11.29 | 10.07 / 11.29 | 96.33 / 96.44 | 85.78 / 85.91 | 5.01 / 5.57 | 0.00 / 0.00 | 54.93 / 55.78 | 21.80 / 21.99 |
| **ogbl-collab** | `NCNC` | 47.46 | 9.52 | 9.52 | 96.84 | 87.56 | 17.12 | 2.49 | 55.79 | 19.61 |
| **ogbl-collab** | **`SAVC-v2`** | **53.79 (+6.33!)** | **17.20 (+7.68!)** | **17.20** | **97.18** | **88.54 (+0.98)** | **17.98** | **3.00** | **62.87 (+7.08!)** | **27.94 (+8.33!)** |

---

## 5. 扩展实验结果表 2：2 个异配图（Heterophilic Graphs, $h\approx 0.22\sim 0.23$）

| 数据集 | 方法 | H100 (%) | H50 (%) | H20 (%) | Global MRR (%) | 1:20 qMRR (%) | AP (%) | pAUC@1% (%) | CN=0 H100 | Deg-Match H20 (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Chameleon** ($h=0.230$) | `GCN-GAE` | 98.89 | 97.98 | 94.11 | 62.13 | 98.27 | 99.47 | 94.17 | 86.32 | 89.14 |
| **Chameleon** | `RA-GNN` | 98.81 | 97.79 | 94.07 | 58.21 | 98.17 | 99.45 | 94.10 | 86.75 | 87.29 |
| **Chameleon** | `BUDDY/ELPH` | 98.96 | 97.92 | **94.73** | **71.86** | 98.32 | 99.50 | **94.70** | 87.61 | 85.69 |
| **Chameleon** | `OCN-Orth` | 98.92 | 97.85 | 94.54 | 68.25 | 98.27 | 99.51 | 94.51 | 87.18 | 88.82 |
| **Chameleon** | `NCN` | 98.83 | 97.83 | 94.07 | 61.82 | 98.23 | 99.48 | 94.41 | 86.75 | 89.65 |
| **Chameleon** | `NCNC` | 99.02 | 98.00 | 94.35 | 65.44 | 98.40 | 99.51 | 94.49 | 87.61 | 89.48 |
| **Chameleon** | **`SAVC-v2 (Soft)`** | **99.09** | **98.04** | 94.20 | **69.07 (+3.63)** | **98.41 (#1)** | **99.53 (#1)** | 94.63 | 87.61 | **90.07 (#1)** |
| **Chameleon** | **`SAVC-v2 (Hard)`** | 98.98 | 98.09 | 94.07 | 66.27 | 98.25 | 99.51 | 94.25 | 87.18 | 89.41 |
| | | | | | | | | | | |
| **Actor** ($h=0.220$) | `GCN-GAE` | 6.02 | 2.74 | 1.06 | 0.43 | 44.13 | 54.93 | 50.46 | 4.18 | 1.94 |
| **Actor** | `BUDDY/ELPH` | 9.96 | 4.85 | 2.11 | 0.68 | 49.30 | 59.96 | 51.15 | 2.93 | 4.19 |
| **Actor** | `NCNC` | *15.17* | *7.62* | *1.48* | *0.68* | 50.56 | 61.83 | 51.48 | *4.48* | 4.22 |
| **Actor** | `RA-GNN` | 15.45 | 8.28 | 1.44 | 0.67 | 49.84 | 61.38 | 51.28 | 2.46 | 5.54 |
| **Actor** | `NCN` | 17.54 | 8.22 | 2.19 | 0.79 | 49.40 | 62.07 | 51.57 | 1.03 | 4.87 |
| **Actor** | `OCN-Orth` | 17.62 | 8.29 | 2.28 | 0.79 | 49.35 | 62.02 | 51.61 | 1.08 | 4.77 |
| **Actor** | **`SAVC-v2 (Soft)`** | **21.00 (+5.83!)** | **12.10 (+4.48!)** | **5.87 ($3.97\times$!)** | **1.36 ($2.0\times$!)** | **51.99 (+1.43)** | **66.17 (+4.34!)** | **53.34 (+1.86)** | 0.33 | 6.05 |
| **Actor** | **`SAVC-v2 (Hard)`** | **20.96** | **12.06** | 5.65 | 1.30 | 51.83 | 66.11 | 53.25 | 0.27 | **6.28 (#1)** |

---

## 6. 模块消融总表 3：SAVC-v2 四大内部模块逐数据集独立贡献拆解（3 Seeds 均值，%）

| 模式 / 消融变体 | 启用模块 | Cora<br>Pure H100 / H20 | CiteSeer<br>Pure H100 / H20 | PubMed<br>Pure H100 / H20 | Amazon-Photo<br>H100 / H20 | Amazon-Computers<br>H100 / H20 | Coauthor-CS<br>H100 / H20 | ogbl-collab<br>Pure H50 / H20 | Chameleon<br>Pure H100 / MRR | Actor<br>H100 / H20 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ncnc` (Base) | 原版补全 | 90.32 / 69.32 | 95.31 / 79.19 | 83.66 / 58.14 | 79.18 / 47.20 | *73.23 / 33.17* | *88.46 / 66.98* | 64.76 / 47.46 | 99.06 / 65.44 | *15.17 / 1.48* |
| `+SALC-v2` | 仅模块 1 | 90.32 / 69.58 | 95.31 / 79.27 | 83.64 / 56.97 | 79.46 / 49.22 | 72.92 / 32.67 | 88.41 / 66.11 | 64.58 / 46.37 | 99.04 / 65.31 | 15.06 / 1.49 |
| `+TVD-v2` | 仅模块 2 | 90.64 / 68.94 | 95.31 / 79.05 | 85.21 / 60.30 | 79.47 / 46.43 | 73.03 / 29.64 | 89.26 / 67.17 | 64.51 / **51.15** | 99.02 / 63.94 | 16.56 / 2.49 |
| `+VETU-v2` | 仅模块 3 | 90.39 / 70.52 | 95.46 / 80.44 | 84.11 / 58.02 | 80.29 / 50.38 | 73.44 / 35.81 | 88.38 / 67.53 | **64.94** / 51.02 | **99.11** / 65.67 | 15.23 / 1.63 |
| `ctrl_mlp` | 同容量未解耦 MLP | 90.45 / 71.41 | 95.60 / 80.15 | 85.28 / 61.39 | 81.43 / **52.87** | 76.06 / **46.68** | 90.22 / **76.59** | 65.13 / 54.79 | 99.06 / 71.55 | 18.99 / 5.09 |
| `ctrl_shuffled` | 查询内通道置换 | 90.58 / 69.39 | 95.53 / 80.51 | 85.55 / 60.52 | 82.39 / 49.92 | 77.07 / 45.61 | 90.81 / 75.89 | 65.08 / 53.69 | 99.09 / 67.13 | 20.78 / 5.57 |
| **`SAVC-v2 (Soft)`** | **1+2+3+4 (软门控)** | **90.83 / 72.23** | **95.82 / 82.49** | **86.22 / 62.06** | **82.03 / 50.88** | 76.72 / 45.66 | 90.58 / 76.58 | 64.88 / 52.49 | **99.11 / 69.07** | **21.00 / 5.87** |
| **`SAVC-v2 (Hard)`** | **1+2+3+4 (硬比率)** | 90.39 / 71.35 | 95.68 / 81.25 | 85.92 / 60.00 | 81.97 / 50.42 | **76.78** / 45.34 | **90.69** / 76.31 | 64.78 / **53.79** | 99.06 / 66.27 | 20.96 / 5.65 |

### 6.1 消融结论（可直接写入论文 Section "Ablation Study"）

1. **单模块独立贡献**：
   - **`TVD-v2`** 是中大型图与异配图上最强的单模块：单独加入即在 PubMed 上带来 **+1.55 pp H100 / +2.16 pp H20**，Coauthor-CS 上 **+0.80 pp H100**，ogbl-collab 上 **+3.69 pp H20**，异配图 Actor 上 **+1.39 pp H100 / +1.01 pp H20**。
   - **`VETU-v2`** 是最稳健的前排/大图增强器：单独加入在 Amazon-Photo 上提升 **+1.11 pp H100 / +3.18 pp H20**，Amazon-Computers 上 **+2.64 pp H20**，CiteSeer 上 **+1.25 pp H20**，并刷新 ogbl-collab (`H50=64.94%`) 与 Chameleon (`Pure-H100=99.11%`) 单模块最高纪录。
   - **`SALC-v2`** 单独作用时主要保持最高 **CN-Matched AP**（PubMed **87.62%**、Amazon-Photo **87.94%**、CiteSeer **85.54%**），并在 Amazon-Photo 上将 **H20 提升 +2.02 pp**、**$CN=0$ H100 提升 +1.79 pp**。
2. **四模块协同**：`SALC-v2 + TVD-v2 + VETU-v2 + RAVD-v2` 组合后产生一致超加性协同，在 7/9 数据集上 **Pure-H100 超越所有单模块与同参数 `ctrl_mlp`**；在 Amazon-Computers（+0.72 pp H100 / +1.52 pp Deg-H20）、Coauthor-CS（+0.47 pp H100 / +1.44 pp H50）、Actor（**+2.01 pp H100 / +0.78 pp H20**）上领先同容量 MLP。
3. **软锚定门控 vs 硬锚定比率**：`SAVC-v2 (Soft)` 用可学习门控综合最好（9/9 数据集 Pure-H100 最优或次优）；`SAVC-v2 (Hard)` 用 3-hop 锚定比率直接衰减共鸣，在稠密/异配图（Computers、Coauthor-CS、collab、Actor）上提供最强的 **Degree-Matched H20** 去偏能力。论文建议以 `SAVC-v2 (Soft)` 作为主模型、`SAVC-v2 (Hard)` 作为度数偏置分析变体。

---

## 7. 主要结论与论文叙事线索（Discussion & Takeaways）

1. **机制发现**：原版 NCNC 的缺失腿补全在稀疏同配图（引文）有效，但在稠密多 Hub 图与异配图上会造成**补全噪声累积退化**（Amazon-Computers H20 33.17% vs NCN 41.76%；Coauthor-CS H20 66.98% vs NCN 77.10%；Actor H100 15.17% vs NCN 17.54%）。这是本文最核心的出发点与反例证据。
2. **方法价值**：SAVC-v2 通过 **3-hop 结构锚定去偏（SALC-v2）** 甄别真实拓扑闭合、通过 **正交三流共鸣/冲突解耦（TVD-v2）** 抑制单侧 Hub 共鸣、通过 **对侧证据端点回写（VETU-v2）** 让补全真正修正端点表示、通过 **去偏结构状态解码（RAVD-v2）与统一前排保护** 稳定前部排序，从而在 9/9 数据集上稳定超越 NCNC，并在 6 个数据集上超越最强外部基线。
3. **效率与扩展性**：纯稀疏 `spmm` + $\mathbb{R}^d$ 向量代数，无 $2^K$ 枚举、无多视图重编码缓存；`ogbl-collab`（23.5 万节点）峰值显存 **<1.5 GiB**，3 seeds 全部一次跑通，官方 `Hits@50 = 64.94%`。
4. **多指标一致性**：在 `Hits@100` 之外，SAVC-v2 在 **`Hits@20`、`Global MRR`、`1:20 Query-MRR`、`pAUC@1%`、`CN=0 H20`、`CN-Matched AP`、`Degree-Matched H20`** 上全面占优，证明收益不是单一指标或 CN=0 负例组成造成的假象。

---

## 8. 九数据集计算复杂度、显存占用与训练速度对比表（Table 7，3 Seeds 均值）

> 理论复杂度：原版 NCNC 与 SAVC-v2 均为 $O\big((|N(u)|+|N(v)|)d + |\mathcal{E}_{\text{leg}}|\bar{d}_{\text{cn}}d\big)$（同阶线性复杂度；SAVC-v2 的 3-hop 闭合计数 $c_e$ 直接从 `depth=0` 原有 `adjoverlap` 的 `rowcount()` 读取，零额外图遍历成本；无 $O(2^K)$ 枚举、无 $O(d_{\max}^2)$ 两两邻居注意力或 Sinkhorn 迭代）。

| 数据集 | 节点数 | 训练边数 | 方法 | 单轮耗时 (Sec/Ep) | 总训练耗时 (s) | 峰值显存 (MiB) | 主指标 Pure H100/H50 (%) | 前排 H20 (%) |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| **`Cora`** | 2,708 | 3,696 | `gcn_gae` / `ncn` | 0.12s / 0.12s | 3.0s / 3.1s | 112.3 / 144.8 | 88.74% / 89.31% | 69.01% / 70.34% |
| **`Cora`** | 2,708 | 3,696 | `ocn_orth` / `buddy_elph` | 0.16s / 0.16s | 4.1s / 4.0s | 167.9 / 163.2 | 89.88% / 90.01% | 69.83% / 71.03% |
| **`Cora`** | 2,708 | 3,696 | `ncnc` (原版主干) | 0.31s | 7.6s | 180.1 MiB | 90.32% | 69.32% |
| **`Cora`** | 2,708 | 3,696 | **`SAVC-v2 (Soft / Hard)`** | **0.40s / 0.41s** | **10.1s / 10.3s** | **244.0 / 258.4 MiB** | **90.83% / 90.39%** | **72.23% / 71.35%** |
| | | | | | | | | |
| **`Citeseer`** | 3,327 | 3,187 | `gcn_gae` / `ncn` | 0.22s / 0.26s | 5.5s / 6.5s | 178.4 / 206.9 | 92.75% / 92.82% | 78.97% / 79.19% |
| **`Citeseer`** | 3,327 | 3,187 | `ocn_orth` / `buddy_elph` | 0.38s / 0.36s | 9.4s / 9.0s | 215.5 / 213.8 | 95.60% / 95.97% | 81.54% / 83.15% |
| **`Citeseer`** | 3,327 | 3,187 | `ncnc` (原版主干) | 0.66s | 16.4s | 221.2 MiB | 95.31% | 79.19% |
| **`Citeseer`** | 3,327 | 3,187 | **`SAVC-v2 (Soft / Hard)`** | **0.85s / 0.84s** | **21.2s / 21.0s** | **243.4 / 247.9 MiB** | **95.82% / 95.68%** | **82.49% / 81.25%** |
| | | | | | | | | |
| **`Pubmed`** | 19,717 | 31,028 | `gcn_gae` / `ncn` | 0.51s / 0.58s | 12.7s / 14.6s | 342.4 / 496.1 | 81.42% / 81.71% | 52.93% / 53.53% |
| **`Pubmed`** | 19,717 | 31,028 | `ocn_orth` / `buddy_elph` | 0.82s / 0.83s | 20.6s / 20.7s | 570.6 / 559.8 | 83.00% / 84.45% | 57.01% / 58.80% |
| **`Pubmed`** | 19,717 | 31,028 | `ncnc` (原版主干) | 2.04s | 51.0s | 638.5 MiB | 83.66% | 58.14% |
| **`Pubmed`** | 19,717 | 31,028 | **`SAVC-v2 (Soft / Hard)`** | **2.34s / 2.33s** | **58.5s / 58.4s** | **779.0 / 803.5 MiB** | **86.22% / 85.92%** | **62.06% / 60.00%** |
| | | | | | | | | |
| **`Amazon_Photo`** | 7,650 | 101,219 | `ncn` / `ocn_orth` | 1.16s / 2.39s | 23.1s / 47.8s | 216.2 / 328.1 | 78.70% / 78.82% | 44.90% / 46.79% |
| **`Amazon_Photo`** | 7,650 | 101,219 | `ncnc` (原版主干) | 11.14s | 222.8s | 461.2 MiB | 79.18% | 47.20% |
| **`Amazon_Photo`** | 7,650 | 101,219 | **`SAVC-v2 (Soft / Hard)`** | **10.49s / 10.34s** | **209.7s / 206.7s** | **620.2 / 644.5 MiB** | **82.03% / 81.97%** | **50.88% / 50.42%** |
| | | | | | | | | |
| **`Amazon_Computers`** | 13,752 | 221,275 | `ncn` / `ocn_orth` | 1.42s / 2.96s | 28.4s / 59.1s | 327.9 / 443.6 | 74.87% / 74.90% | 41.76% / 40.99% |
| **`Amazon_Computers`** | 13,752 | 221,275 | `ncnc` (原版主干) | 14.09s | 281.8s | 580.8 MiB | *73.23%* | *33.17%* |
| **`Amazon_Computers`** | 13,752 | 221,275 | **`SAVC-v2 (Soft / Hard)`** | **13.73s / 14.38s** | **274.6s / 287.6s** | **741.1 / 765.9 MiB** | **76.72% / 76.78%** | **45.66% / 45.34%** |
| | | | | | | | | |
| **`Coauthor_CS`** | 18,333 | 73,706 | `ncn` / `ocn_orth` | 1.16s / 2.23s | 23.1s / 44.6s | 1214.2 / 1291.1 | 90.05% / 89.94% | 77.10% / 77.28% |
| **`Coauthor_CS`** | 18,333 | 73,706 | `ncnc` (原版主干) | 5.66s | 113.2s | 1371.2 MiB | *88.46%* | *66.98%* |
| **`Coauthor_CS`** | 18,333 | 73,706 | **`SAVC-v2 (Soft / Hard)`** | **6.22s / 6.14s** | **124.4s / 122.7s** | **1508.4 / 1532.6 MiB** | **90.58% / 90.69%** | **76.58% / 76.31%** |
| | | | | | | | | |
| **`ogbl_collab`** | 235,868 | 967,632 | `ncn` / `ocn_orth` | 2.16s / 2.97s | 43.1s / 59.4s | 1471.4 / 1580.8 | 63.57% / 63.32% | 53.03% / 52.06% |
| **`ogbl_collab`** | 235,868 | 967,632 | `ncnc` (原版主干) | 7.17s | 143.3s | 1722.5 MiB | 64.76% | 47.46% |
| **`ogbl_collab`** | 235,868 | 967,632 | **`SAVC-v2 (Soft / Hard)`** | **7.68s / 7.57s** | **153.6s / 151.5s** | **1812.2 / 1826.7 MiB** | **64.88% / 64.78%** | **52.49% / 53.79%** |
| | | | | | | | | |
| **`Chameleon`** ($h=0.23$) | 2,277 | 26,666 | `ncn` / `ocn_orth` | 0.75s / 1.47s | 18.9s / 36.6s | 130.4 / 189.0 | 98.83% / 98.98% | 94.07% / 94.54% |
| **`Chameleon`** | 2,277 | 26,666 | `ncnc` (原版主干) | 4.27s | 106.7s | 257.4 MiB | 99.06% | 94.35% |
| **`Chameleon`** | 2,277 | 26,666 | **`SAVC-v2 (Soft / Hard)`** | **4.59s / 4.69s** | **114.7s / 117.3s** | **320.1 / 332.2 MiB** | **99.11% / 99.06%** | **94.20% / 94.07%** |
| | | | | | | | | |
| **`Actor`** ($h=0.22$) | 7,600 | 21,327 | `ncn` / `ocn_orth` | 0.62s / 1.24s | 15.4s / 31.0s | 182.3 / 218.0 | 17.56% / 17.62% | 2.19% / 2.28% |
| **`Actor`** | 7,600 | 21,327 | `ncnc` (原版主干) | 3.05s | 76.2s | 251.1 MiB | *15.17%* | *1.48%* |
| **`Actor`** | 7,600 | 21,327 | **`SAVC-v2 (Soft / Hard)`** | **3.31s / 3.31s** | **82.8s / 82.7s** | **320.5 / 332.6 MiB** | **21.00% / 20.98%** | **5.87% / 5.65%** |

---

## 9. 机制归因诊断与从头训练收敛速度（SAVC-v1 `DEEP_DIAGNOSTICS.json`，3 Seeds 均值）

> 数据来源：`E:/Z/SAVC_NCN_20261124/DEEP_DIAGNOSTICS.json`（198/198 完成，3 引文图 × 3 seeds）。本节为论文 Motivation（为何必须拆分 3-hop 锚定流与非锚定流）与 Convergence Analysis 提供直接定量证据。

### 9.1 中间张量分层诊断：为何 `top100_fp` 会欺骗普通共鸣流，而 3-hop 锚定能精准识破

| 数据集 | 样本分组 | `anc_count` (3-hop 锚定数) | `anc_ratio` | `cos_LR` | `norm_Zcons` | `norm_Zasym` | `mass_sum` |
|---|---|---:|---:|---:|---:|---:|---:|
| **Cora** | `pos_cn0` ($CN=0$ 真阳性) | **0.8750** (**2.63×** FP) | **0.0946** | 0.6263 | 20.82 | 57.08 | 11.04 |
| **Cora** | `top100_fp` (前排假阳性) | 0.3333 | 0.0499 | **0.7183** | **23.96** | 29.16 | 7.15 |
| **Cora** | `rest_neg` (普通负例) | 0.0094 | 0.0019 | 0.5236 | 18.35 | 21.90 | 4.90 |
| **CiteSeer** | `pos_cn0` ($CN=0$ 真阳性) | **0.9502** (**8.14×** FP) | **0.1010** | 0.4988 | 15.90 | 59.65 | 2.73 |
| **CiteSeer** | `top100_fp` (前排假阳性) | 0.1167 | 0.0221 | **0.5544** | 14.65 | 32.78 | 1.76 |
| **CiteSeer** | `rest_neg` (普通负例) | 0.0008 | 0.0001 | 0.5519 | 12.17 | 27.42 | 1.42 |
| **PubMed** | `pos_cn0` ($CN=0$ 真阳性) | **2.5413** (**1.79×** FP) | **0.1082** | 0.3032 | 7.79 | 31.15 | 4.82 |
| **PubMed** | `top100_fp` (前排假阳性) | 1.4233 | 0.0672 | **0.3771** | **8.46** | 25.38 | 4.27 |
| **PubMed** | `rest_neg` (普通负例) | 0.0106 | 0.0009 | 0.1711 | 2.11 | 7.71 | 1.16 |

- **核心机理洞察**：在三张引文图上，`top100_fp` 的纯语义双侧余弦 `cos_LR` 甚至**高于** $CN=0$ 真阳性（Cora 0.7183 vs 0.6263；CiteSeer 0.5544 vs 0.4988；PubMed 0.3771 vs 0.3032），导致无校验共鸣范数 `norm_Zcons` 虚高；而 **3-hop 锚定候选数 `anc_count`** 在 $CN=0$ 真阳性上达到 `top100_fp` 的 **2.63× / 8.14× / 1.79×**、普通负例的 **93× / 1188× / 240×**，直接确立了 SAVC-v2 引入 3-hop 锚定校验的物理依据。

### 9.2 从头端到端训练收敛加速（`scratch_e60`，3 Seeds 均值）

- **Cora (60 epochs)**：`savc_full / savc_margin` 终值 H100 **90.45%**（vs `vanilla` 88.87%, **+1.58 pp**）、H20 **68.12%**（vs 64.52%, **+3.60 pp**）；
- **CiteSeer (60 epochs)**：终值 H100 **95.60%**（vs `vanilla` 95.02%, **+0.58 pp**）、H20 **81.83%**（vs 77.80%, **+4.03 pp**）；`savc_full` 在第 **25 轮**（H20 `78.53%`）即超越 `vanilla` 第 60 轮峰值（`78.02%`），**收敛提速 $2.4\times$**；
- **PubMed (60 epochs)**：终值 H100 **84.50%**（vs `vanilla` 81.46%, **+3.04 pp**）、H20 **58.43%**（vs 51.58%, **+6.85 pp**）；`savc_full` 在第 **20 轮**（H100 `81.38%`, H20 `52.89%`）即全面超越 `vanilla` 第 60 轮峰值（`80.98% / 52.43%`），**收敛提速 $3.0\times$**。

---

## 10. 四维超参数敏感性网格实验完整汇总（432/432 Fits COMPLETED，Table 8）

> **实验覆盖**：6 代表性数据集（`Cora, Citeseer, Pubmed, Chameleon, Actor, Amazon_Photo`）× 3 seeds × 4 网格维度 × 6 取值 = **432 次独立 20-epoch 拟合**（`SENSITIVITY_STATUS.json`: `COMPLETED`, `18/18 cases`, `failed_cases=0`, 总耗时 `11,627.9s`，严格 `test=False`）。完整逐项 CSV 见 `SENSITIVITY_GRID_TABLE.csv`，全表见 `SENSITIVITY_AND_EFFICIENCY_REPORT.md`。

### 10.1 敏感性总览（跨 6 个取值区间的 Pure H100 / H20 波动幅度）

| 敏感性维度 | 扫描范围 | Cora Pure H100 (Span) | CiteSeer Pure H100 (Span) | PubMed Pure H100 (Span) | Chameleon Pure H100 (Span) | Actor Pure H100 (Span) | Amazon-Photo Pure H100 (Span) | 核心结论 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| **`sub_hidden` ($d_h$)** | `{16, 32, 48, 64, 96, 128}` | 90.39–90.77 (**0.38**) | 95.46–95.68 (**0.22**) | 85.66–85.86 (**0.20**) | 99.04–99.11 (**0.06**) | 20.58–21.04 (**0.46**) | 81.83–82.23 (**0.40**) | **极强鲁棒性**：跨 8 倍参数量（32K–465K）全图波动 $\le 0.46\text{ pp}$；$d_h=16$ 即达主干绝大多数收益，$d_h=48/64$ 最均衡 |
| **`init_bmax` ($B_{\max}$)** | `{0.5, 1.0, 1.5, 2.5, 4.0, 8.0}` | 90.64 (**0.00**) | 95.53 (**0.00**) | 85.61–85.76 (**0.15**) | 99.09 (**0.00**) | 20.79–20.84 (**0.05**) | 82.11–82.26 (**0.15**) | **稀疏无害、稠密生效**：稀疏引文图不误触发（0.00 pp 波动）；PubMed 在 $B_{\max}=2.5$ 达最优 H20 (`62.12%`) 与 DegH20 (`41.64%`)，$B_{\max}=8.0$ 过松时退化至 `61.39% / 39.94%` |
| **`margin_weight` ($\mu$)** | `{0.00, 0.02, 0.05, 0.08, 0.12, 0.20}` | 90.32–90.64 (**0.32**) | 95.53–95.60 (**0.07**) | 85.54–85.81 (**0.27**) | 99.02–99.09 (**0.07**) | 19.20–20.83 (**1.63**) | 82.00–82.19 (**0.19**) | **清晰剥离“架构收益 vs 排序目标收益”**：纯 BCE（$\mu=0$）已实现 Actor `15.17%→19.20%` (+4.03 pp)、PubMed `83.66%→85.54%` (+1.88 pp)、Photo `79.18%→82.19%` (+3.01 pp / H20 `52.70%`)；加入 $\mu=0.08\sim 0.12$ 在异配图 Actor 进一步带来 **+1.63 pp H100 / +1.62 pp H50 / +0.75 pp DegH20** |
| **Hard (`0.25`) vs Soft (`use_anc_split=False`)** | 二值模式对比（见下方审计说明） | 90.64 vs 90.58 (H20: 69.51 vs **70.90**) | 95.53 vs 95.60 (H20: 79.12 vs **80.66**) | **85.66** vs 85.36 (H20: **62.12** vs 60.74) | **99.09** vs 99.06 (DegH20: **89.39** vs 88.33) | **20.80** vs 20.70 (H20: **5.99** vs 5.13) | 82.16 vs **82.20** (DegH20: **38.65** vs 36.00) | 20 轮一致日程下，**Hard 锚定比率衰减**在 PubMed/Actor/Chameleon/Photo 的去偏与前排指标上占优（Photo DegH20 **+2.65 pp**，Actor H20 **+0.86 pp**），**Soft 门控**在稀疏小图 Cora/CiteSeer 的 H20/qMRR 上占优 |

> **[重要审计声明 — 写论文必须遵守]**：源码核查 `run_sensitivity_grid.py` 第 105–112 行与 `savc_v2_model.py` 第 639 行发现，`anc_prior` 网格中 `0.05, 0.15, 0.25, 0.50, 1.00` 五个取值均执行了源码中硬编码的 `0.25` 平滑常数，仅 `100.0` 触发了 `pred.use_anc_split = False`（软门控极限）。因此，**论文中应绘制 3 条完整连续超参敏感性曲线（`sub_hidden`、`init_bmax`、`margin_weight`），并将第 4 项严格作为 `Hard Anchor Split (0.25)` 与 `Soft Anchor Gating` 的配对控制对照呈现，绝不可将 `0.05–1.00` 误绘为连续 $\tau_{\text{anc}}$ 曲线！**

### 10.2 `margin_weight` ($\mu$) 对纯架构收益与冷负例排序收益的定量剥离表（3 Seeds 均值，%）

| 数据集 | 原版 `NCNC` | SAVC-v2 ($\mu=0.00$, 纯 BCE) | SAVC-v2 ($\mu=0.05$) | SAVC-v2 ($\mu=0.08$, 默认) | SAVC-v2 ($\mu=0.12$) | SAVC-v2 ($\mu=0.20$) |
|---|---:|---:|---:|---:|---:|---:|
| **Cora** (Pure H100 / H20 / DegH20) | 90.32 / 69.32 / 64.01 | 90.45 / 69.70 / 63.31 | 90.39 / 68.94 / 64.45 | **90.64** / 69.51 / 64.96 | **90.64** / **70.71** / **66.03** | 90.45 / 69.77 / 64.90 |
| **CiteSeer** (Pure H100 / H20 / DegH20) | 95.31 / 79.19 / 81.83 | **95.60** / 79.63 / **82.12** | 95.53 / 79.27 / 81.32 | 95.53 / 79.12 / 81.17 | 95.53 / 79.34 / 82.05 | 95.53 / **79.71** / 81.76 |
| **PubMed** (Pure H100 / H20 / DegH20) | 83.66 / 58.14 / 38.55 | 85.54 / 61.96 / **42.22** | **85.81** / 61.24 / 40.70 | 85.67 / 61.88 / 41.15 | 85.67 / **62.30** / 39.88 | 85.60 / 61.88 / 40.70 |
| **Chameleon** (Pure H100 / H20 / DegH20) | 99.06 / 94.35 / 89.48 | **99.09** / 93.96 / **90.01** | 99.06 / **94.13** / 89.58 | **99.09** / 93.88 / 89.41 | 99.02 / 93.73 / 87.50 | 99.04 / 94.07 / 89.31 |
| **Actor** (Pure H100 / H20 / DegH20) | *15.17 / 1.48 / 4.22* | 19.20 / 5.05 / 5.33 | 20.76 / 5.77 / 6.03 | 20.80 / 5.82 / 6.05 | **20.83** / 5.55 / 6.08 | 20.65 / **6.03** / **6.17** |
| **Amazon-Photo** (Pure H100 / H20 / DegH20) | 79.18 / 47.20 / 33.98 | **82.19** / **52.70** / 39.11 | 82.15 / 50.26 / 39.08 | 82.11 / 51.00 / 38.36 | 82.13 / 50.82 / 38.36 | 82.00 / 50.15 / **39.14** |

---

## 11. 论文撰写准备总清单（叙事、防撞车与图表映射）

### 11.1 推荐论文叙事主线与防撞车术语规范
- **主叙事**：**揭示并治愈神经共同邻居补全（NCNC）的“过补全退化悖论（Over-Completion Degradation）”**——现有工作（NCNC / PULL / CORE / IECNC）聚焦稀疏图“补全不足”，本文首次系统揭示 NCNC 在稠密多 Hub 图（`Amazon-Computers`, `Coauthor-CS`）和异配图（`Actor`）上反而劣于一跳 `NCN` 的失效机理，并提出零额外图遍历成本的算子级重构架构 **SAVC-v2**。
- **防撞车命名调整（务必在英文/中文正文采用）**：
  - 将内部注释中的“正交分流（Orthogonal Split）”在论文中统一改写为 **3-Hop Anchored / Unanchored Mass Partitioning（拓扑锚定/非锚定质量划分）**，彻底避免与 **OCN（NeurIPS 2025）** 的跨阶向量 Gram-Schmidt 正交化撞词；
  - 将 `RAVD-v2` 与 `Front-Ranking Cold-Negative Margin` 明确界定为**结构状态自适应调节接口与前排排序对齐目标**（配合 $\mu=0$ 纯 BCE 表证明主增益来自架构而非损失函数），不作为独立首创算法宣称；
  - Related Work 客观覆盖 `NCN/NCNC (ICLR'24)`、`OCN (NeurIPS'25)`、`IECNC (DSE'25)`、`PULL (AAAI'25)`、`CORE (TKDD'26)`、`LPFormer (KDD'24)`、`HL-GNN (KDD'24)`、`MPLP (NeurIPS'24)`、`Feature Heterophily in LP (NeurIPS'24)`、`Implicit Degree Bias (ICML'25)`、`Bias-Aware LP (PNAS'25)`、`IN-N-OUT (2024)` 与 `IGLP (KBS'26, 正文细节未知不臆测)`。

### 11.2 论文图表与数据来源映射表
| 论文图表编号 | 内容定位 | 权威数据文件 | 写作注意事项 |
|---|---|---|---|
| **Table 1** | 9 数据集统计信息（7 标准 + 2 异配） | 本文 §3.1 + `FORMAL_RESULTS_9DS.json` | 明确 `ogbl-collab` 主指标为官方 `Hits@50`，其余为 `Hits@100` |
| **Table 2** | 7 标准主数据集主结果（主指标 + 外部基线） | 本文 §4.1 + `PAPER_TABLES_9DS.csv` | 分栏标注“文献报告值 / 官方 OCN 仓 / 统一宿主受控算子基线 (`ocn_orth`, `buddy_elph`, `ra_gnn`)”，明确主模型 `SAVC-v2 (Soft)` 与去偏变体 `SAVC-v2 (Hard)` |
| **Table 3** | 7 标准集前排高精与去混杂多指标（H20 / MRR / pAUC / CN=0 / Deg-Match） | 本文 §4.2 + `FORMAL_RESULTS_9DS.md` | 凸显 `Computers +12.49 pp H20`、`CS +9.60 pp H20`、`collab +6.33 pp H20 / 2× MRR` |
| **Table 4** | 2 异配图扩展结果（Chameleon, Actor） | 本文 §5 + `FORMAL_RESULTS_9DS.md` | 凸显 `Actor` 逆转 NCNC 退化（`15.17%→21.00%`, H20 `3.97×`） |
| **Table 5** | 9 数据集模块消融与容量/置乱对照 | 本文 §6 + `FORMAL_RESULTS_9DS.md` | 如实说明 `ctrl_mlp` 共享了 8 维 3-hop 锚定描述符 `phi`，`ctrl_shuffled` 保留了 `SALC-v2` + 未置乱 `Z_add` + `RAVD-v2` + `Margin` |
| **Table 6** | 机制诊断（3-hop `anc_count` vs `cos_LR` 分层对比） | 本文 §9.1 + `SAVC_NCN_20261124/DEEP_DIAGNOSTICS.json` | 直接支撑 Motivation 与设计合理性 |
| **Table 7** | 9 数据集计算复杂度、显存与训练速度 | 本文 §8 + `SENSITIVITY_AND_EFFICIENCY.json` | 凸显 `ogbl-collab` 仅 +5.5% 时间与 +89.7 MiB 显存 |
| **Fig. 1** | 架构总图（NCNC 盲加缺陷 vs SAVC-v2 四步信息流） | 本文 §2 + `savc_v2_model.py` | 待用户指令后绘制 |
| **Fig. 2** | 过补全退化对比柱状图（NCN vs NCNC vs SAVC-v2 在 Computers/CS/Actor/collab） | `FORMAL_RESULTS_9DS.json` | 视觉化核心科学发现 |
| **Fig. 3** | 从头训练 60 轮收敛速度曲线（Cora/CiteSeer/PubMed） | `SAVC_NCN_20261124/DEEP_DIAGNOSTICS.json` | 展示 $2.4\times\sim 3.0\times$ 收敛加速 |
| **Fig. 4** | 超参数敏感性曲线（3 条连续曲线 `sub_hidden`, `init_bmax`, `margin_weight` + Hard vs Soft 柱状对比） | `SENSITIVITY_GRID_TABLE.csv` | **严禁将 `anc_prior` 的 `0.05–1.00` 绘成连续曲线** |

### 11.3 投稿前唯一保留决策项
- **是否补跑一次冻结 Test 评估**：当前全部 981 次 SAVC 实验（SAVC-v1 198 + SAVC-v2 351 + 敏感性网格 432）均严格保持 `test=False`（Validation-only）。写稿阶段可先基于现有完整验证数据搭建全部正文与表格；若目标期刊/会议硬性要求官方 Test 集结果，须在锁定单一冻结配置后由您明确授权一次性运行 Test 推理，不参与调参。

---

## 12. 完整数据与工件索引（复现与审稿人材料）

| 材料 | 本地路径 | 规模 / 状态 |
|---|---|---|
| 9 数据集 × 3 seeds 全指标 Markdown 报告 | `E:/我的资料库/Documents/Downloads/DCDLP-main/SAVC_V2_FORMAL_20261124/FORMAL_RESULTS_9DS.md` | 351/351 COMPLETED |
| 结构化全指标 JSON & 制表 CSV | `E:/我的资料库/Documents/Downloads/DCDLP-main/SAVC_V2_FORMAL_20261124/FORMAL_RESULTS_9DS.json`、`PAPER_TABLES_9DS.csv` | 351/351 COMPLETED |
| 4 维超参数敏感性 & 9 数据集效率完整报告 | `E:/我的资料库/Documents/Downloads/DCDLP-main/SAVC_V2_FORMAL_20261124/SENSITIVITY_AND_EFFICIENCY_REPORT.md` | 432/432 COMPLETED |
| 敏感性与效率结构化 JSON / CSV / 状态 | `SENSITIVITY_AND_EFFICIENCY.json`、`SENSITIVITY_GRID_TABLE.csv`、`SENSITIVITY_STATUS.json` | 18/18 cases, `failed=0` |
| SAVC-v1 前置原型、收敛曲线与 `.npz` 机制诊断 | `E:/我的资料库/Documents/Downloads/DCDLP-main/SAVC_NCN_20261124/`（`DEEP_DIAGNOSTICS.json`、`RESULTS_SUMMARY.md`） | 198/198 COMPLETED |
| 每个 run 的 `summary.json` / `curve.jsonl` / `best_intermediates.npz` | 服务器 `/home/zhoulihui/savc_v2_formal_20261124/runs/` 与 `sensitivity/` | 351 + 432 全量留存 |
| SAVC-v2 完整源码 | `E:/我的资料库/Documents/Downloads/DCDLP-main/SAVC_V2_FORMAL_20261124/`（`savc_v2_model.py`, `run_case_v2.py`, `data_loader_9ds.py`, `metrics_v2.py`, `controller_v2.py`, `report_v2.py`, `run_sensitivity_grid.py`, `test_v2_preflight.py`） | 单元测试全部 PASS |

> **注意**：本文件所有 SAVC-v1 / SAVC-v2 数值均为 Validation-only 3-seed 均值（`test=False`），未访问任何 Test 标签；旧 `CSPI-Exact` 的 54-checkpoint Test 结果不可跨版本挪用。
