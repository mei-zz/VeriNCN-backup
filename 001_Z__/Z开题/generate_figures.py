# -*- coding: utf-8 -*-
"""Generate 7 high-resolution academic figures and extract university logo."""

import os
import zipfile
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

# Global font and style settings
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["mathtext.fontset"] = "stix"

OUT_DIR = r"E:\Z\Z开题\figures"
SRC_DOCX = r"E:\我的资料库\Documents\Downloads\基于时序路径信息的未见关系链路预测方法研究3.docx"

# Academic color palette
NAVY = "#1B365D"
BLUE = "#2B6CB0"
LIGHT_BLUE = "#EBF4FF"
TEAL = "#2C7A7B"
LIGHT_TEAL = "#E6FFFA"
AMBER = "#D97706"
LIGHT_AMBER = "#FEF3C7"
RED = "#C53030"
LIGHT_RED = "#FFF5F5"
SLATE = "#4A5568"
LIGHT_GRAY = "#F7FAFC"
BORDER_GRAY = "#CBD5E0"
GREEN = "#2F855A"
LIGHT_GREEN = "#F0FFF4"


def extract_logo():
    os.makedirs(OUT_DIR, exist_ok=True)
    with zipfile.ZipFile(SRC_DOCX, "r") as z:
        data = z.read("word/media/image1.jpeg")
    logo_path = os.path.join(OUT_DIR, "logo.jpeg")
    with open(logo_path, "wb") as f:
        f.write(data)
    print("Extracted logo:", logo_path)


def draw_box(ax, x, y, w, h, text, fc=LIGHT_BLUE, ec=BLUE, lw=1.4,
             fontsize=10, text_color="#1A202C", bold=False, radius=0.015,
             ha="center", va="center", zorder=3):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.008,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=zorder
    )
    ax.add_patch(box)
    weight = "bold" if bold else "normal"
    tx = x + w / 2 if ha == "center" else x + 0.015
    ty = y + h / 2
    ax.text(tx, ty, text, ha=ha, va=va, fontsize=fontsize,
            color=text_color, fontweight=weight, zorder=zorder + 1,
            linespacing=1.32)
    return box


def draw_arrow(ax, p1, p2, color=SLATE, lw=1.5, style="-|>", rad=0.0,
               ls="-", zorder=2, mutation_scale=13):
    arr = FancyArrowPatch(
        p1, p2,
        arrowstyle=style,
        mutation_scale=mutation_scale,
        color=color,
        linewidth=lw,
        linestyle=ls,
        connectionstyle=f"arc3,rad={rad}",
        zorder=zorder
    )
    ax.add_patch(arr)
    return arr


