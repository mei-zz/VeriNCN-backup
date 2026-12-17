# SAVC-v2 中文论文三轮撰写与编译精修记录（REVISION_LOG）

- **日期**：2026-11-25
- **工作目录**：`E:/我的资料库/Documents/Downloads/DCDLP-main/SAVC_V2_PAPER_CN_20261125/`（联接：`E:/Z/SAVC_V2_PAPER_CN_20261125/`）
- **编译器**：MiKTeX `xelatex`（`ctexart`, UTF-8, `Times New Roman`）

---

## 第一轮（Round 1）：全稿撰写、数据提取与首次编译排错

1. **数据源精确对齐**：从 `FORMAL_RESULTS_9DS.json`、`SENSITIVITY_AND_EFFICIENCY.json`、`DEEP_DIAGNOSTICS.json`、`data_loader_9ds.py`、`metrics_v2.py` 与 `savc_v2_model.py` 提取全部 9 数据集统计、351 项正式评估均值与标准差、198 项机理/收敛诊断与 432 项超参敏感性数值，完成 `main.tex` 全文（中英文双语摘要 + 第 1–7 节 + 3 个形式化命题及证明 + 8 张完整三线表 + 5 处标准化矢量图留空占位框 + 30 篇参考文献）与 `references.bib`。
2. **首次编译排错**：
   - 发现本地 MiKTeX 未安装 `adjustbox.sty` 与 `mathtools.sty`，改用标准 `graphicx` 的 `\resizebox{\textwidth}{!}{...}` 与 `amsmath`/`amssymb`；
   - 发现 `\FigurePlaceholder` 宏内 `\texttt{#2}` 传入带下划线的预留文件名触发 `Missing $ inserted`，改用 `\texttt{\detokenize{#2}}` 并为 5 张图补全标准 `figure` 浮动环境与 `\caption`/`\label`；
   - 将 `ctexart` 选项 `[10.5pt]` 修正为 `[zihao=5]` 消除未用全局选项警告。
   - **结果**：首次双遍编译成功（`PASS1=0, PASS2=0`，20 页 PDF）。

---

## 第二轮（Round 2）：防撞车红队审查、数值核对与公式排版修正

1. **防撞车术语与边界全量扫描**：
   - 确认全文未出现“正交分流”“Orthogonal Split”“首次提出三跳/留一/交互分解/门控/Margin”“测试集结果”等禁用或越界表述；
   - 确认将 `SALC-v2` 的 $a_e$ / $1-a_e$ 权重分解统一表述为“3-Hop 拓扑锚定/非锚定质量划分”，并与 OCN（NeurIPS 2025）的跨阶 Gram-Schmidt 向量正交化作出清晰界定；
   - 确认敏感性章节严格只绘/表列 3 条连续曲线（`sub_hidden`, `init_bmax`, `margin_weight`），并将第 4 项严格作为 `Hard (0.25)` vs `Soft` 二值控制对照。
2. **引用与数值交叉核对**：
   - 脚本核验全部 16 个 `\label`、30 个 `\bibitem` 与 `references.bib` 100% 一一对应，无缺失引用或未引用文献；
   - 15 项关键核心数值抽样核对与原始 JSON 100% 吻合。
3. **日志清理与内容补全**：
   - 修复了 `main.log` 检出的 3 处长公式溢出（`Overfull \hbox`：`w_{\mathrm{bridge}}`、`4.48pt`；8 维描述符 `\bm{\phi}_q`、`119.18pt`；`RAVD-v2` 门控方程、`51.90pt`），改为 `aligned` 多行对齐；
   - 在表 3 表注中补齐 `ogbl-collab` 官方 `Bal-Best H50` 3 种子均值$\pm$标准差，在表 7 中消除 `90.0*` 简写并改为精确值 `90.05 / 89.94`。

---

## 第三轮（Round 3）：逐页 PNG 视觉检查与终稿定型

