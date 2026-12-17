# VeriNCN 最终投稿工作空间清单 (`VeriNCN_Submission_Package_202612`)

- **创建时间**：2026-12-10
- **存放路径**：Google Drive -> `Z-VeriNCN备份/Z/VeriNCN/VeriNCN_Submission_Package_202612/`
- **核心定位**：严格基于独立 Held-Out Test 集（Stage 1 架构锁 + Stage 2 统一宿主与 10/5-seed + Stage 3 2024-2026 六大外部强基线 + Stage 4 279 次全量消融）重构的中英文投稿包，旧目录（`paper_EN_Elsevier`、`paper_CN`、`experiments`）保持只读未改动。

---

## 一、目录结构总览

```text
VeriNCN_Submission_Package_202612/
├── README_PACKAGE_MANIFEST.md                # 本清单与后续精修指南
├── data_and_tables/                          # 【全部实验原始 CSV/MD + 标准化画图/论文汇总 Excel + 绘图脚本】
│   ├── VeriNCN_Submission_Tables_202612.xlsx # 8 个工作表（含修正同口径 Suite B，可直接导入 Origin/Excel 绘图）
│   ├── plot_verincn_test_figures.py          # 一键生成全套 5 张新矢量图（PDF + SVG）
│   ├── FINAL_TEST_TABLES_9DS.csv             # Stage 2 独立测试集原始表
│   ├── FINAL_COMBINED_TEST_TABLES_9DS.csv    # Stage 2+3 15 方法独立测试集原始表
│   ├── FINAL_ABLATION_LADDER_9DS.csv         # Stage 4 Suite A 原始表
│   ├── FINAL_ABLATION_SUBITEMS_6DS.csv       # Stage 4 Suite B 原始表
│   ├── FINAL_LEARNED_SCALARS_9DS.csv         # Stage 4 收敛标量原始表
│   ├── FINAL_TEST_REPORT_9DS.md
│   ├── FINAL_COMBINED_TEST_REPORT_9DS.md
│   └── FINAL_ABLATION_REPORT_9DS.md
├── paper_EN_Elsevier/                        # 【英文 Elsevier 可修改投稿稿件包】
│   ├── main.tex                              # 已全篇替换为新实验数据与 6 幕故事线的完整可编译源码
│   ├── references.bib                        # 完整参考文献库
│   ├── TERMINOLOGY_GLOSSARY.md               # 中英术语统一表
│   ├── FIGURE_DRAWING_GUIDE_EN.md            # 原版英文配图规范
│   └── figures/                              # 全部新生成矢量图 + 可编辑 draw.io 源文件 + 保留补充图
└── paper_CN/                                 # 【中文 XeLaTeX 可修改稿件包】
    ├── main.tex                              # 已全篇替换为新实验数据与 6 幕故事线的完整可编译源码
    ├── references.bib                        # 完整参考文献库
    ├── FIGURE_DRAWING_GUIDE_CN.md            # 原版中文配图规范
    └── figures/                              # 全部新生成矢量图 + 可编辑 draw.io / Origin(.opju) 源文件
```

---

## 二、核心数据替换与口径修正摘要

1. **六幕固定主故事线**：
   - 第 1 幕：独立测试集上的**前排过补全退化悖论**（原版 NCNC 在 `Coauthor-CS` 主指标 -2.96 pp，在全部 6/6 非引文图 `Hits@20` 全面跌破一跳 NCN，9 图平均 `Hits@20` -2.30 pp，且 `FP20 Deg` 显著膨胀）。
   - 第 2 幕：Stage 1 仅验证集探测锁定零死区精简架构 **`SALC=clean`**（移除 $lpha_{\mathrm{hub}}, \kappa, B_{\max}, \eta_{\mathrm{unanc}}$），重塑为“前端证据构建层（SALC+TVD+VETU）+ 后端状态调节层（RAVD）”两层协同结构。
   - 第 3 幕：全 15 方法独立测试集评估中，`VeriNCN-H`（**77.93%**）与 `VeriNCN`（**77.92%**）居 9 图均值前两位，5 主力图 10-seed 全部 **10/10 全胜**（64 对种子 57/5/2，$p_t<10^{-17}$），在 `ogbl-collab` 上领先 `MPLP+` **+5.23 pp** 且显存降 **66.1%**。
   - 第 4 幕：279 次独立测试消融证明 `S3->S4 (+RAVD)` 协同跃升（76.03% -> 77.95%），并通过 `Pure-MLP` / `ctrl_shuffled` / `VeriNCN-H` 确立“3-hop 标量状态门控为主（+1.82 pp）、双侧向量对齐为辅（7/9 图胜 + 前排 H20/FP20 精修）”三层因果归因，并修正 Suite B 与同损失 `VeriNCN-H (mu=0.08)` 对齐。
   - 第 5 幕：隔离保留验证期密度相变与从头收敛作为补充机理证据，全面更新 9 图 L4 GPU 耗时与显存。
   - 第 6 幕：主动披露四项边界（标量主导、与 `MPLP+` 体制互补、`ogbl-collab` 零初始化安全回退、子项体制依赖）。

---

## 三、后续最终投稿前的精修待办（Checklist）

- [ ] **Fig. 1（`fig1_motivation_paradox.drawio`）**：打开中英文 `.drawio`，删除面板 (c) 中旧版 $B_{\max}$ 标尺与 $lpha_{\mathrm{hub}}$ 标签，并用 `fig1_degradation_panels_test.svg` 替换底部旧验证集柱图后导出 PDF。
- [ ] **Fig. 2（`fig2_verincn_architecture.drawio`）**：打开中英文 `.drawio`，在 SALC 模块内删除 `Hub penalty` / `Soft cap Bmax` / `Damping` 三个已清理项，用外框标出“前端证据构建层”与“后端状态调节层”两层协同结构，导出替换 `fig2_verincn_architecture.pdf`。
- [ ] **本地编译校验**：
  - 英文：`cd paper_EN_Elsevier && pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex`
  - 中文：`cd paper_CN && xelatex main.tex && bibtex main && xelatex main.tex && xelatex main.tex`
