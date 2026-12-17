# VeriNCN 三智能体协同改稿、审计与全局优化报告（2026-12 终稿版）

## 1. 三智能体分工与多轮协作机制

本次改稿在完整复制原版中英文论文（`main_EN_SUBMISSION_SINGLEFILE.tex` 与 `main_CN_FINAL_20261127.tex`）的基础上，按三智能体协同工作流执行了三轮迭代：

* **Agent 1（修改执行者 / Editor Agent）**：在原稿全篇结构上完成中英文双版本重写，全面替换独立测试集（Stage 1–4，832 次独立测试 + 48 次验证集架构锁定）的全部正文数据、公式（`SALC=clean`）、9 张正文三线表、6 张附录三线表及算法伪代码（Algorithm 1）。
* **Agent 2（数值与合规核查者 / Auditor Agent）**：通过 Python 自动化校验脚本对双版本 `.tex` 执行三轮全量审计，逐项核对 5 条一致性红线、LaTeX 环境/标签/引用完整性、逐行加粗规则与参数解析式精确值。
* **Agent 3（全局故事线与审稿防御顾问 / Strategist Agent）**：固定全篇六幕核心故事线，审视审稿人最易攻击的四个薄弱环节（`S1–S3` 平台期、`ctrl_shuffled` 接近、`MPLP+` 对比、`ogbl-collab` 5 种子 3 平局），并推动 Round 2/3 将其转化为强防御性叙事与量化证据。

---

## 2. 三轮多智能体讨论与整改记录

### Round 1：全稿复制升级与数据底座替换
* **Agent 1 执行**：
  1. 完整构建英文终稿 `main_EN_REVISED_202612.tex`（114 KB，含 7 节正文 + 9 张正文表 + 6 张正文图 + 完整附录 A–D 共 6 张附录表、2 张附录图及精简版 Algorithm 1）与中文终稿 `main_CN_REVISED_202612.tex`（101 KB，1-to-1 数值与结构对齐，含中英文摘要与 32 条完整参考文献）。
  2. 将引言退化证据由旧版验证集替换为独立测试集 **6/6 非引文图 `Hits@20` 全线跌破 NCN**（9 图均值 -2.30 pp）及 `Coauthor-CS` 主指标 -2.96 pp。
  3. 从公式、Algorithm 1 与 Table A.1 中彻底清除已废弃的 $\alpha_{\mathrm{hub}}, \kappa, B_{\max}, \eta_{\mathrm{unanc}}$ 与旧 Proposition 3，并将 Table A.1 解析式精确更新为 $6dd_h + 9d + 3d_h + 711$（`SALC` 仅 3 个活跃标量）。
  4. 将 Suite B 留一消融严格对齐至同损失口径（$\mu=0.08$ Stage 2 `VeriNCN-H`），修复原汇总脚本跨损失对比错配。

### Round 2：Agent 2 自动化红队审计 + Agent 3 故事线精修（检出并修复 5 项实质缺陷）
* **缺陷 1（Agent 2 检出 — Table 5 `FP20 Deg` 行最优加粗错位）**：原稿 Table 5 中将 `ogbl-collab` 的 `28.1` 与 `Actor` 的 `85.3` 加粗，但同行 `NCN` 分别更低（`26.1` 与 `75.7`）；同时漏加粗 9 图均值行的绝对最低值 `VeriNCN 77.2`（优于 `NCN 81.3` 与 `NCNC 93.3`）。
  * **修复**：严格按“每行最小值加粗”规范重构 Table 5 全部 10 行，并在正文突出 `VeriNCN` 9 图平均 `FP20 Deg` 夺得四法最低（**77.2**）。
