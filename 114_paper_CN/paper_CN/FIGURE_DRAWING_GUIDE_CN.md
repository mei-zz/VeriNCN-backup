# VeriNCN 中文论文矢量配图绘制规范手册（SCI Q1 统一视觉版）

> 本文档对应论文 [main.tex](file:///E:/Z/SAVC_V2_PAPER_CN_20261125/main.tex) 中收录的 7 张矢量图（5 张已绘制 PDF + 2 张新增占位框 `fig6` / `fig7`）。注意 LaTeX 正文按出现顺序自动编号：**图 1–3** 对应 `fig1..fig3.pdf`；**图 4** 对应 `fig6_density_phase_transition.pdf`（第 6.3 节）；**图 5** 对应 `fig7_gate_and_case_study.pdf`（第 6.6 节）；**图 6** 对应 `fig4_scratch_convergence.pdf`（第 6.7 节）；**图 7** 对应 `fig5_hyperparam_sensitivity.pdf`（第 6.8 节）。所有方法名与内部模块名已统一为无版本号正式命名（主模型 `VeriNCN`，硬锚定变体 `VeriNCN-H`，四模块 `SALC` / `TVD` / `VETU` / `RAVD`，轻量收敛对照 `VeriNCN-Base`），所有数值直接取自已核验完成的本地实验归档，符号体系与论文第 3–4 节公式 100% 对齐。

---

## 一、全论文统一 SCI Q1 配色与低 AI 味排版规范

1. **格式与字体**：使用 Illustrator / Figma / Draw.io / Matplotlib 导出 **PDF 矢量图**（纯白画布 `#FFFFFF`；中文用思源黑体或微软雅黑细体，英文与数字用 `Helvetica` / `Arial`，数学变量用斜体 `Times New Roman`），保存至 `E:/Z/SAVC_V2_PAPER_CN_20261125/figures/` 目录。
2. **全论文 6 色顶刊统一色盘（参考 *Nature Machine Intelligence* / *IEEE TPAMI*，色盲友好、黑白打印可辨）**：
   - **主文本与观测拓扑边**：深炭灰 `#242C37`（极浅分区底 `#F6F7F9`，细分隔线 `#CBD2D9` `0.75pt`）；
   - **一跳基线 `NCN`**：岩板灰蓝 `#6B7A8C`（浅底 `#EDF0F3`）；
   - **原版 `NCNC` / 无锚定噪声与单侧溢出**：陶土赤橙 `#C8553D`（浅底 `#FAEDE9`，虚线或斜线填充）；
   - **`VeriNCN`（主模型） / 观测 3-hop 路径与锚定缺失腿**：普鲁士深蓝 `#1D4E89`（浅底 `#E8F0F8`，实线/实心柱）；
   - **`VeriNCN-H`（去偏变体） / 双侧校验共鸣通道**：松林青绿 `#1B7A6E`（浅底 `#E6F4F1`，点划线）；
   - **单侧失衡隔离流 $\bm{Z}_{\mathrm{asym}}$ / 虚拟质量上限 $B_{\max}$**：赭石暖金 `#C68B2C`（浅底 `#FBF4E6`）。
3. **去“AI 模板味”硬约束**：严禁 3D 立体、发光渐变、阴影、深色科技底、卡通图标，也不要给普通路径标注逐个包裹浅色矩形贴纸底框；仅使用 3 档线宽（`0.75pt` / `1.2pt` / `1.8pt`）并保持充足留白。
4. **画好图后在 `main.tex` 中的一键替换方法**：
   每张图在 `main.tex` 中均有如下两行：
   ```latex
   \FigurePlaceholder{...}{figures/figX_xxx.pdf}{...}{...}
   % \includegraphics[width=0.96\textwidth]{figures/figX_xxx.pdf}
   ```
   只需注释掉 `\FigurePlaceholder{...}` 那一行，并取消 `% \includegraphics[...]` 前的 `% `，重新执行两遍 `xelatex main.tex` 即可自动嵌入矢量图（`\caption` 与 `\label` 无需改动）。

---

## 二、逐图详细绘制说明（共 5 张）

### 图 1：`figures/fig1_motivation_paradox.pdf`（第 1 节 引言）
- **LaTeX 标签**：`\label{fig:motivation}`｜**建议画布比例**：宽 `16 cm` × 高 `6.8 cm`（约 2.35 : 1）
- **核心作用**：直观揭示原版 NCNC 的“过补全退化悖论”，对比稀疏图有效补全、枢纽/异配图单侧过补全退化，以及 `VeriNCN` 通过 3-hop 结构锚定与双侧校验实现退化逆转。
- **上三栏同基线拓扑 + 下 V 形退化—逆转微图设计**：
  - **面板 (a) 稀疏同配图：有效补全**：目标节点 $u, v$ 等高水平排列；上方用普鲁士深蓝实线画出观测三跳路径 $u\text{--}w\text{--}z\text{--}v$，单独用普鲁士深蓝虚线连接候选缺失腿 $w\text{--}v$；底部展示均衡的 $\bm{Z}_L, \bm{Z}_R$ 双小柱。
  - **面板 (b) 枢纽图/异配图：单侧过补全退化（NCNC）**：节点 $u, v$ 间保留 1 个极小浅灰一跳公共邻居（$\bm{Z}_0$），$u$ 侧挂接 4 个枢纽与异配邻居（异配节点用空心菱形），发出 4 条无 3-hop 闭合支撑（$c_e=0$）的陶土赤橙虚线指向 $v$；底部用带内部成分标签的水平分段堆叠条标出原版 NCNC 盲加 $\bm{Z}_0+\bm{Z}_L+\bm{Z}_R$ 中庞大的无锚定噪声 $\bm{Z}_L$ 淹没微小的 $\bm{Z}_0$。
  - **面板 (c) `VeriNCN`：结构锚定与双侧校验**：上下空间分离、零交叉——上方保留深蓝实线 $u\text{--}w\text{--}z\text{--}v$ 与深蓝虚线锚定缺失腿 $w\text{--}v$（3-hop 锚定流）；下方淡化无闭合 Hub 虚线并在**虚线候选腿中段**（切勿切在灰色观测实边上）用赭石暖金短虚线标出质量上限 $B_{\max}$；底部用极细矢量分流线将双侧信号送入松林青绿“双侧校验共鸣 $\bm{Z}_{\mathrm{cons}}$”与赭石暖金“单侧失衡冲突 $\bm{Z}_{\mathrm{asym}}$”。
  - **底部 V 形“退化—逆转”实证数据微图（顺序：`NCN` → `NCNC` → `VeriNCN`）**：用两段式 V 形带箭头折线连接三根柱顶以消除对比基准歧义：
    - `Amazon-Computers (Hits@20)`：`41.76%` $\xrightarrow{-8.59\,\mathrm{pp}}$ `33.17%` $\xrightarrow{+12.49\,\mathrm{pp}}$ `45.66%`
    - `Actor (Hits@100)`：`17.54%` $\xrightarrow{-2.37\,\mathrm{pp}}$ `15.17%` $\xrightarrow{+5.83\,\mathrm{pp}}$ `21.00%`

---

### 图 2：`figures/fig2_verincn_architecture.pdf`（第 4 节 模型架构）
- **LaTeX 标签**：`\label{fig:architecture}`｜**建议画布比例**：宽 `17 cm` × 高 `7.5 cm`（约 2.3 : 1）
- **核心作用**：完整呈现 `VeriNCN` 在 `IncompleteCN1Predictor` 算子内部替代原版盲加算子的四步计算流，符号必须与第 4.1–4.4 节完全一致。
- **从左到右四模块流水线设计**：
  1. **输入层（左侧）**：共享 GCN 输出节点嵌入 $\bm{H}$ 及投影 $\bm{X}_{\mathrm{proj}}$；经 `adjoverlap` 划分为观测集 $\mathcal{C}_{11}$（汇聚为 $\bm{Z}_0$）与单侧候选集 $\mathcal{C}_{10}, \mathcal{C}_{01}$。
  2. **模块 1：`SALC`**：标明在 `depth=0` 零额外遍历读取 $c_e$ 与 $s_e^{\cos}$；依次经过 **LOO 留一去偏**（$\mathrm{rel}_e$）、**非负 Hub 惩罚**（$-\alpha_{\mathrm{hub}}(1-a_e)\log(1+|\mathcal{C}_q|)$）与 **质量软上限 $B_{\max}$**，按 $a_e = 1-\exp(-c_e)$ 划分输出 $\hat{p}_e^{\mathrm{anc}}$ 与 $\hat{p}_e^{\mathrm{unanc}}$（**注意：图中标注“3-hop 锚定/非锚定质量划分”，切勿写“正交分流”**）。
  3. **模块 2：`TVD`**：展示加权聚合 $\bm{Z}_L, \bm{Z}_R$ 与 $\bm{Z}_L^{\mathrm{anc}}, \bm{Z}_R^{\mathrm{anc}}$ 后，分三支路输出：
     - 加性流 $\bm{Z}_{\mathrm{add}} = \bm{Z}_L + \bm{Z}_R$；
     - 锚定校验共鸣流 $\bm{Z}_{\mathrm{cons}} = \mathrm{LN}(\bm{Z}_L)\odot\mathrm{LN}(\bm{Z}_R)\cdot w_{\mathrm{bridge}}$（旁路标出 $w_{\mathrm{bridge}}$ 含 Hard $\zeta_{\mathrm{anc}}$ 开关与纯锚定项）；
     - 失衡冲突流 $\bm{Z}_{\mathrm{asym}} = |\bm{Z}_L - \bm{Z}_R|$。
     再经 $g_{\mathrm{add}}, g_{\mathrm{cons}}, g_{\mathrm{asym}}$ 加权合并为 $\bm{H}_{\mathrm{cn}}$。
  4. **模块 3 & 4：`VETU` 与 `RAVD`（右侧）**：
     - 上支：`VETU` 用对侧 $\bm{Z}_0+\bm{Z}_R$ 调制 $\bm{h}_u$（对称地 $\bm{Z}_0+\bm{Z}_L$ 调制 $\bm{h}_v$），输出 $\tilde{\bm{h}}_{uv}=\tilde{\bm{h}}_u\odot\tilde{\bm{h}}_v$；
     - 下支：8 维交换不变描述符 $\bm{\phi}_q$ 经 $\mathrm{MLP}_{\mathrm{gate}}$ 输出门控、经 $\mathrm{MLP}_{\mathrm{res}}$ 输出 $s_{\mathrm{regime}}$；
     - 汇总打分 $s(u,v) = \mathrm{lin}(\beta\bm{H}_{\mathrm{cn}} + \mathrm{xijlin}(\tilde{\bm{h}}_{uv})) + s_{\mathrm{regime}}$，并标出训练目标 $\mathcal{L}_{\mathrm{BCE}} + \mu\,\mathcal{L}_{\mathrm{margin}}$（批内 $CN=0$ Top-$K$ 难负例）。

---

### 图 3：`figures/fig3_degradation_reversal.pdf`（第 6.1 节 主实验分析）
- **LaTeX 标签**：`\label{fig:degradation_reversal}`｜**建议画布比例**：宽 `16 cm` × 高 `5.8 cm`（1×4 子图并排）
- **核心作用**：视觉化展示“NCNC 跌破 NCN → `VeriNCN` 全面逆转”的对比幅度。
- **精确数据源与绘图数值**（取自 `FORMAL_RESULTS_9DS.json` / 论文表 3–5，3 种子均值 %）：
  - **子图 (a) `Amazon-Computers` (Hits@20)**：`NCN` **41.76**｜`NCNC` **33.17** (*-8.59 pp*)｜`VeriNCN` **45.66** (*+12.49 pp*)｜`VeriNCN-H` **45.34**
  - **子图 (b) `Coauthor-CS` (Hits@20)**：`NCN` **77.10**｜`NCNC` **66.98** (*-10.12 pp*)｜`VeriNCN` **76.58** (*+9.60 pp*)｜`VeriNCN-H` **76.31**（可加注 `Pure H100: NCN 90.05 vs NCNC 88.46 vs Hard 90.69`）
  - **子图 (c) `ogbl-collab` (Hits@20 & Deg-H20 双柱组)**：
    - `H20`：`NCN` **53.03**｜`NCNC` **47.46** (*-5.57 pp*)｜`VeriNCN` **52.49**｜`VeriNCN-H` **53.79** (*+6.33 pp*)
    - `Deg-Match H20`：`NCN` **21.80**｜`NCNC` **19.61**｜`VeriNCN` **22.14**｜`VeriNCN-H` **27.94** (*+8.33 pp*)
  - **子图 (d) `Actor` ($h=0.220$, Hits@100 & Hits@20)**：
    - `H100`：`NCN` **17.54**｜`NCNC` **15.17** (*-2.37 pp*)｜`VeriNCN` **21.00** (*+5.83 pp*)｜`VeriNCN-H` **20.96**
    - `H20`：`NCN` **2.19**｜`NCNC` **1.48**｜`VeriNCN` **5.87** ($3.97\times$)｜`VeriNCN-H` **5.65**
- **绘图细节**：在每个子图的 `NCN` 柱顶画一条水平灰色虚线，用 V 形折线箭头标明 `NCNC` 跌破虚线以及 `VeriNCN` 相对 `NCNC` 的净逆转幅度。

---

### 图 4：`figures/fig4_scratch_convergence.pdf`（第 6.4 节 从头收敛加速）
- **LaTeX 标签**：`\label{fig:convergence}`｜**建议画布比例**：宽 `16.5 cm` × 高 `5.4 cm`（1×3 子图并排）
- **核心作用**：展示 `VeriNCN-Base` 从随机初始化端到端训练 60 轮的加速效应（$2.4\times\sim 3.0\times$）。
- **精确数据源路径**：`E:/Z/SAVC_NCN_20261124/DEEP_DIAGNOSTICS.json` 中的 `convergence_scratch` 字段（对应曲线标签请写作 `NCNC`、`ctrl_mlp`、`VeriNCN-Base` 与 `VeriNCN-Base (+Margin)`）。
- **子图内容与关键标注点（3 种子均值）**：
  - **子图 (a) `Cora`（Hits@100 曲线，epoch 1→60）**：对比 `NCNC` (e1: 46.05 → e20: 73.43 → e40: 86.65 → e60: 88.17 / max 88.30)、`ctrl_mlp` (e60: 89.06)、`VeriNCN-Base` (e1: 47.00 → e20: 77.36 → e40: 88.05 → e60: 89.82 / max 89.94)。
  - **子图 (b) `CiteSeer`（Hits@20 曲线，凸显 $2.4\times$ 提速）**：`NCNC` 第 60 轮峰值 `79.05%`（ep_h20: `78.02%`）；`VeriNCN-Base` 在第 **25 轮**已达 **`78.53%`**（超过 `NCNC` 第 60 轮当前值），第 60 轮达 `81.98%`（max `82.27%`）。用水平虚线标出 `NCNC@e60`，并在 `e=25` 交点处标注 `$2.4\times$ 提速`。
  - **子图 (c) `PubMed`（Hits@100 或 Hits@20 曲线，凸显 $3.0\times$ 提速）**：`NCNC` 第 60 轮峰值 H100 `80.98%` / H20 `52.43%`；`VeriNCN-Base` 在第 **20 轮**即达 H100 **`81.38%`** / H20 **`52.89%`**（全面超越 `NCNC` 60 轮峰值），第 60 轮达 H100 `83.92%` / H20 `59.00%`。在 `e=20` 交点处标注 `$3.0\times$ 提速`。

---

### 图 5：`figures/fig5_hyperparam_sensitivity.pdf`（第 6.5 节 超参数敏感性与目标剥离）
- **LaTeX 标签**：`\label{fig:sensitivity}`｜**建议画布比例**：宽 `16.5 cm` × 高 `6.0 cm`（1×4 或 2×2 子图）
- **精确数据源路径**：`E:/Z/SAVC_V2_FORMAL_20261124/SENSITIVITY_GRID_TABLE.csv`（144 行完整 3-seed 均值）。
- **严格红线注意**：**严禁把 `anc_prior` 的 `0.05–1.00` 画成连续曲线**（代码核查证实该 5 点均走固定常数 `0.25`）。第 4 子图仅画 `Hard (0.25)` 与 `Soft` 的二值对比！
- **4 子图设计**：
  - **子图 (a) `sub_hidden` $d_h \in \{16, 32, 48, 64, 96, 128\}$**：双 Y 轴或折线展示 6 图（`Cora`, `CiteSeer`, `PubMed`, `Chameleon`, `Actor`, `Amazon_Photo`）的 Pure H100 曲线极为平坦（全区间波动仅 `0.06–0.46 pp`），并在顶部标出参数量 `32K → 465K`。
  - **子图 (b) `init_bmax` $B_{\max} \in \{0.5, 1.0, 1.5, 2.5, 4.0, 8.0\}$**：展示 `Cora / CiteSeer` 为完全水平直线（0.00 pp 波动），重点突出 `PubMed` 的 `Bal H20` / `Deg-Match H20` 在 $B_{\max}=2.5$ 处达到峰值（`62.12% / 41.64%`）而在 $8.0$ 处回落（`61.39% / 39.94%`）。
  - **子图 (c) `margin_weight` $\mu \in \{0.00, 0.02, 0.05, 0.08, 0.12, 0.20\}$**：绘制 `Actor`、`PubMed`、`Amazon_Photo` 的曲线，并用水平虚线画出原版 `NCNC` 基线（`Actor 15.17%`, `PubMed 83.66%`, `Photo 79.18%`），用双箭头清晰标出 $\mu=0$ 时（纯 BCE）即已获得的主架构增益（`Actor +4.03 pp`, `PubMed +1.88 pp`, `Photo +3.01 pp`）以及 $\mu=0.08\sim 0.12$ 对 `Actor` 的二次拔高（`+1.63 pp`）。
  - **子图 (d) `VeriNCN-H` vs `VeriNCN` 锚定模式对照柱状图**：以分组柱状图对比 6 图在 20 轮一致日程下的 `Bal H20` 与 `Deg-Match H20`（突出 `VeriNCN-H` 在 `Photo Deg-H20: 38.65% vs 36.00%`、`Actor H20: 5.99% vs 5.13%`、`PubMed H20: 62.12% vs 60.74%` 占优，默认 `VeriNCN` 在 `Cora H20: 70.90% vs 69.51%`、`CiteSeer H20: 80.66% vs 79.12%` 占优）。


---

### 图 6：`figures/fig6_density_phase_transition.pdf`（第 6.3 节 受控密度相变曲线）
- **LaTeX 标签**：`\label{fig:phase_transition}`｜**建议画布比例**：宽 `16.2 cm` × 高 `6.2 cm`（1×2 子图并排，每子图上下双区或双 Y 轴）
- **核心作用**：在严格固定同一图节点与特征的前提下，视觉化展示随训练边保留率 $r: 20\% \to 100\%$（平均度 $\bar{d}(r)$ 单调升高）出现的“过补全退化临界相变”与 `VeriNCN / VeriNCN-H` 精确接管逆转。
- **精确数据源与绘图数值**（3 种子 Pure H100 均值，%）：
  - **左子图 (a) `Amazon-Computers`**（横轴保留率 $r$ / 标出对应 $\bar{d}(r)$）：
    - `r=20%` ($\bar{d}=6.44$)：`NCN` **47.08**｜`NCNC` **54.90** (`NCNC-NCN = +7.82`)｜`VeriNCN` **54.45**｜`VeriNCN-H` **54.49** (`-0.41`)
    - `r=35%` ($\bar{d}=11.26$)：`NCN` **60.20**｜`NCNC` **65.85** (`+5.65`)｜`VeriNCN` **65.35**｜`VeriNCN-H` **65.16** (`-0.50`)
    - `r=50%` ($\bar{d}=16.09$)：`NCN` **66.04**｜`NCNC` **69.99** (`+3.96`)｜`VeriNCN` **70.17**｜`VeriNCN-H` **69.83** (`+0.18`)
    - `r=65%` ($\bar{d}=20.92$)：`NCN` **68.84**｜`NCNC` **71.95** (`+3.11`)｜`VeriNCN` **72.91**｜`VeriNCN-H` **72.60** (`+0.95`)
    - `r=80%` ($\bar{d}=25.74$)：`NCN` **72.36**｜`NCNC` **71.95** (`-0.41`)｜`VeriNCN` **75.05**｜`VeriNCN-H` **75.41** (`+3.46`)
    - `r=100%` ($\bar{d}=32.20$)：`NCN` **74.87**｜`NCNC` **73.23** (`-1.64`)｜`VeriNCN` **76.72**｜`VeriNCN-H` **76.78** (`+3.55`)
    - 在 $\bar{d}\approx 24$ 处绘制垂直点划线“过补全退化相变临界点（$\text{NCNC}<\text{NCN}$）”。
  - **右子图 (b) `Coauthor-CS`**：
    - `20%` ($\bar{d}=1.61$)：`61.85 / 62.03 / 63.00 / 62.77`；`35%` ($2.81$)：`69.75 / 70.09 / 71.21 / 71.28`；`50%` ($4.02$)：`75.97 / 75.70 / 77.15 / 77.36`；`65%` ($5.23$)：`82.20 / 82.21 / 83.19 / 83.46`；`80%` ($6.43$)：`84.66 / 84.45 / 86.04 / 86.16`；`100%` ($8.00$)：`90.05 / 88.46 / 90.58 / 90.69`。

### 图 7：`figures/fig7_gate_and_case_study.pdf`（第 6.6 节 学习参数分化与真实节点对案例）
- **LaTeX 标签**：`\label{fig:case_study}`｜**建议画布比例**：宽 `16.8 cm` × 高 `6.8 cm`（左栏参数分布 + 右栏双子图拓扑实例）
- **左栏（9 图参数物理分化）**：
  - 绘制全 9 图 LOO 相对系数 $\gamma_{\mathrm{rel}}$ 水平条形图（蓝色正值：`PubMed +0.1764`, `Chameleon +0.1107`, `CiteSeer +0.0917`, `Cora +0.0131`；赤橙负值：`Computers -0.1144`, `Photo -0.1027`, `collab -0.0796`, `Coauthor-CS -0.0426`, `Actor -0.0272`），并附 $s_{\mathrm{regime}}$ `P10–P50–P90` 箱线/误差条。
- **右栏（真实子图节点对案例，Seed 0）**：
  - 上面板（`Amazon-Computers` Hub FP 压制）：节点对 `(7742, 13002)`（度 `650, 21`, `CN=0`, `52` 条缺失腿）；标出质量压制 `34.28 → 33.02`、状态残差 $s_{\mathrm{regime}}=-0.407$，位次 **`#52` (logit `4.64`) $\downarrow$ `#783` (logit `1.44`)**。
  - 下面板（`Actor` $CN=0$ 3-Hop 挽救）：节点对 `(1672, 3089)`（度 `16, 9`, `CN=0`）；画出核心锚定腿 `w=887`（$c_e=3$，中继 `1165, 4053, 6416`）、`w=5651`（$c_e=2$）、`w=1071`（$c_e=2$）与左腿 `4053, 6416`，标出 `mass_anc=0.86`, $s_{\mathrm{regime}}=+0.782$，位次 **`#3704` (logit `-1.60`) $\uparrow$ `#1238` (logit `+1.11`)**。
