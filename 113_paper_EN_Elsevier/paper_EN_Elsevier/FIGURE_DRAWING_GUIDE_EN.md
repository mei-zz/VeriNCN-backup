# VeriNCN English Manuscript Figure Drawing & Translation Guide

> Companion guide for `E:/Z/SAVC_V2_PAPER_EN_20261127/main.tex` (**Elsevier `elsarticle` Submission Package**).
> **Status (2026-11-27 Revised & Verified)**: All **8 pure-English vector graphics** (**Fig. 1--Fig. 7** in the main text + **Appendix Fig. D.8 / S1**, each with `.pdf` and `.svg`) have been generated, multi-round visually audited against raw JSON/CSV data for zero overlap/clipping and zero Chinese characters, and formally embedded into `main.tex` (and self-contained `main_EN_SUBMISSION_SINGLEFILE.tex`) via `\includegraphics[width=0.98\textwidth]{...}`.
>
> **LaTeX Figure Number ↔ Filename Mapping**: **Fig. 1** (`fig1_motivation_paradox.{pdf,svg}`, Sec. 1), **Fig. 2** (`fig2_verincn_architecture.{pdf,svg}`, Sec. 4), **Fig. 3** (`fig3_degradation_reversal.{pdf,svg}`, Sec. 6.1), **Fig. 4** (`fig6_density_phase_transition.{pdf,svg}`, Sec. 6.3), **Fig. 5** (`fig5_gate_and_case_study_revised.{pdf,svg}`, Sec. 6.6), **Fig. 6** (`fig4_scratch_convergence.{pdf,svg}`, Sec. 6.7), **Fig. 7** (`fig7_hyperparameter_stability_revised.{pdf,svg}`, Sec. 6.8), **Fig. D.8 (Supp. S1)** (`figS1_sensitivity_and_seed_diagnostics_revised.{pdf,svg}`, Appendix D).

---

## 1. Unified English Terminology & Color Palette (Match Journal-Grade Aesthetics)
- **Models**: `NCN` (`#6B7A8C`), `NCNC` (`#C8553D`), `VeriNCN` (`#1D4E89`), `VeriNCN-H` (`#1B7A6E`), `Z_asym` / `B_max` (`#C68B2C`).
- **Fonts**: `Arial` / `Helvetica` for labels/axes; italic `Times New Roman` for math symbols.

---

## 2. Exact Chinese-to-English Text Replacement Table for `Fig. 1 -- Fig. 5` (`.drawio` / `.opju`)

| Figure File | Chinese Label in Existing Source | Exact English Replacement |
|---|---|---|
| **`fig1_motivation_paradox`** | 稀疏同配图：有效补全 | **(a) Sparse Homophilic Graph: Valid Completion** |
| (`\label{fig:motivation}`) | 枢纽 / 异配图：单侧过补全退化 | **(b) Dense Hub / Heterophilic Graph: Unilateral Over-Completion Collapse** |
| | `VeriNCN`：结构锚定与双侧校验 | **(c) VeriNCN: 3-Hop Structural Anchoring & Bilateral Verification** |
| | 观测三跳路径 / 候选缺失腿 | Observed 3-Hop Path / Candidate Missing Leg |
| | 双侧补全均可获三跳支撑 / 无三跳支撑 ($c_e=0$) | Bilaterally 3-Hop Anchored / Unanchored ($c_e=0$) |
| | 观测共同邻居 / 直接相加 / 无锚定补全 / 单侧虚拟质量膨胀 | Observed CN ($\bm{Z}_0$) / Blind Sum / Unanchored Completion / Unilateral Mass Inflation |
| | 削弱观测信号 / 三跳锚定流 / 单侧虚拟质量软上限 | Masks Observed Signal / 3-Hop Anchored Stream / Soft Virtual Mass Cap ($B_{\max}$) |
| **`fig2_verincn_architecture`** | 算子级重构区（预测器内部，线性 $O(|\mathcal{B}|\bar{d}d)$ 复杂度） | **Operator-Level Reconstruction Inside Predictor (Linear Complexity)** |
| (`\label{fig:architecture}`) | 输入子图与共享宿主 / 共享 GCN 编码器保持不变 | Input Subgraph & Shared Host / Shared GCN Encoder Unchanged |
| | 一跳邻接重叠 / 单侧候选 / 观测共同邻居计数 | 1-Hop Adj. Overlap / Unilateral Candidates / Observed CN Count ($c_0$) |
| | 阶段 1：`SALC` 结构锚定与留一校准（零遍历提取 $c_e$） | **Stage 1: SALC** — 3-Hop Anchoring & LOO Debiasing ($c_e$ at Zero Extra Traversal) |
| | 3-hop 锚定/非锚定质量划分 | 3-Hop Topologically Anchored / Unanchored Mass Partitioning |
| | 阶段 2：`TVD` 锚定校验三流向量解耦 | **Stage 2: TVD** — Anchor-Verified Tri-Stream Vector Decoupling |
| | 阶段 3：`VETU` 对侧虚拟证据端点回写 | **Stage 3: VETU** — Cross-Side Virtual-Evidence Endpoint Writeback |
| | 阶段 4：`RAVD` 去偏结构状态调节与训练期排序保护 | **Stage 4: RAVD** — Regime-Aware Modulation & Cold-Negative Margin Alignment |
| **`fig3_degradation_reversal`** | `ogbl-collab (235K 节点, h=0.82)` | `(c) ogbl-collab (235K nodes, h = 0.82)` |
| (`\label{fig:degradation_reversal}`) | `Actor 异配图 (h=0.22)` | `(d) Actor Heterophilic (h = 0.22)` |
| **`fig4_scratch_convergence`** | `3.0x 提速` / `2.4x 提速` / 从头训练轮次 | `3.0x Speedup` / `2.4x Speedup` / `Training Epoch` |
| **`fig5_hyperparam_sensitivity`** | `sub_hidden` ($d_h$) / `init_bmax` ($B_{\max}$) / `margin_weight` ($\mu$) / 锚定模式对照 | Same English math labels; replace `极差` $\to$ `Range (pp)`, `纯 BCE` $\to$ `Pure BCE ($\mu=0$)` |