* **缺陷 2（Agent 3 检出 — `ctrl_shuffled` 的二阶向量对齐论据不够强）**：仅举 3 个单图案例不足以完全压制“既然标量门控已占 +1.82 pp，为何不删掉 `TVD/VETU`”的审稿追问。
  * **修复**：Agent 2 追加全 9 图同损失（$\mu=0.08$）`VeriNCN-H` vs. `ctrl_shuffled_clean` 副指标汇总计算并增补 **Appendix Table C.1**，发现 intact 向量对齐带来全 9 图平均 **`Hits@20` +0.77 pp**（55.76% vs. 54.99%；纯 BCE `VeriNCN` **+0.80 pp、7/9 胜**）与全 9 图平均 **`Deg-Matched H20` +1.45 pp**（42.82% vs. 41.37%，**7/9 图胜出**，`Cora` +6.21、`Chameleon` +4.94、`PubMed` +3.27 pp），直接写入 Abstract、Sec. 6.3 与 Sec. 7.1。
* **缺陷 3（Agent 2 检出 — Sec. 6.2 10-seed 增幅未注明对应变体）**：正文中列举的 5 图最大增幅（`Actor +4.69`、`Photo +3.73`、`CS +3.70`、`Computers +3.65`、`PubMed +2.78`）分别来自 `VeriNCN-H` 与 `VeriNCN`。
  * **修复**：在括号中逐图显式标注 `[VeriNCN]` / `[VeriNCN-H]`，消除混列歧义。
* **缺陷 4（Agent 2 检出 — 孤立章节标签与表注加粗规则缺失）**：`\label{sec:ablation_test}` 未在引言伏笔句中显式 `\ref`；Table 8（Suite B）表注未明示加粗阈值（$\Delta \le -0.35$\,pp）。
  * **修复**：补全引言与附录 A 交叉引用，并在 Table 8 注脚明确加粗规则。
* **缺陷 5（Agent 3 检出 — 验证期与测试期表格物理边界防混写）**：确保历史验证期机理实验（Table 1、Table D.1–D.2、Fig. D.1–D.2）每张表题/图注首句均标注 `Validation-phase / 测试前验证期`，正文主战绩 100% 源自 `FINAL_TEST_EVAL_202612`。

### Round 3：终审自动化签收结果
* `main_EN_REVISED_202612.tex`：79/79 环境配对、0 未定义引用、0 非公式孤立标签、0 中文字符、0 禁词/旧验证数字残留、0 废弃参数残留 → **PASS**。
* `main_CN_REVISED_202612.tex`：76/76 环境配对、0 未定义引用、0 未定义参考文献、0 非公式孤立标签、0 禁词/旧验证数字残留、0 废弃参数残留 → **PASS**。

---

## 3. 全篇图片复用与逐张待优化清单（供后续单独逐张精修）

