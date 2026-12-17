# SAVC-NCN 实验协议：结构锚定与双侧共鸣校验的向量级神经共同邻居架构

日期：2026-11-24（Asia/Shanghai）
本地源码目录：`E:/我的资料库/Documents/Downloads/DCDLP-main/SAVC_NCN_20261124`（`E:/Z/SAVC_NCN_20261124` 为联接/镜像）
远端工作目录：`/home/zhoulihui/savc_ncn_20261124`
运行环境：`/home/zhoulihui/anaconda3/envs/mei_env/bin/python`（Tesla V100-PCIE-16GB）
评估边界：**严格仅使用 train/validation 划分（`test=False`）**；不访问 test 数据。

## 1. 核心科学假设与四个内部模块

针对原版 NCNC（`IncompleteCN1Predictor`）在 $\mathbb{R}^d$ 向量空间直接将 `xcn0 + xcn1 + xcn2` 盲加、忽略递归缺失腿的 3-hop 拓扑闭合与单侧大度 Hub 虚假累积的问题，直接在 `IncompleteCN1Predictor` 内部重构四个模块：

1. **SALC（Structurally-Anchored & Leave-One-Out Baseline-Debiased Leg Calibrator）**：
   - 在 `depth=0` 递归评估缺失腿 $(v_q, w)$ 时，提取其 3-hop 闭合计数 $c_{vw} = |N(v_q)\cap N(w)\setminus\{u_q\}|$ 及端点余弦相似度 $s^{\text{cos}}_{vw}$；
   - 扣除同查询同侧候选的留一均值基线（Leave-One-Out Propensity Debiasing），对无 3-hop 支撑（$c_{vw}=0$）的大度邻域施加抑制，并对单侧总虚拟质量施加软上限 $B_{\max}$。
2. **TVD（Tri-Stream Vector Decomposition in $\mathbb{R}^d$）**：
   - 废除 `xcn0 + xcn1 + xcn2` 单流盲加，解耦为已观测流 $Z_0$、加性补全流 $Z_{\text{add}} = Z_L + Z_R$、**双侧共鸣流** $Z_{\text{cons}} = \text{LN}(Z_L)\odot\text{LN}(Z_R)\cdot\tanh(m_L)\tanh(m_R)$ 与**单侧失衡冲突流** $Z_{\text{asym}} = |Z_L - Z_R|$。
3. **VETU（Virtual-Evidence Target Endpoint Updating）**：
   - 利用对侧证据 $(Z_0 + Z_R)$ 与 $(Z_0 + Z_L)$ 在目标边局部回写更新两端点表示 $\tilde{x}_u \odot \tilde{x}_v$，零初始化时严格退化为原版 $x_u \odot x_v$。
4. **RAVD（Regime-Aware Vector Decoder & Batch Top-K Cold Margin Objective）**：
   - 基于 8 维对称结构状态特征 $\phi_q$（冷启动标记、观测 CN、总虚拟质量、左右质量不对称度、几何平衡度、3-hop 锚定数、3-hop 锚定率、左右虚拟向量余弦对齐度）动态调制向量通道与结构残差；
   - `savc_margin` 进一步引入批内 Top-$K$ $CN=0$ 难负例 Margin 保全项，抑制侵入榜单前列的冷启动高度假阳性。

## 2. 八臂配对消融与对照设计

| 模式 (`mode`) | 启用模块 | 科学目的与排除的替代解释 |
|---|---|---|
| `vanilla` | 原版 `IncompleteCN1Predictor` | 同起点、同学习率日程、同批次负采样的配对主干基线 |
| `salc` | 仅模块 1 (SALC) | 单独检验 3-hop 拓扑锚定、留一基线去偏与质量上限对 $CN=0$ 假阳性的抑制 |
| `tvd` | 仅模块 2 (TVD) | 单独检验 $\mathbb{R}^d$ 空间双侧共鸣 $Z_L\odot Z_R$ 与单侧冲突 $|Z_L-Z_R|$ 解耦的增益 |
| `vetu` | 仅模块 3 (VETU) | 单独检验对侧虚拟证据驱动的端点局部回写 $\tilde{x}_u\odot\tilde{x}_v$ 的增益 |
| `savc_full` | 模块 1+2+3+4 (BCE 训练) | 检验完整 SAVC-NCN 内部向量架构的协同效果 |
| `savc_margin` | 模块 1+2+3+4 + 批内 $CN=0$ Top-K Margin | 检验完整架构配合前排难负例保全目标在 H20/MRR/pAUC@1%/H100 上的提升 |
| `ctrl_mlp` | 同参数量无解耦向量 MLP 控制 | **容量控制**：输入仅为未解耦的 $(Z_0+Z_L+Z_R)$，排除“仅靠增加参数量涨点” |
| `ctrl_shuffled` | 跨查询置乱右侧向量 $Z_R$ 的完整模型 | **结构对应控制**：破坏 $(u,v)$ 左右两侧虚拟见证的真实配对，检验双侧共鸣的因果必要性 |

## 3. 实验阶段与保存的中间量

- **Phase 0**：单元测试（零初始化精确回放 $<10^{-6}$、无向交换严格对称 $<10^{-5}$、全模块梯度非零检验）+ 共享宿主准备（`B0_e100` 与 `B0_e40`，3 图 × 3 seeds = 18 个共享锚点）。
- **Phase 1 (`e100_warm`)**：充分收敛的 100-epoch 强宿主热启动 + 25 轮联合微调（3 图 × 3 seeds × 8 模式 = 72 fits）。
- **Phase 2 (`e40_warm`)**：与 CSPI-Exact 同起点的 40-epoch B0 宿主热启动 + 25 轮联合微调（3 图 × 3 seeds × 8 模式 = 72 fits）。
- **Phase 3 (`scratch_e60`)**：从头端到端 60 轮快速收敛对比（3 图 × 3 seeds × 4 模式 = 36 fits）。
- **每个 Run 持久化的中间值**：
  - `best_h100_intermediates.npz`、`best_front_intermediates.npz`、`last_intermediates.npz`：保存逐查询预测分数、step-0 初始分数、观测 CN、端点度、左右校准虚拟质量 (`mass_L, mass_R`)、左右候选数 (`cnt_L, cnt_R`)、左右 3-hop 锚定候选数 (`anc_L, anc_R`)、各向量流范数 (`norm_Z0, norm_Zadd, norm_Zcons, norm_Zasym`)、左右虚拟向量余弦 (`cos_LR`)、端点回写幅度 (`wb_norm`) 及通道门控激活 (`gate_add, gate_cons, gate_asym, s_regime`)。
