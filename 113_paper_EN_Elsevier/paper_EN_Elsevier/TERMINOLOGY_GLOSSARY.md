# VeriNCN Chinese-to-English Canonical Terminology & Style Glossary

> Mandatory single source of truth for parallel translators (`part1_sec1_to_5.tex` & `part2_sec6_to_app.tex`) and the red-team polish auditor.

## 1. Core Architecture, Variants, and Module Names (Exact Spelling)
- **Over-Completion Degradation Paradox**: 过补全退化悖论
- **VeriNCN**: 默认软门控主模型 (`savc_v2_no_anc_split`, $\zeta_{\mathrm{anc}} = 1$) — Structure-Anchored and Bilaterally-Verified Neural Common Neighbor Architecture (soft-gated default)
- **VeriNCN-H**: 硬锚定去偏变体 (`savc_v2_full`, $\zeta_{\mathrm{anc}}(\tau_{\mathrm{anc}}) = \frac{\tau_{\mathrm{anc}} + m_L^{\mathrm{anc}} + m_R^{\mathrm{anc}}}{\tau_{\mathrm{anc}} + m_L + m_R}$) — Hard-anchored debiasing variant
- **VeriNCN-Base**: 零起点收敛轻量对照 — Lightweight base variant used in scratch-training convergence trials
- **SALC**: 结构锚定与留一去偏校准器 — Structure-Anchored and Leave-One-Out Calibrator
- **3-Hop Topologically Anchored / Unanchored Mass Partitioning**: 3-hop 拓扑锚定/非锚定质量划分 (**STRICTLY FORBIDDEN**: never translate as "Orthogonal Split")
- **TVD**: 锚定校验的三流向量解耦器 — Anchor-Verified Tri-Stream Vector Decoupler
  - Additive completion stream ($\bm{Z}_{\mathrm{add}}$): 加性补全流
  - Anchor-verified bilateral consonance stream ($\bm{Z}_{\mathrm{cons}}$): 锚定校验双侧共鸣流
  - Unilateral asymmetry / conflict stream ($\bm{Z}_{\mathrm{asym}}$): 单侧失衡冲突流
- **VETU**: 对侧虚拟证据端点回写器 — Cross-Side Virtual-Evidence Endpoint Writeback Updater
- **RAVD**: 去偏结构状态调节与前排冷负例保护解码器 — Regime-Aware Verified Decoder with cold-negative margin alignment
- **Target-Link Removal (TLR)**: 目标边移除
- **Inductive query-level inference independence**: 严格逐查询推理独立性 (no cross-query batch coupling along `dim=0`)

## 2. Control Variants, Baselines & Evaluation Metrics
- **Missing legs / candidate missing legs**: 缺失腿 / 候选缺失腿
- **3-hop closure witnesses ($c_e$)**: 3-hop 拓扑闭合计数 / 见证数
- **Leave-One-Out Propensity Debiasing (LOO)**: 留一基线去偏
- **Sign-constrained non-negative hub penalty ($\alpha_{\mathrm{hub}}$)**: 符号受限非负枢纽惩罚
- **Soft virtual mass cap ($B_{\max}$)**: 单侧虚拟质量软上限
- **Pure-MLP** (`\texttt{Pure-MLP}`): 去除 8 维状态描述符 $\bm{\phi}_q$ 的真纯容量控制
- **`ctrl_mlp`**: 含 $\bm{\phi}_q$ 的同容量未解耦控制
- **`ctrl_shuffled` / `ctrl\_shuf`**: 查询内特征通道置乱控制 (intra-query feature-channel permutation control)
- **`Bal-Best` / `Pure-Best`**: 综合前排平衡选点 / 纯主指标最优选点
- **`Global MRR` / `1:20 qMRR`**: 全局平均倒数排名 / 每查询 1:20 负样本池 MRR
- **`CN-Matched AP` (`CN-M AP`) / `Deg-Matched H20` (`Deg-M H20`)**: CN 分层匹配 AP / 度四分位匹配 Hits@20
- **`pAUC@1\%`**: 低假阳性率区间曲线下面积 ($\mathrm{FPR}\le 0.01$)
- **`top100\_fp` / `rest\_neg` / `pos\_cn0` / `pos\_cngt0`**: 前排 Top-100 假阳性 / 其余负例 / $CN=0$ 冷启动真阳性 / $CN>0$ 热启动真阳性
- **Validation-only (`\texttt{test=False}`)**: All 2,047 runs are strictly validation-only; NEVER claim test-set evaluation for VeriNCN.

## 3. LaTeX Technical Rules (for `pdflatex`)
- **Zero Chinese characters** anywhere in English `.tex` files (`[\u4e00-\u9fff]` must return 0 matches).
- Keep exact `\label{...}`, `\ref{...}`, `\eqref{...}`, `\cite{...}` keys identical to `main_CN_FINAL_20261127.tex`.
- For \texttt{VeriNCN} / \texttt{NCNC} etc. inside section titles or captions, keep valid LaTeX.
- Use `Algorithm 1` with `\Require` / `\Ensure` (no Chinese labels). Use `Proposition 1/2/3` and `Proof.` (`theorem`/`proof` environment).