| 图号 | 所在位置 | 文件名（`figures/` 目录） | 当前状态 | 分类判定 | 后续单独优化具体清单 |
|---|---|---|---|---|---|
| **Fig. 1** | 正文 Sec. 1 | `fig1_motivation_paradox.pdf`（当前暂挂 `fig1_degradation_panels_test.pdf`） | 下半 3 面板测试集数据图已生成；上半拓扑示意图需改 `.drawio` | **需单独优化（P0）** | 1. 打开 `figures_and_plotting/fig1_motivation_paradox_EN/CN.drawio`。<br>2. 删除面板 (c) 中已废弃的红色/赭石色软上限标尺 $B_{\max}$ 与 $\alpha_{\mathrm{hub}}$ 标签，改为标注 `SALC (3-hop + LOO)` 与 `RAVD Regime Gating`。<br>3. 将 `fig1_degradation_panels_test.svg` 拼入底部，替换旧版 2 柱验证集微图，导出为 `fig1_motivation_paradox.pdf` 并更新 `\includegraphics`。 |
| **Fig. 2** | 正文 Sec. 4 | `fig2_verincn_architecture.pdf` | 已复制旧版 PDF 占位；需改 `.drawio` 同步 `SALC=clean` | **需单独优化（P0）** | 1. 打开 `figures_and_plotting/fig2_verincn_architecture_EN/CN.drawio`。<br>2. 删除 Stage 1 (`SALC`) 框内的 `Hub penalty α_hub ≥ 0`、`Soft cap B_max`、`Damping η_unanc` 三个已删除节点。<br>3. 增加两道浅灰虚线大框，显式分层标注**前端证据构建层（`SALC + TVD + VETU`）**与**后端状态调节层（`RAVD`，注明 `7/8 scalar regime stats`）**。<br>4. 导出 PDF 覆盖 `paper_EN_Elsevier/figures/` 与 `paper_CN/figures/` 中的同名文件。 |
| **Fig. 3** | 正文 Sec. 6.2 | `fig3_degradation_reversal_test.pdf` | 已按独立测试集数据全新生成并入库（零遮挡） | **可直接用 / 可选精修（P1）** | 当前已达到投稿清晰度；后续如需精修，可从原始逐种子 JSON 补充 3-seed `Hits@20` 误差棒，并为中文稿生成中文坐标轴版本。 |
| **Fig. 4** | 正文 Sec. 6.3 | `fig4_ablation_causal_test.pdf` | 已按 279 次测试消融数据全新生成并入库（含修正同损失 Suite B） | **可直接用 / 可选精修（P1）** | 当前已达到投稿清晰度；后续可选精修：微调面板 (a) 图例与折线间距，以及为中文稿生成中文标签版本。 |
| **Fig. 5** | 正文 Sec. 6.3 | `fig5_learned_scalars_test.pdf` | 已按 `FINAL_LEARNED_SCALARS_9DS.csv` 全新生成并入库 | **可直接用 / 可选精修（P1）** | 当前双联图（LOO 符号二分 + 权重范数）完整自洽；若想恢复旧版右栏“真实节点对微观子图案例”，需从新 Test 集冻结权重中重新抽取一对新划分节点对再重绘，**切勿直接沿用旧验证集节点 ID 与旧排名**。 |
| **Fig. 6** | 正文 Sec. 6.4 | `fig_external_pareto_test.pdf` | 已按 L4 实测显存与 `ogbl-collab` H50 全新生成并入库 | **可直接用 / 可选精修（P1）** | 当前引出线无遮挡；若排版时缩至单栏宽度，建议微调图幅比例至 `5.2 × 3.6 in` 以放大字号。 |
| **Fig. D.1** | 附录 D | `fig6_density_phase_transition.pdf` | **原始图片直接复用**（已入库） | **直接复用（无需重画）** | 保持原矢量图，图注已严格限定为“验证期受控密度相变研究”，与正文独立测试集隔离。 |
| **Fig. D.2** | 附录 D | `fig4_scratch_convergence.pdf` | **原始图片直接复用**（已入库） | **直接复用（无需重画）** | 保持原矢量图，图注已严格限定为“验证期从头收敛对照”。 |

---

## 4. 全局投稿级优化建议（Agent 3 最终建议）

1. **优先修改 Fig. 1 与 Fig. 2 的 `.drawio` 源文件**：正文文字、公式、算法与全部 15 张表格（9 主表 + 6 附录表）均已完成多轮校准并实现零缺陷签收，目前唯一与新方法公式存在微小视觉滞后的是 Fig. 1 与 Fig. 2 的旧版 `.drawio`（仍含 $B_{\max}$ / $\alpha_{\mathrm{hub}}$ 字样），建议下一步优先逐张精修这两张图。
2. **中英文图表语言统一**：当前新生成的 Fig. 3–Fig. 6 均为纯英文矢量图（适用于直接投 *Knowledge-Based Systems* / SCI 期刊）；若需同步提交中文稿，只需在 `plot_verincn_test_figures.py` 中增加 `LANG="CN"` 标题/坐标字典一键重跑即可。
3. **关于 `ogbl-collab` 5 种子早停细节**：正文中已将其正面解读为“零初始化安全回退将跨种子标准差压缩 2.9×”，若审稿人追问逐种子细节，可直接从 `FINAL_TEST_REPORT_9DS.md` 提取 5 个种子的逐项明细作为 rebuttal 表格回复。