1. **逐页视觉渲染检查**（`pdftoppm -png -r 140` 逐页检查）：
   - 发现首页中文长标题在第 1 行与第 2 行间将“预测架构”拆分为“预 / 测架构”，遂在“双侧校验”后添加显式换行 `\\` 保持语义完整美观；
   - 发现第 667 行超参段落因长数学集合 `{0.00, 0.02, ...}` 存在 `15.98pt` 的轻微右边界溢出，加入 `\allowbreak` 彻底消除全部 `Overfull \hbox`；
   - 发现原第 20 页仅残留 2 条参考文献（`[29]`, `[30]`），将参考文献列表调整为 `\small` 并略微收紧 `\itemsep{2pt}`，使整篇论文紧凑收束于均衡的 19 页。
2. **最终验证**：重新执行两遍 `xelatex` 编译，确认 `PASS1=0, PASS2=0`，`main.log` 零 `Overfull \hbox`、零 `Error`、零未定义引用，并交付 `FIGURE_DRAWING_GUIDE_CN.md`。

---

## 第四轮（Round 4）：正式无版本号方法命名迁移（`VeriNCN`）与学术化精修

1. **全稿正式方法与模块命名去版本号**：
   - 经用户确认，主方法名由 `SAVC-v2` 全面更名为 **`VeriNCN`**（默认主模型写作 `VeriNCN`，硬锚定去偏变体写作 `VeriNCN-H`，数学符号下标同步更新为 $s_{\mathrm{VeriNCN}}$，彻底移除 `(Soft)/(Hard)` 后缀以与图 1 保持 100% 一致）；
   - 四大核心子模块统一去掉 `-v2` 后缀：`SALC-v2` $\to$ **`SALC`**、`TVD-v2` $\to$ **`TVD`**、`VETU-v2` $\to$ **`VETU`**、`RAVD-v2` $\to$ **`RAVD`**；
   - 第 6.4 节从头训练收敛对照中的前置原型名 `SAVC-v1` 替换为无版本号学术名 **`VeriNCN-Base`**，并更新图 2 占位路径为 `figures/fig2_verincn_architecture.pdf`。
2. **清除内部工程痕迹与修复章节交叉引用**：
   - 清理正文中 `SAVCv2Predictor`、`savc_v2_salc/tvd/vetu`、`savc_v2_no_anc_split`、`savc_v2_full`、`metrics_v2.py`、`DEEP_DIAGNOSTICS.json`、`scratch_e60`、`use_anc_split=False`、`源码固定常数` 及 `早期版本` 等实验代码痕迹；
   - 修复第 6.3 节中一处误指向 `4.2节对照设计` 的笔误，更正为 `5.2节对照设计`。
3. **同步配图手册与重新编译验证**：
   - 在 `FIGURE_DRAWING_GUIDE_CN.md` 中同步更新全部命名与全论文统一 SCI Q1 6 色 HEX 色盘；
   - 视觉检查发现清理冗余代码字段后原第 19 页末尾仅残留 3 条文献，遂将参考文献微调为 `\footnotesize` + `\itemsep{1pt}`，最终双遍 `xelatex` 编译通过（`PASS1=0, PASS2=0`，**18 页，`506,941` 字节**，零 `Overfull \hbox`、零 `Error`、零 `SAVC/-v1/-v2` 残留）。

---

## 第五轮（Round 5）：5 张 SCI Q1 纯矢量图全量嵌入与图文终稿合拢

1. **五张矢量 PDF 正式接入**：
   - 将 `figures/fig1_motivation_paradox.pdf`、`figures/fig2_verincn_architecture.pdf`、`figures/fig3_degradation_reversal.pdf`、`figures/fig4_scratch_convergence.pdf` 与 `figures/fig5_hyperparam_sensitivity.pdf` 正式通过 `\includegraphics` 嵌入 `main.tex`，移除全部 `\FigurePlaceholder` 占位框与 `（待插入矢量图）` 提示；
   - 补全正文第 1、6.1、6.4、6.5 节对 `图 1`、`图 3`、`图 4`、`图 5` 的显式 `\ref` 引导，并将第 6.4 节收敛曲线文字数值与 `fig4` 及表 3 的 100 轮宿主基准精确对齐。