def fig1_task_evolution():
    fig, ax = plt.subplots(figsize=(10.5, 4.6), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Background zones: history (left) vs future (right)
    ax.add_patch(patches.Rectangle((0.02, 0.14), 0.68, 0.78, facecolor="#F8FAFC",
                                   edgecolor=BORDER_GRAY, lw=1.0, zorder=0))
    ax.add_patch(patches.Rectangle((0.72, 0.14), 0.26, 0.78, facecolor="#FFF5F5",
                                   edgecolor="#FEB2B2", lw=1.0, zorder=0))

    # Vertical prediction cutoff line t
    ax.plot([0.71, 0.71], [0.10, 0.93], color=RED, lw=2.2, ls="--", zorder=4)
    ax.text(0.71, 0.945, "预测时刻 t（严格因果边界）", ha="center", va="bottom",
            fontsize=11, fontweight="bold", color=RED)

    ax.text(0.36, 0.888, "严格可见历史事件流 $\\mathcal{H}_t = \\{e_i=(u_i,v_i,\\tau_i)\\mid \\tau_i < t\\}$",
            ha="center", va="center", fontsize=11, fontweight="bold", color=NAVY)
    ax.text(0.85, 0.875, "未来待预测区 ($\\tau \\geq t$)\n禁止读取未来边/标签",
            ha="center", va="center", fontsize=10, fontweight="bold", color=RED)

    # Row 1: Repeated relation
    draw_box(ax, 0.04, 0.67, 0.19, 0.15, "重复关系组 $\\mathcal{Q}_{\\mathrm{rep}}$\n$c_{uv}(t) > 0$",
             fc="#EDF2F7", ec=SLATE, fontsize=9.8, bold=True)
    # Graph illustration for Row 1
    for cx, lbl in [(0.31, "u"), (0.45, "v")]:
        c = patches.Circle((cx, 0.745), 0.028, fc="white", ec=SLATE, lw=1.6, zorder=4)
        ax.add_patch(c)
        ax.text(cx, 0.745, lbl, ha="center", va="center", fontsize=10, fontweight="bold", zorder=5)
    draw_arrow(ax, (0.34, 0.755), (0.42, 0.755), color=SLATE, lw=1.8)
    draw_arrow(ax, (0.34, 0.735), (0.42, 0.735), color=SLATE, lw=1.3, rad=-0.2)
    ax.text(0.38, 0.79, "$\\tau=1,3$ 已有直接交互", ha="center", va="bottom", fontsize=8.8, color=SLATE)
    ax.text(0.585, 0.745, "易被历史频次/记忆\n回放直接捕获", ha="center", va="center", fontsize=9.2, color=SLATE)
    draw_box(ax, 0.75, 0.68, 0.20, 0.13, "未来重复交互 $(u,v,t)$\n记忆模块即可命中",
             fc="#EDF2F7", ec=SLATE, fontsize=9.2)

    # Row 2: Unseen relation (core focus)
    ax.add_patch(patches.Rectangle((0.03, 0.39), 0.66, 0.23, facecolor=LIGHT_BLUE,
                                   edgecolor=BLUE, lw=1.6, zorder=1))
    draw_box(ax, 0.04, 0.43, 0.19, 0.15, "未见关系组 $\\mathcal{Q}_{\\mathrm{unseen}}$\n$c_{uv}(t)=0$ 且均已出现\n【本课题核心任务】",
             fc="#BEE3F8", ec=NAVY, lw=1.6, fontsize=9.5, text_color=NAVY, bold=True)

    # 3-hop causal temporal path u -> a -> b -> v
    pts = [(0.28, 0.49), (0.38, 0.55), (0.49, 0.55), (0.59, 0.49)]
    lbls = ["u", "a", "b", "v"]
    for (cx, cy), lbl in zip(pts, lbls):
        fc_n = NAVY if lbl in ("u", "v") else "white"
        tc_n = "white" if lbl in ("u", "v") else BLUE
        c = patches.Circle((cx, cy), 0.026, fc=fc_n, ec=NAVY, lw=1.6, zorder=4)
        ax.add_patch(c)
        ax.text(cx, cy, lbl, ha="center", va="center", fontsize=9.8, fontweight="bold", color=tc_n, zorder=5)

    draw_arrow(ax, (0.304, 0.505), (0.356, 0.538), color=BLUE, lw=1.8)
    draw_arrow(ax, (0.408, 0.55), (0.462, 0.55), color=BLUE, lw=1.8)
    draw_arrow(ax, (0.514, 0.538), (0.566, 0.505), color=BLUE, lw=1.8)
    ax.text(0.315, 0.548, "$\\tau_1=1$", fontsize=8.5, color=NAVY, fontweight="bold")
    ax.text(0.435, 0.573, "$\\tau_2=2$", ha="center", fontsize=8.5, color=NAVY, fontweight="bold")
    ax.text(0.55, 0.548, "$\\tau_3=3$", fontsize=8.5, color=NAVY, fontweight="bold")
    draw_arrow(ax, (0.308, 0.482), (0.562, 0.482), color=RED, lw=1.4, ls="--", style="-|>")
    ax.text(0.435, 0.448, "无直接历史边 ($c_{uv}(t)=0$)；依赖 $\\tau_1<\\tau_2<\\tau_3$ 时序传导",
            ha="center", va="center", fontsize=8.6, color=NAVY)
    draw_box(ax, 0.75, 0.43, 0.20, 0.15, "首次直接连边 $(u,v,t)$\n需由时序有序短路径\n与证据门控联合推断",
             fc=LIGHT_AMBER, ec=AMBER, lw=1.5, fontsize=9.2, text_color="#744210", bold=True)

    # Row 3: Inductive new node
    draw_box(ax, 0.04, 0.17, 0.19, 0.15, "新节点关系组 $\\mathcal{Q}_{\\mathrm{new}}$\n$u$ 或 $v$ 未在 $\\mathcal{H}_t$ 出现",
             fc=LIGHT_TEAL, ec=TEAL, fontsize=9.5, bold=True)
    c1 = patches.Circle((0.31, 0.245), 0.026, fc="white", ec=TEAL, lw=1.5, zorder=4)
    c2 = patches.Circle((0.46, 0.245), 0.026, fc="#E6FFFA", ec=TEAL, lw=1.5, ls="--", zorder=4)
    ax.add_patch(c1); ax.add_patch(c2)
    ax.text(0.31, 0.245, "u", ha="center", va="center", fontsize=9.8, fontweight="bold", color=TEAL, zorder=5)
    ax.text(0.46, 0.245, "v*", ha="center", va="center", fontsize=9.5, fontweight="bold", color=TEAL, zorder=5)
    ax.text(0.385, 0.245, "···", ha="center", va="center", fontsize=13, color=TEAL, fontweight="bold")
    ax.text(0.585, 0.245, "冷启动新节点归纳泛化\n单独分组统计不混淆", ha="center", va="center", fontsize=9.0, color=TEAL)
    draw_box(ax, 0.75, 0.18, 0.20, 0.13, "新节点接入预测\n独立归类报告指标",
             fc=LIGHT_TEAL, ec=TEAL, fontsize=9.2)

    # Bottom timeline arrow
    draw_arrow(ax, (0.04, 0.07), (0.96, 0.07), color=NAVY, lw=2.0, mutation_scale=15)
    ax.text(0.36, 0.032, "时间演化轴 $\\tau < t$（可用历史窗口）", ha="center", fontsize=9.8, color=NAVY, fontweight="bold")
    ax.text(0.84, 0.032, "未来评测窗 $\\tau \\geq t$", ha="center", fontsize=9.8, color=RED, fontweight="bold")

    plt.tight_layout(pad=0.3)
    plt.savefig(os.path.join(OUT_DIR, "fig1_task_evolution.png"), dpi=300)
    plt.close()


def fig2_literature_map():
    fig, ax = plt.subplots(figsize=(10.5, 4.9), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.04)
    ax.axis("off")

    # Timeline backbone
    draw_arrow(ax, (0.04, 0.84), (0.96, 0.84), color=NAVY, lw=2.2, mutation_scale=16)
    ax.text(0.50, 0.985, "连续时间时序图链路预测技术演进脉络与本课题研究定位",
            ha="center", va="center", fontsize=12, fontweight="bold", color=NAVY)

    cols = [
        (0.03, "第一阶段：离散快照与\n早期连续记忆建模", "2018–2021",
         "• EvolveGCN / DySAT\n• JODIE / DyRep / TGAT\n• TGN / APAN",
         "局限：离散化损失时序精度；\n节点独立记忆难以捕捉未见\n节点对间的间接结构耦合",
         "#EDF2F7", SLATE),
        (0.27, "第二阶段：轻量化序列与\n标准基准重构", "2022–2025",
         "• GraphMixer / DyGFormer\n• FreeDyG (频域交互)\n• EdgeBank / TGB / TGB-Seq",
         "局限：TGB-Seq 揭示去重后\n模型泛化受限；缺乏对多跳\n事件先后次序的隔离建模",
         LIGHT_BLUE, BLUE),
        (0.51, "第三阶段：结构接近性与\n时间游走路径建模", "2021–2026",
         "• CAW / PINT (因果/计数)\n• TPNet (游走矩阵投影)\n• EAGLE / Time-PPR",
         "局限：路径拓扑、频次与时间\n顺序混杂编码；难以在强 PPR\n基线之上归因纯顺序增量",
         LIGHT_TEAL, TEAL),
        (0.75, "第四阶段：候选感知匹配\n与异质动态建模", "2024–2026",
         "• CRAFT (交叉注意力匹配)\n• TAMI (对数时间+边历史)\n• MambaTG / Link-MoE",
         "局限：侧重源历史-目标对齐；\n未针对未见关系路径证据稀疏\n度差异设计自适应安全回退",
         LIGHT_AMBER, AMBER),
    ]

    for x, title, yr, rep, lim, fc, ec in cols:
        ax.scatter([x + 0.11], [0.84], s=85, color=ec, zorder=5)
        ax.text(x + 0.11, 0.87, yr, ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=ec)
        draw_box(ax, x, 0.64, 0.22, 0.16, title, fc=fc, ec=ec, lw=1.5, fontsize=9.5, bold=True, text_color=NAVY)
        draw_box(ax, x, 0.42, 0.22, 0.19, rep, fc="white", ec=ec, lw=1.1, fontsize=8.8, ha="left", text_color="#2D3748")
        draw_box(ax, x, 0.23, 0.22, 0.16, lim, fc="#FFF5F5", ec="#FC8181", lw=1.0, fontsize=8.3, ha="left", text_color="#742A2A")

    # Bottom highlight bar for our thesis
    draw_box(ax, 0.03, 0.03, 0.94, 0.15,
             "本课题研究切入点（面向已出现节点间未见关系）：\n"
             "① 结构与新近度双路隔离（有序/无序同实例对齐）   "
             "② 冻结 CRAFT + 时间衰减 PPR 对齐下的纯顺序残差增量学习   "
             "③ 递增实例比例单调门控与零证据安全回退",
             fc="#EBF8FF", ec=NAVY, lw=2.0, fontsize=9.5, text_color=NAVY, bold=True)

    for x in [0.14, 0.38, 0.62, 0.86]:
        draw_arrow(ax, (x, 0.23), (x, 0.185), color=NAVY, lw=1.4)

    plt.tight_layout(pad=0.3)
    plt.savefig(os.path.join(OUT_DIR, "fig2_literature_map.png"), dpi=300)
    plt.close()


def fig3_research_framework():
    fig, ax = plt.subplots(figsize=(10.5, 4.9), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    draw_box(ax, 0.18, 0.86, 0.64, 0.10, "课题总目标：基于时序路径信息的未见关系链路预测方法研究",
             fc=NAVY, ec=NAVY, fontsize=11.5, text_color="white", bold=True)

    # Row labels on left
    row_labels = [
        (0.64, 0.16, "科学问题\n与挑战", "#EDF2F7", SLATE),
        (0.42, 0.16, "核心技术\n机制设计", LIGHT_TEAL, TEAL),
        (0.16, 0.20, "研究内容\n与验证目标", LIGHT_BLUE, BLUE),
    ]
    for y, h, lbl, fc, ec in row_labels:
        draw_box(ax, 0.02, y, 0.12, h, lbl, fc=fc, ec=ec, lw=1.4, fontsize=9.8, bold=True, text_color=NAVY)

    pillars = [
        (0.17,
         "挑战一：直接历史缺失与混杂效应\n未见节点对无历史边；路径存在性、\n新近度与事件顺序相互耦合",
         "4.1 候选相关时间有序路径表示\n• 统一预算 ($K_1, K_p, L, J$) 检索\n• 共同特征 $\\mathbf{a}$ 与顺序特征 $\\mathbf{h}$ 解耦\n• 同实例有序/无序双路两级池化",
         "目标 1：构建严格防泄漏、支持并列\n判定且隔离结构/新近度的双路表征\n（支撑对比对照实验一、二）"),
        (0.45,
         "挑战二：强基线之上的纯顺序归因\nCRAFT 与时间衰减 PPR 已具强表现，\n直接联合训练易掩盖纯顺序贡献",
         "4.2 结构对齐时间顺序增量学习\n• 冻结候选感知基础评分器 $s_0$\n• 融合 Time-PPR 与度的控制向量 $\\mathbf{b}$\n• 参数共享 $F_\\theta$ 双路差值提取残差 $r$",
         "目标 2：精准剥离并优化顺序残差，\n显著提升结构及基础分相近难分样本\n排序精度（MRR / Hits@K）"),
        (0.73,
         "挑战三：路径证据覆盖率分布不均\n稀疏或无序历史中若施加固定修正，\n易引入预测噪声导致性能退化",
         "4.3 证据可靠性驱动条件性预测\n• 量化严格递增实例覆盖比例 $\\rho$\n• 非负斜率单调门控 $g(\\rho)$ 学习\n• $N_+=0$ 时二值掩码 $m$ 自动安全回退",
         "目标 3：实现高证据精准增益与零证\n据稳健回退，界定不同稀疏度与时间\n窗口下的有效边界"),
    ]

    for x, c_txt, m_txt, t_txt in pillars:
        draw_arrow(ax, (0.50, 0.86), (x + 0.125, 0.805), color=NAVY, lw=1.4)
        draw_box(ax, x, 0.64, 0.25, 0.16, c_txt, fc=LIGHT_AMBER, ec=AMBER, lw=1.3, fontsize=8.7, text_color="#744210")
        draw_arrow(ax, (x + 0.125, 0.64), (x + 0.125, 0.585), color=TEAL, lw=1.6)
        draw_box(ax, x, 0.42, 0.25, 0.16, m_txt, fc=LIGHT_TEAL, ec=TEAL, lw=1.5, fontsize=8.7, text_color=NAVY, bold=True)
        draw_arrow(ax, (x + 0.125, 0.42), (x + 0.125, 0.365), color=BLUE, lw=1.6)
        draw_box(ax, x, 0.16, 0.25, 0.20, t_txt, fc=LIGHT_BLUE, ec=BLUE, lw=1.4, fontsize=8.6, text_color="#1A202C")

    draw_box(ax, 0.17, 0.03, 0.81, 0.08,
             "统一评测闭环：TGB-Seq (GoogleLocal) + Wikipedia 严格按 c_uv(t) 分组评测  |  同容量对照消融  |  多随机种子与计算开销验证",
             fc="#EDF2F7", ec=NAVY, lw=1.3, fontsize=9.3, text_color=NAVY, bold=True)
    for x in [0.295, 0.575, 0.855]:
        draw_arrow(ax, (x, 0.16), (x, 0.115), color=NAVY, lw=1.3)

    plt.tight_layout(pad=0.3)
    plt.savefig(os.path.join(OUT_DIR, "fig3_research_framework.png"), dpi=300)
    plt.close()


def fig4_system_architecture():
    fig, ax = plt.subplots(figsize=(10.5, 5.2), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Top input bar
    draw_box(ax, 0.03, 0.84, 0.38, 0.12,
             "流式输入：历史事件流 $\\mathcal{H}_t\\;(\\tau_i < t)$\n与待预测候选查询 $(u, v, t)$",
             fc=NAVY, ec=NAVY, fontsize=9.8, text_color="white", bold=True)
    draw_box(ax, 0.46, 0.84, 0.51, 0.12,
             "严格防泄漏时间批协议：先完成当前时间批次全部查询打分排序，\n再将本批次已观测真实交互写入时序邻接索引与衰减 PPR 状态",
             fc=LIGHT_AMBER, ec=AMBER, lw=1.4, fontsize=9.0, text_color="#744210", bold=True)
    draw_arrow(ax, (0.41, 0.90), (0.455, 0.90), color=AMBER, lw=1.5, ls="--")

    # Branch 1 (Left): Base scorer
    draw_box(ax, 0.03, 0.55, 0.26, 0.21,
             "支路 A：冻结候选感知基础模型\n（如 CRAFT / 其他基线 logits）\n\n仅依赖历史交互序列，参数冻结\n输出基础匹配分数 $s_0(u,v,t)$",
             fc="#EDF2F7", ec=SLATE, lw=1.4, fontsize=8.8)

    # Branch 2 (Center): Path retrieval & dual features
    draw_box(ax, 0.34, 0.55, 0.34, 0.21,
             "支路 B：短路径检索与共享实例采样\n• 两跳 / 三跳简单路径（预算 $K_1, K_p$）\n• 每跳最近 $L$ 次交互采样 $\\leq J$ 实例\n• 构造共同特征 $\\mathbf{a}$ 与顺序特征 $\\mathbf{h}$\n输出等维对齐向量 $\\mathbf{z}_{\\mathrm{ord}},\\;\\mathbf{z}_{\\mathrm{unord}}$",
             fc=LIGHT_BLUE, ec=BLUE, lw=1.5, fontsize=8.7, text_color=NAVY)

    # Branch 3 (Right): Structural control & Gating
    draw_box(ax, 0.72, 0.66, 0.25, 0.10,
             "结构控制向量 $\\mathbf{b}_{uv}(t)$\n时间衰减 PPR、节点度、路径数",
             fc=LIGHT_TEAL, ec=TEAL, lw=1.4, fontsize=8.7, text_color=NAVY)
    draw_box(ax, 0.72, 0.51, 0.25, 0.12,
             "路径证据可靠性统计\n$N_+ = \\sum I(\\mathbf{e}),\\;\\;\\rho = N_+ / |\\mathcal{E}|$\n覆盖比例与零证据标识",
             fc=LIGHT_TEAL, ec=TEAL, lw=1.4, fontsize=8.7, text_color=NAVY)

    # Arrows from input
    draw_arrow(ax, (0.16, 0.84), (0.16, 0.765), color=SLATE, lw=1.6)
    draw_arrow(ax, (0.33, 0.84), (0.51, 0.765), color=BLUE, lw=1.6)
    draw_arrow(ax, (0.41, 0.84), (0.84, 0.765), color=TEAL, lw=1.5)
    draw_arrow(ax, (0.68, 0.61), (0.715, 0.57), color=TEAL, lw=1.5)

    # Middle layer: Shared MLP & Monotonic gate
    draw_box(ax, 0.34, 0.27, 0.34, 0.20,
             "参数共享顺序残差评分器 $F_\\theta$\n• 上支输入：$[\\mathbf{z}_{\\mathrm{ord}}, \\mathbf{b}] \\rightarrow F_\\theta([\\mathbf{z}_{\\mathrm{ord}}, \\mathbf{b}])$\n• 下支输入：$[\\mathbf{z}_{\\mathrm{unord}}, \\mathbf{b}] \\rightarrow F_\\theta([\\mathbf{z}_{\\mathrm{unord}}, \\mathbf{b}])$\n输出纯顺序残差 $r = F_\\theta^{\\mathrm{ord}} - F_\\theta^{\\mathrm{unord}}$",
             fc="#EBF8FF", ec=NAVY, lw=1.6, fontsize=8.7, text_color=NAVY, bold=True)

    draw_box(ax, 0.72, 0.27, 0.25, 0.18,
             "单调门控与零证据掩码\n• 掩码 $m = \\mathbb{I}[N_+ > 0]$\n• 门控 $g = \\sigma(w\\rho + c),\\;w\\geq 0$\n（$N_+=0$ 时强制 $m\\cdot g = 0$）",
             fc=LIGHT_GREEN, ec=GREEN, lw=1.5, fontsize=8.7, text_color="#22543D", bold=True)

    draw_arrow(ax, (0.51, 0.55), (0.51, 0.475), color=BLUE, lw=1.6)
    draw_arrow(ax, (0.845, 0.66), (0.685, 0.41), color=TEAL, lw=1.4, ls="--")
    draw_arrow(ax, (0.845, 0.51), (0.845, 0.455), color=GREEN, lw=1.6)

    # Bottom fusion & loss
    draw_box(ax, 0.03, 0.04, 0.56, 0.15,
             "条件增量融合与排序输出：\n$s(u, v, t) = s_0(u, v, t) + m_{uv}(t) \\cdot g_{uv}(t) \\cdot r_{uv}(t)$\n当无连通路径或无严格递增实例时严格退回基础分 $s_0$",
             fc=NAVY, ec=NAVY, lw=1.6, fontsize=9.6, text_color="white", bold=True)

    draw_box(ax, 0.63, 0.04, 0.34, 0.15,
             "成对排序优化（训练期仅更新 $\\theta, w, c$）：\n$\\mathcal{L} = -\\frac{1}{B}\\sum \\log\\sigma(s_{\\mathrm{pos}} - s_{\\mathrm{neg}}) + \\eta\\|\\theta\\|_2^2$\n评测输出：MRR、Hits@1/10、难分集诊断",
             fc=LIGHT_BLUE, ec=BLUE, lw=1.5, fontsize=8.7, text_color=NAVY)

    draw_arrow(ax, (0.16, 0.55), (0.16, 0.195), color=SLATE, lw=1.7)
    draw_arrow(ax, (0.51, 0.27), (0.43, 0.195), color=NAVY, lw=1.7)
    draw_arrow(ax, (0.845, 0.27), (0.59, 0.195), color=GREEN, lw=1.7)
    draw_arrow(ax, (0.59, 0.115), (0.625, 0.115), color=BLUE, lw=1.6)

    plt.tight_layout(pad=0.3)
    plt.savefig(os.path.join(OUT_DIR, "fig4_system_architecture.png"), dpi=300)
    plt.close()


def fig5_path_retrieval_example():
    fig, ax = plt.subplots(figsize=(10.5, 5.2), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Top panel: Retrieval rules
    ax.add_patch(patches.Rectangle((0.02, 0.55), 0.96, 0.42, facecolor="#F8FAFC",
                                   edgecolor=BORDER_GRAY, lw=1.2, zorder=0))
    ax.text(0.50, 0.94, "（a）多图类型适配的局部短路径与统一预算事件实例检索策略（预测时刻 t = 5）",
            ha="center", va="center", fontsize=10.5, fontweight="bold", color=NAVY)

    # Left top: Directed vs Bipartite
    draw_box(ax, 0.04, 0.58, 0.43, 0.32, "", fc="white", ec=BLUE, lw=1.3)
    ax.text(0.255, 0.87, "普通有向图（2跳/3跳）与二部交互图（3跳交替）",
            ha="center", va="center", fontsize=9.2, fontweight="bold", color=NAVY)
    # 2-hop diagram
    p2 = [(0.09, 0.77), (0.20, 0.81), (0.31, 0.77)]
    for (cx, cy), lb in zip(p2, ["u", "a", "v"]):
        ax.add_patch(patches.Circle((cx, cy), 0.02, fc=LIGHT_BLUE, ec=BLUE, lw=1.3, zorder=6))
        ax.text(cx, cy, lb, ha="center", va="center", fontsize=8.8, fontweight="bold", zorder=7)
    draw_arrow(ax, (0.11, 0.777), (0.18, 0.803), color=BLUE, lw=1.6, zorder=5)
    draw_arrow(ax, (0.22, 0.803), (0.29, 0.777), color=BLUE, lw=1.6, zorder=5)
    ax.text(0.39, 0.78, "有向 2 跳\n$u\\rightarrow a\\rightarrow v$", ha="center", va="center", fontsize=8.3, color=SLATE, zorder=6)

    # 3-hop bipartite diagram
    p3 = [(0.08, 0.64), (0.17, 0.67), (0.26, 0.64), (0.35, 0.67)]
    for idx, ((cx, cy), lb) in enumerate(zip(p3, ["u", "$i_1$", "$u_1$", "v"])):
        is_user = (idx % 2 == 0)
        fc_n = LIGHT_BLUE if is_user else LIGHT_AMBER
        ec_n = BLUE if is_user else AMBER
        ax.add_patch(patches.Circle((cx, cy), 0.02, fc=fc_n, ec=ec_n, lw=1.3, zorder=6))
        ax.text(cx, cy, lb, ha="center", va="center", fontsize=8.5, fontweight="bold", zorder=7)
    draw_arrow(ax, (0.10, 0.647), (0.15, 0.664), color=TEAL, lw=1.6, zorder=5)
    draw_arrow(ax, (0.19, 0.664), (0.24, 0.647), color=TEAL, lw=1.6, zorder=5)
    draw_arrow(ax, (0.28, 0.647), (0.33, 0.664), color=TEAL, lw=1.6, zorder=5)
    ax.text(0.415, 0.65, "二部图 3 跳\n异类交替", ha="center", va="center", fontsize=8.3, color=TEAL, zorder=6)

    # Right top: Budget funnel
    draw_box(ax, 0.50, 0.58, 0.46, 0.32,
             "确定性预算筛选流水线（在递增判定之前完成）：\n"
             "1. 源/目标各自检索最近 $K_1=32$ 个互异历史邻居\n"
             "2. 构建简单路径并按（跳数↑, 最大时间戳↓, 节点ID↑）保留 $\\leq K_p=64$ 条\n"
             "3. 每跳取最近 $L=3$ 次交互做笛卡尔积（至多 $L^3=27$ 组合）\n"
             "4. 按（最大时间戳↓, 时间戳和↓, 事件ID↑）保留 $\\leq J=8$ 实例\n"
             "5. 有序/无序两路共享完全相同的实例集合 $\\mathcal{E}_{uv}(t)$",
             fc="white", ec=TEAL, lw=1.3, fontsize=8.5, ha="left", text_color="#1A202C")

    # Bottom panel: Ordered vs Unordered concrete example
    ax.add_patch(patches.Rectangle((0.02, 0.03), 0.96, 0.48, facecolor="#FFFFFF",
                                   edgecolor=BORDER_GRAY, lw=1.2, zorder=0))
    ax.text(0.50, 0.48, "（b）结构与时间戳多重集完全对齐下的有序/无序双路特征数值对比示例（t = 5）",
            ha="center", va="center", fontsize=10.5, fontweight="bold", color=NAVY)

    # Left bottom: Path A (Ordered)
    draw_box(ax, 0.04, 0.06, 0.44, 0.38, "", fc=LIGHT_BLUE, ec=BLUE, lw=1.5)
    ax.text(0.26, 0.405, "候选路径 A：严格时间递增 ($\\tau_1=1 < \\tau_2=2 < \\tau_3=3 < 5$)",
            ha="center", va="center", fontsize=9.0, fontweight="bold", color=NAVY, zorder=6)
    pa = [(0.09, 0.31), (0.20, 0.34), (0.32, 0.34), (0.43, 0.31)]
    for (cx, cy), lb in zip(pa, ["u", "a", "b", "v"]):
        ax.add_patch(patches.Circle((cx, cy), 0.021, fc=NAVY if lb in ("u","v") else "white",
                                    ec=NAVY, lw=1.4, zorder=6))
        ax.text(cx, cy, lb, ha="center", va="center", fontsize=8.8, fontweight="bold",
                color="white" if lb in ("u","v") else NAVY, zorder=7)
    draw_arrow(ax, (0.112, 0.318), (0.178, 0.335), color=BLUE, lw=1.8, zorder=5)
    draw_arrow(ax, (0.222, 0.34), (0.298, 0.34), color=BLUE, lw=1.8, zorder=5)
    draw_arrow(ax, (0.342, 0.335), (0.408, 0.318), color=BLUE, lw=1.8, zorder=5)
    ax.text(0.14, 0.352, "$\\tau_1=1$", fontsize=8.3, color=NAVY, fontweight="bold", zorder=6)
    ax.text(0.26, 0.362, "$\\tau_2=2$", ha="center", fontsize=8.3, color=NAVY, fontweight="bold", zorder=6)
    ax.text(0.37, 0.352, "$\\tau_3=3$", fontsize=8.3, color=NAVY, fontweight="bold", zorder=6)

    draw_box(ax, 0.06, 0.08, 0.40, 0.18,
             "• 共同特征 $\\mathbf{a}$：跳数 $k=3$，新近度 $(t-\\tau_{\\max}=2,\\;t-\\tau_{\\min}=4,\\;\\overline{t-\\tau}=3)$\n"
             "• 顺序特征 $\\mathbf{h}_A$：逐跳新近度 $(4, 3, 2)$，相邻间隔 $(+1, +1)$，指示 $I_A = 1$\n"
             "• 双路表示：$\\mathbf{x}_{\\mathrm{ord}}=[\\mathbf{a};\\,\\mathbf{h}_A]$，$\\mathbf{x}_{\\mathrm{unord}}=[\\mathbf{a};\\,\\mathbf{0}]$",
             fc="white", ec=BLUE, lw=1.0, fontsize=8.1, ha="left", text_color="#1A202C", zorder=6)

    # Right bottom: Path B (Unordered)
    draw_box(ax, 0.52, 0.06, 0.44, 0.38, "", fc=LIGHT_RED, ec=RED, lw=1.5)
    ax.text(0.74, 0.405, "候选路径 B：时间非递增 ($\\tau_1=1,\\;\\tau_2=3,\\;\\tau_3=2$)",
            ha="center", va="center", fontsize=9.0, fontweight="bold", color=RED, zorder=6)
    pb = [(0.57, 0.31), (0.68, 0.34), (0.80, 0.34), (0.91, 0.31)]
    for (cx, cy), lb in zip(pb, ["u", "a", "b", "v"]):
        ax.add_patch(patches.Circle((cx, cy), 0.021, fc=RED if lb in ("u","v") else "white",
                                    ec=RED, lw=1.4, zorder=6))
        ax.text(cx, cy, lb, ha="center", va="center", fontsize=8.8, fontweight="bold",
                color="white" if lb in ("u","v") else RED, zorder=7)
    draw_arrow(ax, (0.592, 0.318), (0.658, 0.335), color=RED, lw=1.8, zorder=5)
    draw_arrow(ax, (0.702, 0.34), (0.778, 0.34), color=RED, lw=1.8, zorder=5)
    draw_arrow(ax, (0.822, 0.335), (0.888, 0.318), color=RED, lw=1.8, zorder=5)
    ax.text(0.62, 0.352, "$\\tau_1=1$", fontsize=8.3, color=RED, fontweight="bold", zorder=6)
    ax.text(0.74, 0.362, "$\\tau_2=3$", ha="center", fontsize=8.3, color=RED, fontweight="bold", zorder=6)
    ax.text(0.85, 0.352, "$\\tau_3=2$", fontsize=8.3, color=RED, fontweight="bold", zorder=6)

    draw_box(ax, 0.54, 0.08, 0.40, 0.18,
             "• 共同特征 $\\mathbf{a}$：完全相同！$k=3$，整体新近度 $(2, 4, 3)$（无序特征零差异）\n"
             "• 顺序特征 $\\mathbf{h}_B$：逐跳新近度 $(4, 2, 3)$，相邻间隔 $(+2, -1)$，指示 $I_B = 0$\n"
             "• 隔离效应：仅通过 $\\mathbf{h}_A \\neq \\mathbf{h}_B$ 产生正负区分信号，$\\mathbf{x}_{\\mathrm{unord}}$ 完全一致",
             fc="white", ec=RED, lw=1.0, fontsize=8.1, ha="left", text_color="#1A202C", zorder=6)

    plt.tight_layout(pad=0.3)
    plt.savefig(os.path.join(OUT_DIR, "fig5_path_retrieval_example.png"), dpi=300)
    plt.close()


def fig6_residual_gating():
    fig = plt.figure(figsize=(10.5, 4.4), dpi=300)
    # Left subplot: schematic diagram (0..0.52)
    ax1 = fig.add_axes([0.02, 0.06, 0.48, 0.88])
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 1)
    ax1.axis("off")

    ax1.text(0.50, 0.94, "（a）参数共享双路残差提取与零容量偏差隔离",
             ha="center", va="center", fontsize=10.5, fontweight="bold", color=NAVY)

    draw_box(ax1, 0.04, 0.66, 0.34, 0.17, "有序路径表征 $\\mathbf{z}_{\\mathrm{ord}}$\n拼接结构控制向量 $\\mathbf{b}$",
             fc=LIGHT_BLUE, ec=BLUE, lw=1.4, fontsize=9.0, text_color=NAVY)
    draw_box(ax1, 0.04, 0.25, 0.34, 0.17, "无序对照表征 $\\mathbf{z}_{\\mathrm{unord}}$\n拼接相同控制向量 $\\mathbf{b}$",
             fc="#EDF2F7", ec=SLATE, lw=1.4, fontsize=9.0, text_color=SLATE)

    draw_box(ax1, 0.48, 0.43, 0.27, 0.24,
             "共享参数评分器 $F_\\theta$\n两层 MLP (ReLU)\n等容量 · 共享权重 $\\theta$",
             fc=LIGHT_TEAL, ec=TEAL, lw=1.8, fontsize=9.2, text_color=NAVY, bold=True)

    draw_arrow(ax1, (0.38, 0.74), (0.48, 0.59), color=BLUE, lw=1.6)
    draw_arrow(ax1, (0.38, 0.33), (0.48, 0.51), color=SLATE, lw=1.6)

    draw_box(ax1, 0.81, 0.46, 0.16, 0.18, "顺序残差\n$r = F^{\\mathrm{ord}} - F^{\\mathrm{unord}}$",
             fc=LIGHT_AMBER, ec=AMBER, lw=1.6, fontsize=9.2, text_color="#744210", bold=True)
    draw_arrow(ax1, (0.75, 0.55), (0.81, 0.55), color=AMBER, lw=1.7)

    draw_box(ax1, 0.04, 0.04, 0.93, 0.13,
             "结构对齐消偏原理：当候选仅具备拓扑与整体新近度而无有效顺序差异时，\n"
             "$\\mathbf{z}_{\\mathrm{ord}} = \\mathbf{z}_{\\mathrm{unord}} \\Rightarrow r \\equiv 0$，避免仅靠隐层参数扩张引入虚假增益。",
             fc="#F8FAFC", ec=BORDER_GRAY, lw=1.1, fontsize=8.4, text_color=SLATE)

    # Right subplot: monotonic gating curve (0.56..0.98)
    ax2 = fig.add_axes([0.56, 0.15, 0.41, 0.73])
    rho = np.linspace(0.01, 1.0, 200)
    g_steep = 1 / (1 + np.exp(-(4.5 * rho - 1.8)))
    g_mild = 1 / (1 + np.exp(-(2.5 * rho - 1.0)))

    ax2.plot(rho, g_steep, color=NAVY, lw=2.3, label="高区分度门控 ($w=4.5, c=-1.8$)")
    ax2.plot(rho, g_mild, color=TEAL, lw=2.0, ls="--", label="平滑单调门控 ($w=2.5, c=-1.0$)")
    ax2.scatter([0.0], [0.0], color=RED, s=75, zorder=6, label="零递增证据安全回退 ($N_+=0 \\Rightarrow m=0$)")
    ax2.vlines(0.0, 0.0, float(1 / (1 + np.exp(1.8))), colors=RED, linestyles=":", lw=1.5)

    ax2.axvspan(0.0, 0.25, color="#FFF5F5", alpha=0.7, zorder=0)
    ax2.axvspan(0.65, 1.0, color="#F0FFF4", alpha=0.7, zorder=0)
    ax2.text(0.135, 0.56, "稀疏/弱证据区\n抑制残差噪声", ha="center", va="center", fontsize=8.3, color=RED,
             bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#FEB2B2", alpha=0.85))
    ax2.text(0.825, 0.22, "高递增证据区\n充分释放顺序增益", ha="center", va="center", fontsize=8.3, color=GREEN,
             bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#9AE6B4", alpha=0.85))

    ax2.set_title("（b）递增实例比例 $\\rho$ 驱动的单调门控与安全回退",
                  fontsize=10.2, fontweight="bold", color=NAVY, pad=10)
    ax2.set_xlabel("严格递增事件实例覆盖比例 $\\rho = N_+ / |\\mathcal{E}|$", fontsize=9.2, color=NAVY)
    ax2.set_ylabel("有效修正系数 $m \\cdot g(\\rho)$", fontsize=9.2, color=NAVY)
    ax2.set_xlim(-0.04, 1.03)
    ax2.set_ylim(-0.05, 1.05)
    ax2.grid(True, linestyle="--", alpha=0.35)
    ax2.legend(loc="upper left", fontsize=7.8, frameon=True, facecolor="white", framealpha=0.92)

    plt.savefig(os.path.join(OUT_DIR, "fig6_residual_gating.png"), dpi=300)
    plt.close()


def fig7_gantt():
    fig, ax = plt.subplots(figsize=(10.5, 4.0), dpi=300)

    tasks = [
        "阶段 5：学位论文撰写、修改与盲审答辩",
        "阶段 4：多数据集泛化验证与学术论文投稿",
        "阶段 3：双路表示、残差门控实现与消融实验",
        "阶段 2：环境搭建、强基线复现与未见分组统计",
        "阶段 1：文献系统调研、开题方案设计与论证",
    ]
    # Months from 2026-09 (index 0) to 2028-03 (index 18)
    starts = [16, 12, 7, 3, 0]
    durations = [3, 4, 5, 4, 3]
    colors = [NAVY, GREEN, TEAL, BLUE, AMBER]
    milestones = [
        (18.5, "硕士论文定稿与答辩"),
        (15.5, "高水平论文投稿"),
        (11.5, "三组对照消融完成"),
        (6.5, "基准与基线复现完毕"),
        (2.8, "完成开题报告"),
    ]

    y_pos = np.arange(len(tasks))
    for i in range(len(tasks)):
        ax.barh(y_pos[i], durations[i], left=starts[i], height=0.52,
                color=colors[i], edgecolor="white", linewidth=1.2, alpha=0.92, zorder=3)
        ax.text(starts[i] + durations[i] / 2, y_pos[i], milestones[i][1],
                ha="center", va="center", color="white", fontsize=8.6, fontweight="bold", zorder=4)

    month_labels = [
        "26.09", "26.10", "26.11", "26.12",
        "27.01", "27.02", "27.03", "27.04", "27.05", "27.06", "27.07", "27.08",
        "27.09", "27.10", "27.11", "27.12", "28.01", "28.02", "28.03"
    ]
    ax.set_yticks(y_pos)
    ax.set_yticklabels(tasks, fontsize=9.5, color=NAVY, fontweight="bold")
    ax.set_xticks(np.arange(0, 19, 1))
    ax.set_xticklabels(month_labels, rotation=30, ha="right", fontsize=8.5, color=SLATE)
    ax.set_xlim(-0.3, 19.2)
    ax.set_ylim(-0.6, 4.7)
    ax.grid(axis="x", linestyle="--", alpha=0.4, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("硕士学位论文分阶段研究计划进度甘特图（2026年09月 – 2028年03月）",
                 fontsize=11, fontweight="bold", color=NAVY, pad=10)

    plt.tight_layout(pad=0.5)
    plt.savefig(os.path.join(OUT_DIR, "fig7_gantt.png"), dpi=300)
    plt.close()


if __name__ == "__main__":
    extract_logo()
    fig1_task_evolution()
    fig2_literature_map()
    fig3_research_framework()
    fig4_system_architecture()
    fig5_path_retrieval_example()
    fig6_residual_gating()
    fig7_gantt()
    print("All 7 figures generated in:", OUT_DIR)