---

## 3. Specifications for New `Fig. 6` & `Fig. 7`

### `fig6_density_phase_transition.pdf` (Sec. 6.3, `\label{fig:phase_transition}`)
- **Layout**: `16.2 cm × 6.2 cm`, 1×2 side-by-side panels (`(a) Amazon-Computers`, `(b) Coauthor-CS`), each with upper accuracy curves (`NCN`, `NCNC`, `VeriNCN`, `VeriNCN-H`) and lower delta bars (`NCNC - NCN` vs `Best - NCNC`) over $r \in \{20\%, 35\%, 50\%, 65\%, 80\%, 100\%\}$ (annotated with $\bar{d}(r)$: `6.44..32.20` for Computers and `1.61..8.00` for CS). Mark the vertical critical density threshold at $\bar{d}\approx 24$ on `Amazon-Computers` where `NCNC - NCN` flips sign (`+3.11 -> -0.41 -> -1.64 pp`) and `VeriNCN-H - NCNC` surges (`+0.95 -> +3.46 -> +3.55 pp`).

### `fig7_gate_and_case_study.pdf` (Sec. 6.6, `\label{fig:case_study}`)
- **Layout**: `16.8 cm × 6.8 cm`, 2-column composite:
  - **Left panel (9-Graph Learned Parameter Differentiation)**: Horizontal diverging bar chart of learned LOO coefficient $\gamma_{\mathrm{rel}}$ (positive in blue `#1D4E89` on sparse/homophilic `PubMed +0.1764`, `Chameleon +0.1107`, `CiteSeer +0.0917`, `Cora +0.0131`; negative in terracotta `#C8553D` on dense/heterophilic `Computers -0.1144`, `Photo -0.1027`, `collab -0.0796`, `CS -0.0426`, `Actor -0.0272`) paired with `s_regime` P10–P50–P90 intervals.
  - **Right top (`Amazon-Computers` Hub FP Suppression)**: Pair `(7742, 13002)`, `deg=(650, 21)`, `CN=0`, 52 legs, mass compressed `34.28 -> 33.02`, $s_{\mathrm{regime}}=-0.407$, rank **#52 (logit 4.64) $\downarrow$ #783 (logit 1.44)**.
  - **Right bottom (`Actor` $CN=0$ 3-Hop Rescue)**: Pair `(1672, 3089)`, `deg=(16, 9)`, `CN=0`, 10 anchored legs out of 25 (`w=887, c_e=3` via `z in {1165, 4053, 6416}`; `w=5651, 1071, 4053, 6416`), `mass_anc=0.86`, $s_{\mathrm{regime}}=+0.782$, rank **#3704 (logit -1.60) $\uparrow$ #1238 (logit +1.11)**.