2. **终稿编译与逐页视觉质检**：执行双遍 `xelatex` 编译，校验零报错、零 `Overfull \hbox` 并逐页核查图文混排效果。

---

## 第六轮（Round 6）：SCI Q1 P0 级证据链全面加固（P0-1 / P0-2 / P0-3）

1. **P0-1 新增正文第 6.3 节“前排假阳性度数膨胀与锚定去偏机制实证”（含表 6）**：
   - 从 `FORMAL_RESULTS_9DS.json` 完整提取 9 个基准数据集的 `Top-20 FP 平均最大度`、`Top-100 FP 平均最大度` 与冷启动真假样本双侧共鸣流范数比；
   - 定量证明原版 NCNC 在稠密/异配高风险图上将前排假阳性平均最大度显著推高，而 `VeriNCN` / `VeriNCN-H` 将其压低 24.7%–32.6%（`Actor` Top-100 降 39.4%，`collab` Top-100 降 36.4%）。
2. **P0-2 正文表 3–表 5 补充逐种子配对统计显著性检验与净胜率**：
   - 从远端归档提取全部 27 个数据集--种子原始 `summary.json` 永久备份至本地 `PER_SEED_STATS_9DS.json`；
   - 计算全部 9 图逐图双侧配对 $t$ 检验（$df=2$）及跨全 27 案例的总体配对 $t$ 与 Wilcoxon 符号秩检验（`VeriNCN` Pure 主指标实现 **24胜/2平/1负（96.3% 非劣效）**，均差 `+2.00±1.93 pp`，配对 $t$ $p=1.21\times 10^{-5}$、Wilcoxon $p=2.25\times 10^{-5}$；`VeriNCN-H` 实现 **22胜/3平/2负**，$p_t=4.30\times 10^{-5},\ p_W=6.33\times 10^{-5}$），并将显著性标记（$^{\dagger}, ^{*}, ^{**}$）与统计摘要嵌入表 3、表 4、表 5。
3. **P0-3 新增完整补充材料附录（Appendix A–D，囊括全部 981 次实验遗产）**：
   - **附录 A**：`算法 1`（`VeriNCN` 算子级前向推理与批内冷负例保护伪代码）+ `表 10`（四模块新增参数解析式与不同维度配置实测参数量）；
   - **附录 B（`表 11–13`）**：9 数据集 × 13 方法在 11 项扩展指标上的 351 次正式拟合完整明细；
   - **附录 C（`表 14`）**：三类训练制度（100 轮热启动、40 轮弱起点、零起点从头 60 轮）合计 198 次前置诊断拟合完整汇总；
   - **附录 D（`表 15–16`）**：432 次超参数敏感性网格明细与全 9 图逐图配对统计检验汇总表。
4. **版面收束与双遍校验**：同步微调参考文献行距消除附录前孤行，双遍 `xelatex` 编译零 `Overfull \hbox`、零缺字、零报错通过。


---

## 第七轮（Round 7）：P1-1 五大 2024–2025 外部强基线无泄漏全 9 图实测闭环与论文入稿（`test=False`）

1. **发现并修复官方 `OCN` 跨查询 `dim=0` 批次组成泄漏（`ocn_official_clean`）**：
   - 在初次 P1-1 运行后审计发现官方 `OCN`（NeurIPS 2025）`CNLinkPredictorOringin` 对公共邻居矩阵沿查询批次维 `dim=0` 求和并清零 `col_sum == 1` 的单次出现邻居列，在“纯正批次/纯负批次分离前向”设置下将批级节点共现密度泄漏给单边预测器（零训练随机初始化仅重排验证集即令 `Amazon-Computers` 单边分数改变高达 `0.1894`，虚高至 `Photo 96.84%` / `Computers 95.10%`）；
   - 新增严格无泄漏实现 `ocn_official_clean`（训练期混合正负查询批、验证期采用固定种子随机混洗混合分块评估包括 `1:20` 查询池 `q21`），在 V100 上以 5 路 LPT 并行完成全部 9 图 × 3 种子共 **27 次无泄漏实测**（`27/27 COMPLETED`, `failed_fits=0`，`1988.4s`），`OCN-Clean` 真实诱导性能回归正常水平（`Photo 73.42%`、`Computers 69.21%`、`CS 86.73%`、`collab 63.23%`、`Actor 14.30%`）。
2. **全量集成五大 2024–2025 外部强基线与 2024–2026 文献公开参考入稿**：
   - 合并完整无泄漏 5 基线实测矩阵（`PULL` AAAI'25、`HL-GNN` KDD'24、`MPLP+` NeurIPS'24、`OCN-Clean` NeurIPS'25、`IECNC` DSE'25，合计 `135/135` 次拟合，全部校验划分哈希 100% 一致与 `test=False`），全论文累计实验验证规模更新为 **1,116 次拟合**（`351 + 135 + 198 + 432`）；
   - 更新 `main.tex` 中英文摘要、第 1 节贡献、第 5.2 节基线说明、**表 3**（增补 2024–2026 文献公开测试参考与五大同划分实测基线，严格只加粗各列真正最高值，诚实保留 `MPLP+` 在 Photo 与 `IECNC` 在 Computers 的领先）、**表 4**（新增 `MPLP+`、`OCN-Clean`、`IECNC` 全 7 图多指标对照）、第 6.1–6.2 节与 **表 5**（异配图 13 方法全对比，突出 `IECNC` 与 `OCN-Clean` 在 `Actor` 上亦跌破一跳 `NCN` 而 `VeriNCN` 逆转至 `21.00%`）、第 6.3 节（`PULL` 假阳性度数膨胀反证）、第 6.5 节与 **表 8**（`VeriNCN` 相对 `IECNC` 快 `1.8×–2.5×`、相对 `HL-GNN` 省 64.8% `collab` 显存）、第 7.1 节（新增逐查询推理独立性与 `OCN` `dim=0` 批次泄漏方法论审计）、以及 **附录 E（表 17–18）**；
   - 同步纠正并完善 `references.bib` 与文末参考文献元数据（含 `AAAI 2026` 最新文献 `azizi2026llwlc`、`meena2026sagmm`）。
3. **编译与视觉验收**：调整表 6 `\resizebox` 至 `0.88\textwidth` 消除 `Float too large` 警告后，完成两遍 `xelatex` 编译（`PASS1=0 PASS2=0`，**31 页，`main.log` 零 `Error`、零 `Undefined`、零 `Overfull \hbox`、零 `Float too large`、零 `SAVC/-v1/-v2/正交分流` 残留**），并通过 `pdftoppm` 逐页视觉抽检表 3、表 4、表 5、表 6、表 8、第 7.1 节与附录 E（页 12、13、16、17、20、22、30、31）确认排版饱满无截断。


---

## 第八轮（Round 8）：P1-2 至 P1-6 全量补充实验入稿、全稿故事线审计与中文终稿定型（`test=False`）

1. **P1-2 至 P1-6 全量机制巩固数据集成（全论文累计 `2,047` 次无泄漏验证拟合）**：
   - 将全 9 图四组分层中间张量（`P1-4a`）升级至正文第 3.2 节 `表 1`（含大规模 `ogbl-collab` 全量无截断重放），定量印证四类退化/高风险图上的“枢纽膨胀 + 虚假共鸣双峰”；
   - 第 6.2 节扩充 `10/5 随机种子`大样本配对统计表（`表 6`）与 `ogbl-collab` 5 种子多指标对照（5 大主力非饱和图 `10/10` 全胜，$p_t \le 0.0001^{***}$）；
   - 第 6.3 节新增 `Amazon-Computers` 与 `Coauthor-CS` 受控边保留率（$r:20\%\to 100\%$）单图相变曲线（`P1-4b`、`表 8`、`图 6` 占位）；
   - 重构第 6.4 节消融矩阵（`表 9`、`表 10`）：补全剔除 $\bm{\phi}_q$ 的真 `Pure-MLP` 容量控制（退回 `NCNC`）、$\mu=0$ 纯 BCE 累加阶梯与 `SALC/TVD` 7 子项无泄漏留一消融；
   - 新增第 6.5 节跨编码器骨干（`GCN / GraphSAGE / GAT`）7 图对照（`P1-3`、`表 11`，`20 胜 1 平 0 负`）；
   - 新增第 6.6 节全 9 图学习参数分化与 `Amazon-Computers`/`Actor` 真实逐腿 Case Study（`P1-6a/6b`、`表 12`、`表 13`、`图 7` 占位，并如实报告 $\alpha_{\mathrm{hub}}/\kappa$ 零点 ReLU 死区与主要起效通路）；
   - 升级第 6.8 节敏感性矩阵（`表 15`）：新增 `Amazon-Computers` 与 `Coauthor-CS` $\mu=0$ 纯 BCE 剥离（保留 96.3% / 92.4% 增益）以及 7 图真连续 $\tau_{\mathrm{anc}}\in[0.05,5.00]$ 灵敏度曲线。
   - 更新 `references.bib` 与文末文献增补 `GraphSAGE`、`GAT`，并同步更新 `FIGURE_DRAWING_GUIDE_CN.md` 增补 `图 6` 与 `图 7` 绘图规范。


---

## 第九轮（Round 9）：红队故事线/数值全篇审计修复、中文终稿冻结与多代理协同英文可投稿版完成（2026-11-27）

1. **中文终稿红队审计与全面定型（`STORYLINE_AND_DATA_AUDIT_20261127.md`）**：
   - 修复表 15（`\label{tab:sensitivity}` Part b）`\mu=0.02` 列 `Deg-Match H20` 6 项数值并同步调整加粗标记；
   - 修复第 6.4 节 `Coauthor-CS` $\mu=0$ 阶梯跳变误标（`+1.62 pp` `VeriNCN` vs `+1.83 pp` `VeriNCN-H`）、第 6.2 节 `ogbl-collab` 标准差/方差表述与 `5/5` 全胜限定范围、以及第 1 节/第 6.7 节 `VeriNCN` 与 `VeriNCN-H` 效率数值对齐；
   - 修复公式 (11) `Overfull \hbox`、第 4.1/4.4 节交叉引用 `附录表\ref{tab:app_params}`、附录 D 注脚指向、表 12 `(-0.014--\,-0.001)` 连字符、`B_{\max}` 行宽与表 16 `\resizebox` 溢出；
   - 统一第 6.4/6.6/6.8/7.1 节关于 $\mathrm{ReLU}(\mathrm{softplus}(0)-\log 2)=0$ 零点死区的机制阐释；补齐 `pnas2025bias`、`innout2024calib`、`sinha2024sp4lp` 作者信息并移除未引用条目 `meena2026sagmm`；清理 `P1` / `\texttt{ext}` 内部代号。
   - **终稿冻结**：两遍 `xelatex` 编译 `PASS1=0, PASS2=0`（36 页，零 `Error`、零 `Undefined`、零 `Overfull \hbox`、零 `Float too large`），冻结为 `main_CN_FINAL_20261127.tex` 与 `main_CN_FINAL_20261127.pdf`。
2. **多代理逐句英译、红队润色审计与英文投稿工程（`E:/Z/SAVC_V2_PAPER_EN_20261127/`）**：
   - 通过 3 路并行 `en_paper_translator` 翻译、2 路并行 `en_polish_auditor` 审计并应用 23 处 IEEE TPAMI / NeurIPS 级句法精修（详见 `TRANSLATION_AND_POLISH_AUDIT_20261127.md`），输出分文件版（`main.tex` + `sections/*.tex`）与独立单文件投稿版（`main_EN_SUBMISSION_SINGLEFILE.tex`）。
   - 两遍 `pdflatex` 编译验证零报错、零未定义引用、零溢出（37 页，`751,597` 字节），全部 `.tex` 零中文与零非 ASCII 字符残留。
