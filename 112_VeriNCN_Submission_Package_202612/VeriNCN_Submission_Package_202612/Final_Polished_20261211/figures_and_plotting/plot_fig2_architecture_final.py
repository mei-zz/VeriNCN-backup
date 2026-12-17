import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch
import numpy as np

OUT_EN = "/working_dir/c_6477a21396129b47/artifacts/file_generation/ttl=63d/output/figures_EN"
OUT_CN = "/working_dir/c_6477a21396129b47/artifacts/file_generation/ttl=63d/output/figures_CN"
PREVIEW_DIR = "/working_dir/c_6477a21396129b47/artifacts/file_generation/ttl=63d/intermediate/fig2_preview"
os.makedirs(OUT_EN, exist_ok=True)
os.makedirs(OUT_CN, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)

# Register system Noto CJK fonts for crisp Chinese rendering
CJK_FONT_FILES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
]
REGISTERED_CJK_FAMILIES = []
for fpath in CJK_FONT_FILES:
    if os.path.exists(fpath):
        try:
            font_manager.fontManager.addfont(fpath)
            fam = font_manager.FontProperties(fname=fpath).get_name()
            if fam not in REGISTERED_CJK_FAMILIES:
                REGISTERED_CJK_FAMILIES.append(fam)
        except Exception as e:
            print(f"[WARN] Could not add font {fpath}: {e}")

# Unified publication palette (consistent with Figure 1)
C_TEXT       = "#1C2533"
C_SUBTEXT    = "#556478"
C_EDGE       = "#242C37"
C_DIVIDER    = "#DCE3EC"

C_HOST_BG    = "#F7F9FC"
C_HOST_BOX   = "#EDF2F7"
C_HOST_BD    = "#8A9BB0"

C_FRONT_BG   = "#F4F7FB"
C_FRONT_BD   = "#7A8DA5"
C_FRONT_TAG  = "#E2EAF3"

C_SALC_BG    = "#EAF6F4"
C_SALC_BD    = "#1B7A6E"
C_TEAL       = "#1B7A6E"
C_TEAL_DARK  = "#10554C"
C_TEAL_SOFT  = "#E2F3F0"

C_MOD_BG     = "#EEF2F8"
C_MOD_BD     = "#63758C"
C_SLATE      = "#6B7A8C"
C_SLATE_DARK = "#3B4A5E"
C_SLATE_SOFT = "#E6ECF3"

C_CORAL      = "#C8553D"
C_CORAL_DARK = "#963723"
C_CORAL_BG   = "#FDF1EE"
C_CORAL_TAG  = "#F9DDD6"

C_GOLD       = "#C68B2C"
C_GOLD_DARK  = "#916216"
C_GOLD_BG    = "#FDF8EE"
C_GOLD_BOX   = "#FBF0DA"
C_GOLD_TAG   = "#F5E2BC"

C_NAVY       = "#1D4E89"
C_NAVY_DARK  = "#12345E"
C_NAVY_BG    = "#EEF3FA"
C_NAVY_BOX   = "#DCE7F5"
C_NAVY_TAG   = "#CEDDF2"

def setup_fonts(lang="EN"):
    if lang == "CN":
        plt.rcParams["font.sans-serif"] = REGISTERED_CJK_FAMILIES + ["Noto Sans CJK SC", "Noto Sans CJK JP", "Droid Sans Fallback", "DejaVu Sans"]
    else:
        plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["pdf.fonttype"] = 42
    plt.rcParams["ps.fonttype"] = 42
    plt.rcParams["svg.fonttype"] = "none"

def rbox(ax, x, y, w, h, fc="white", ec=C_HOST_BD, lw=1.2, r=0.10, ls="-", zorder=2):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=zorder
    )
    ax.add_patch(patch)
    return patch

def circle_node(ax, x, y, r, label="", fc="white", ec=C_EDGE, lw=1.3, fs=10, tc=C_EDGE, bold=True, italic=False, zorder=8):
    c = Circle((x, y), r, facecolor=fc, edgecolor=ec, linewidth=lw, zorder=zorder)
    ax.add_patch(c)
    if label:
        ax.text(x, y, label, ha="center", va="center", fontsize=fs, color=tc,
                fontweight=("bold" if bold else "normal"),
                style=("italic" if italic else "normal"), zorder=zorder+1)
    return c

def arrow(ax, p1, p2, color=C_EDGE, lw=1.45, ls="-", style="-|>", ms=10, rad=0.0, zorder=6):
    arr = FancyArrowPatch(
        p1, p2, arrowstyle=style, mutation_scale=ms,
        color=color, linewidth=lw, linestyle=ls,
        connectionstyle=f"arc3,rad={rad}", zorder=zorder
    )
    ax.add_patch(arr)
    return arr

def poly_arrow(ax, pts, color=C_EDGE, lw=1.45, ls="-", ms=10, zorder=6):
    if len(pts) > 2:
        xs = [p[0] for p in pts[:-1]]
        ys = [p[1] for p in pts[:-1]]
        ax.plot(xs, ys, color=color, lw=lw, ls=ls, solid_joinstyle="round", zorder=zorder)
    arrow(ax, pts[-2], pts[-1], color=color, lw=lw, ls=ls, ms=ms, zorder=zorder)

def draw_badge(ax, x, y, w, h, text, fc, ec, tc=C_TEXT, fs=7.2, r=0.06, zorder=8):
    rbox(ax, x, y, w, h, fc=fc, ec=ec, lw=0.9, r=r, zorder=zorder)
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fs, fontweight="bold", color=tc, zorder=zorder+1)

def draw_figure2(lang="EN"):
    setup_fonts(lang)
    W, H = 16.5, 9.0
    fig = plt.figure(figsize=(W, H), dpi=300, facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    if lang == "EN":
        T = {
            "title": "VeriNCN: Two-Layer Collaborative Operator Architecture",
            "subtitle": "Operator-Level Reconstruction Inside Predictor  ·  Linear-Order spmm Complexity  ·  Zero Extra Graph Traversal",
            "col1": "Input & Unchanged\nOuter Host",
            "col2": "Two-Layer Collaborative Core",
            "col3": "Two-Stage Readout\n& Margin Guard",
            "vis_graph": "Visible Graph $G^-$\n& Query $(u, v)$",
            "gcn": "Shared GCN Encoder",
            "gcn_sub": "(Unchanged Outer Host)",
            "ovlp": "1-Hop Overlap",
            "ovlp_sub": "(adjoverlap)",
            "front_tag": "Frontend Evidence-Construction Layer (SALC + TVD + VETU)",
            "salc_title": "① SALC: Zero-Traversal\n3-Hop Anchoring & LOO",
            "salc_b1_t": "depth=0 Zero-Traversal Stats",
            "salc_b2_t": "LOO Debiasing (3 Active Scalars, 0-init)",
            "salc_b3_t": "Complementary Mass Split",
            "salc_b3_sub": "[exact mass conservation]",
            "unilat": "Unilateral\n$C_{10}, C_{01}$",
            "anchor_stats": "Anchor & Balance Stats",
            "vetu_title": "③ VETU: Cross-Side Endpoint Writeback",
            "tvd_title": "② TVD: Anchor-Verified Tri-Stream Decoupling",
            "tvd_add": "Additive:",
            "tvd_cons": "Consonance:",
            "tvd_switch": "Switch: VeriNCN (soft) / VeriNCN-H (hard, $\\tau_{\\mathrm{anc}}=0.25$)",
            "tvd_asym": "Asymmetry:",
            "back_tag": "Backend Regime-Aware Modulation Layer (④ RAVD)",
            "ravd_title": "8D Permutation-Invariant Regime Descriptor $\\boldsymbol{\\phi}_q \\in \\mathbb{R}^8$",
            "ravd_pill": "7/8 Scalar Topo & Balance + 1/8 Bridged Cosine",
            "scalar_res": "Scalar Residual",
            "readout_tag": "Two-Stage Readout",
            "stage1_t": "Stage 1: Vector Fusion",
            "stage2_t": "Stage 2:\nScalar\nCalibration",
            "final_score": "Final Link Score $s(u, v)$",
            "margin_tag": "Training-Only Margin Guard",
            "margin_sub": "In-batch CN=0 Top-K Hard Negatives\n(default $\\delta = 0.4, \\mu = 0.08$)",
            "margin_lbl": "margin $\\delta$",
            "hard_neg": "Hard Neg, $c_0=0$",
            "pos_lbl": "Pos",
        }
        front_tag_w = 5.10
        back_tag_w  = 4.45
        pill_w_ravd = 3.65
    else:
        T = {
            "title": "VeriNCN：两层紧耦合协同算子架构",
            "subtitle": "预测器内部算子级重构  ·  线性阶 spmm 复杂度  ·  零额外图遍历",
            "col1": "输入子图与\n共享外层宿主",
            "col2": "两层紧耦合协同核心",
            "col3": "两阶段读出与\n训练期排序保护",
            "vis_graph": "可见子图 $G^-$\n与查询对 $(u, v)$",
            "gcn": "共享 GCN 编码器",
            "gcn_sub": "(外层宿主保持不变)",
            "ovlp": "一跳邻接重叠",
            "ovlp_sub": "(adjoverlap)",
            "front_tag": "前端证据构建层 (SALC + TVD + VETU)",
            "salc_title": "① SALC：零遍历 3-Hop\n锚定与 LOO 去偏校准",
            "salc_b1_t": "depth=0 零遍历锚定统计",
            "salc_b2_t": "LOO 留一去偏 (3 个活跃标量, 零初始化)",
            "salc_b3_t": "互补锚定 / 非锚定质量划分",
            "salc_b3_sub": "[严格质量守恒]",
            "unilat": "单侧邻接\n$C_{10}, C_{01}$",
            "anchor_stats": "锚定与平衡统计量",
            "vetu_title": "③ VETU：对侧虚拟证据端点回写",
            "tvd_title": "② TVD：锚定校验的三流向量解耦",
            "tvd_add": "加性流：",
            "tvd_cons": "共鸣流：",
            "tvd_switch": "模式：VeriNCN (软门控) / VeriNCN-H (硬阈值 $\\tau_{\\mathrm{anc}}=0.25$)",
            "tvd_asym": "失衡流：",
            "back_tag": "后端状态感知调节层 (④ RAVD)",
            "ravd_title": "8 维置换不变结构状态描述符 $\\boldsymbol{\\phi}_q \\in \\mathbb{R}^8$",
            "ravd_pill": "7/8 标量拓扑与平衡统计 + 1/8 桥接余弦",
            "scalar_res": "标量校准残差",
            "readout_tag": "两阶段读出",
            "stage1_t": "阶段 1：向量融合",
            "stage2_t": "阶段 2：\n标量\n校准",
            "final_score": "最终链接得分 $s(u, v)$",
            "margin_tag": "仅训练期冷负例排序保护",
            "margin_sub": "批内 CN=0 Top-K 难负例排序保护\n(默认 $\\delta = 0.4, \\mu = 0.08$)",
            "margin_lbl": "间隔 $\\delta$",
            "hard_neg": "难负例 $c_0=0$",
            "pos_lbl": "正例",
        }
        front_tag_w = 4.25
        back_tag_w  = 3.65
        pill_w_ravd = 3.55

    # ==========================================================================
    # HEADER & COLUMN DIVIDERS
    # ==========================================================================
    ax.text(W/2, 8.62, T["title"], ha="center", va="center", fontsize=16.5, fontweight="bold", color=C_TEXT)
    ax.text(W/2, 8.26, T["subtitle"], ha="center", va="center", fontsize=9.8, color=C_SUBTEXT)

    ax.text(1.58, 7.64, T["col1"], ha="center", va="center", fontsize=11.0, fontweight="bold", color=C_TEXT)
    ax.text(8.22, 7.72, T["col2"], ha="center", va="center", fontsize=11.4, fontweight="bold", color=C_TEXT)
    ax.text(14.90, 7.64, T["col3"], ha="center", va="center", fontsize=11.0, fontweight="bold", color=C_TEXT)

    ax.plot([3.20, 3.20], [0.28, 7.90], color=C_DIVIDER, lw=1.0, zorder=1)
    ax.plot([13.28, 13.28], [0.28, 7.90], color=C_DIVIDER, lw=1.0, zorder=1)

    # ==========================================================================
    # COLUMN 1: INPUT & UNCHANGED OUTER HOST
    # ==========================================================================
    rbox(ax, 0.30, 1.94, 2.56, 5.08, fc=C_HOST_BG, ec=C_HOST_BD, lw=1.2, r=0.14, ls="--", zorder=1)

    rbox(ax, 0.50, 4.94, 2.16, 1.82, fc="white", ec=C_HOST_BD, lw=1.1, r=0.10, zorder=2)
    ax.text(1.58, 6.46, T["vis_graph"], ha="center", va="center", fontsize=9.0, fontweight="bold", color=C_TEXT, zorder=4)

    gu = (1.35, 5.77)
    gv = (1.82, 5.39)
    gc11 = (1.02, 6.03)
    gc10 = (1.92, 5.96)
    gc01 = (1.14, 5.27)
    gext = (2.15, 5.67)
    for p1, p2 in [(gu, gc11), (gv, gc11), (gu, gc10), (gu, gc01), (gv, gc01), (gv, gext), (gc10, gext)]:
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=C_SLATE, lw=1.3, zorder=3)
    ax.plot([gu[0], gv[0]], [gu[1], gv[1]], color=C_NAVY, lw=1.6, ls="--", zorder=4)
    circle_node(ax, *gu,   0.13, "u", fc=C_NAVY, ec=C_NAVY_DARK, lw=1.2, fs=8.8, tc="white", italic=True, zorder=6)
    circle_node(ax, *gv,   0.13, "v", fc=C_NAVY, ec=C_NAVY_DARK, lw=1.2, fs=8.8, tc="white", italic=True, zorder=6)
    circle_node(ax, *gc11, 0.08, "",  fc="#D3DCE6", ec=C_SLATE_DARK, lw=1.0, zorder=5)
    circle_node(ax, *gc10, 0.08, "",  fc="#D3DCE6", ec=C_SLATE_DARK, lw=1.0, zorder=5)
    circle_node(ax, *gc01, 0.08, "",  fc="#D3DCE6", ec=C_SLATE_DARK, lw=1.0, zorder=5)
    circle_node(ax, *gext, 0.07, "",  fc="#D3DCE6", ec=C_SLATE_DARK, lw=1.0, zorder=5)
    ax.text(0.84, 5.73, "$C_{11}$", ha="center", va="center", fontsize=8.0, fontweight="bold", color=C_TEXT)
    ax.text(2.26, 5.95, "$C_{10}$", ha="center", va="center", fontsize=8.0, fontweight="bold", color=C_TEXT)
    ax.text(2.20, 5.23, "$C_{01}$", ha="center", va="center", fontsize=8.0, fontweight="bold", color=C_TEXT)

    rbox(ax, 0.50, 3.68, 2.16, 0.78, fc=C_HOST_BOX, ec=C_HOST_BD, lw=1.1, r=0.10, zorder=2)
    ax.text(1.58, 4.16, T["gcn"], ha="center", va="center", fontsize=8.8, fontweight="bold", color=C_TEXT, zorder=4)
    ax.text(1.58, 3.88, T["gcn_sub"], ha="center", va="center", fontsize=7.6, color=C_SUBTEXT, zorder=4)

    rbox(ax, 0.50, 2.16, 2.16, 0.78, fc=C_HOST_BOX, ec=C_HOST_BD, lw=1.1, r=0.10, zorder=2)
    ax.text(1.58, 2.64, T["ovlp"], ha="center", va="center", fontsize=8.8, fontweight="bold", color=C_TEXT, zorder=4)
    ax.text(1.58, 2.36, T["ovlp_sub"], ha="center", va="center", fontsize=7.8, color=C_SUBTEXT, zorder=4)

    arrow(ax, (1.58, 4.94), (1.58, 4.48), color=C_EDGE, lw=1.4, ms=9)
    arrow(ax, (1.58, 3.68), (1.58, 2.96), color=C_EDGE, lw=1.4, ms=9)
    ax.text(1.66, 3.32, "$\\mathbf{H}, \\mathbf{X}_{\\mathrm{proj}}$", ha="left", va="center", fontsize=8.2, fontweight="bold", color=C_TEXT)

    # ==========================================================================
    # COLUMN 2A: FRONTEND EVIDENCE-CONSTRUCTION LAYER (SALC + TVD + VETU)
    # ==========================================================================
    rbox(ax, 3.55, 2.18, 9.33, 5.08, fc=C_FRONT_BG, ec=C_FRONT_BD, lw=1.35, r=0.14, zorder=1)
    draw_badge(ax, 3.76, 7.08, front_tag_w, 0.36, T["front_tag"], fc=C_FRONT_TAG, ec=C_FRONT_BD, tc=C_TEXT, fs=8.8, r=0.08, zorder=7)

    # --- ① SALC ---
    rbox(ax, 3.76, 2.38, 3.44, 3.62, fc=C_SALC_BG, ec=C_SALC_BD, lw=1.3, r=0.12, zorder=2)
    ax.text(5.48, 5.68, T["salc_title"], ha="center", va="center", fontsize=9.1, fontweight="bold", color=C_TEAL_DARK, zorder=4)

    rbox(ax, 3.92, 4.66, 3.12, 0.66, fc="white", ec=C_TEAL, lw=0.95, r=0.08, zorder=3)
    ax.text(5.48, 5.16, T["salc_b1_t"], ha="center", va="center", fontsize=7.8, fontweight="bold", color=C_TEXT, zorder=4)
    ax.text(5.48, 4.86, "$c_e = |\\mathcal{N}(v) \\cap \\mathcal{N}(w) \\setminus \\{u\\}|,\\;\\; a_e = 1 - \\exp(-c_e)$",
            ha="center", va="center", fontsize=7.7, color=C_TEXT, zorder=4)

    rbox(ax, 3.92, 3.58, 3.12, 0.94, fc="white", ec=C_TEAL, lw=0.95, r=0.08, zorder=3)
    ax.text(5.48, 4.35, T["salc_b2_t"], ha="center", va="center", fontsize=7.7, fontweight="bold", color=C_TEXT, zorder=4)
    ax.text(5.48, 4.05, "$\\tilde{\\ell}_e = \\ell_e + \\alpha_{\\mathrm{topo}} \\log(1+c_e) + \\gamma_{\\mathrm{rel}}\\,\\mathrm{rel}_e$",
            ha="center", va="center", fontsize=7.6, color=C_TEXT, zorder=4)
    ax.text(5.48, 3.77, "$+\\;\\gamma_{\\mathrm{cos}}(1 - a_e)\\,\\mathrm{rel}_e^{\\mathrm{cos}}$",
            ha="center", va="center", fontsize=7.6, color=C_TEXT, zorder=4)

    rbox(ax, 3.92, 2.52, 3.12, 0.92, fc="white", ec=C_TEAL, lw=0.95, r=0.08, zorder=3)
    ax.text(5.48, 3.28, T["salc_b3_t"], ha="center", va="center", fontsize=7.8, fontweight="bold", color=C_TEXT, zorder=4)
    ax.text(5.48, 3.00, "$\\hat{p}_e^{\\mathrm{anc}} = p_e \\cdot a_e,\\quad \\hat{p}_e^{\\mathrm{unanc}} = p_e \\cdot (1 - a_e)$",
            ha="center", va="center", fontsize=7.6, color=C_TEXT, zorder=4)
    ax.text(5.48, 2.69, T["salc_b3_sub"], ha="center", va="center", fontsize=7.3, color=C_SUBTEXT, zorder=4)

    # --- ③ VETU ---
    rbox(ax, 8.24, 5.20, 4.40, 1.64, fc=C_MOD_BG, ec=C_MOD_BD, lw=1.25, r=0.12, zorder=2)
    ax.text(8.40, 6.62, T["vetu_title"], ha="left", va="center", fontsize=8.8, fontweight="bold", color=C_TEXT, zorder=4)
    draw_badge(ax, 12.04, 6.50, 0.48, 0.24, "0-init", fc="#DCE3EC", ec=C_SLATE, tc=C_TEXT, fs=7.0, r=0.05, zorder=5)

    ax.text(8.50, 6.21, "$\\mathbf{h}_u$", ha="center", va="center", fontsize=9.0, fontweight="bold", color=C_TEXT, zorder=5)
    arrow(ax, (8.70, 6.21), (9.38, 6.21), color=C_EDGE, lw=1.4, ms=9)
    circle_node(ax, 9.54, 6.21, 0.14, "$\\times$", fc="#CFD8E3", ec=C_EDGE, lw=1.2, fs=10, zorder=6)
    ax.text(9.54, 5.92, "$[1 + \\tanh(g_u(\\mathbf{Z}_0 + \\mathbf{Z}_R))]$", ha="center", va="center", fontsize=6.9, color=C_TEXT, zorder=5)
    arrow(ax, (9.70, 6.21), (10.36, 6.21), color=C_EDGE, lw=1.4, ms=9)
    ax.text(10.54, 6.21, "$\\tilde{\\mathbf{h}}_u$", ha="center", va="center", fontsize=9.2, fontweight="bold", color=C_TEXT, zorder=5)

    ax.text(8.50, 5.60, "$\\mathbf{h}_v$", ha="center", va="center", fontsize=9.0, fontweight="bold", color=C_TEXT, zorder=5)
    arrow(ax, (8.70, 5.60), (9.38, 5.60), color=C_EDGE, lw=1.4, ms=9)
    circle_node(ax, 9.54, 5.60, 0.14, "$\\times$", fc="#CFD8E3", ec=C_EDGE, lw=1.2, fs=10, zorder=6)
    ax.text(9.54, 5.31, "$[1 + \\tanh(g_v(\\mathbf{Z}_0 + \\mathbf{Z}_L))]$", ha="center", va="center", fontsize=6.9, color=C_TEXT, zorder=5)
    arrow(ax, (9.70, 5.60), (10.36, 5.60), color=C_EDGE, lw=1.4, ms=9)
    ax.text(10.54, 5.60, "$\\tilde{\\mathbf{h}}_v$", ha="center", va="center", fontsize=9.2, fontweight="bold", color=C_TEXT, zorder=5)

    p_had = (11.18, 5.905)
    poly_arrow(ax, [(10.72, 6.21), (11.18, 6.21), (11.18, 6.07)], color=C_EDGE, lw=1.35, ms=8)
    poly_arrow(ax, [(10.72, 5.60), (11.18, 5.60), (11.18, 5.74)], color=C_EDGE, lw=1.35, ms=8)
    circle_node(ax, p_had[0], p_had[1], 0.15, "$\\odot$", fc="white", ec=C_EDGE, lw=1.3, fs=11, zorder=6)
    ax.text(11.98, 5.905, "$\\tilde{\\mathbf{h}}_{uv} = \\tilde{\\mathbf{h}}_u \\odot \\tilde{\\mathbf{h}}_v$",
            ha="center", va="center", fontsize=8.3, fontweight="bold", color=C_TEXT, zorder=5)

    # --- ② TVD ---
    rbox(ax, 8.24, 2.38, 4.40, 2.64, fc=C_MOD_BG, ec=C_MOD_BD, lw=1.25, r=0.12, zorder=2)
    ax.text(8.40, 4.80, T["tvd_title"], ha="left", va="center", fontsize=8.8, fontweight="bold", color=C_TEXT, zorder=4)

    rbox(ax, 8.38, 4.06, 2.46, 0.54, fc=C_SLATE_SOFT, ec=C_SLATE, lw=1.05, r=0.08, zorder=3)
    ax.text(8.50, 4.44, T["tvd_add"], ha="left", va="center", fontsize=7.6, fontweight="bold", color=C_SLATE_DARK, zorder=4)
    ax.text(8.50, 4.20, "$\\mathbf{Z}_{\\mathrm{add}} = \\mathbf{Z}_L + \\mathbf{Z}_R$", ha="left", va="center", fontsize=7.7, fontweight="bold", color=C_TEXT, zorder=4)

    rbox(ax, 8.38, 3.28, 2.46, 0.66, fc=C_TEAL_SOFT, ec=C_TEAL, lw=1.05, r=0.08, zorder=3)
    ax.text(8.50, 3.78, T["tvd_cons"], ha="left", va="center", fontsize=7.6, fontweight="bold", color=C_TEAL_DARK, zorder=4)
    draw_badge(ax, 9.90, 3.67, 0.88, 0.21, "$P_{\\mathrm{cons}}$ (0-init)", fc="#CFEBE6", ec=C_TEAL, tc=C_TEAL_DARK, fs=6.3, r=0.04, zorder=5)
    ax.text(8.50, 3.47, "$\\mathbf{Z}_{\\mathrm{cons}} = \\mathrm{LN}(\\mathbf{Z}_L)\\!\\odot\\!\\mathrm{LN}(\\mathbf{Z}_R)\\cdot w_{\\mathrm{bridge}}\\,(+\\,\\mathbb{I}_H\\mathbf{Z}_{\\mathrm{cons}}^{\\mathrm{anc}})$",
            ha="left", va="center", fontsize=6.2, color=C_TEXT, zorder=4)
    rbox(ax, 8.38, 3.08, 2.46, 0.17, fc="#E4EAF1", ec="none", lw=0, r=0.04, zorder=3)
    ax.text(9.61, 3.165, T["tvd_switch"], ha="center", va="center", fontsize=5.95, color=C_SUBTEXT, zorder=4)

    rbox(ax, 8.38, 2.49, 2.46, 0.52, fc=C_CORAL_BG, ec=C_CORAL, lw=1.05, r=0.08, zorder=3)
    ax.text(8.50, 2.86, T["tvd_asym"], ha="left", va="center", fontsize=7.6, fontweight="bold", color=C_CORAL_DARK, zorder=4)
    draw_badge(ax, 9.90, 2.76, 0.88, 0.20, "$P_{\\mathrm{asym}}$ (0-init)", fc=C_CORAL_TAG, ec=C_CORAL, tc=C_CORAL_DARK, fs=6.3, r=0.04, zorder=5)
    ax.text(8.50, 2.62, "$\\mathbf{Z}_{\\mathrm{asym}} = |\\mathbf{Z}_L - \\mathbf{Z}_R|$", ha="left", va="center", fontsize=7.7, fontweight="bold", color=C_TEXT, zorder=4)

    p_x_add  = (11.18, 4.33)
    p_x_cons = (11.56, 3.61)
    p_x_asym = (11.94, 2.75)
    p_tvd_p  = (12.35, 3.61)

    arrow(ax, (10.84, 4.33), (p_x_add[0]-0.14,  4.33), color=C_SLATE, lw=1.45, ms=9)
    arrow(ax, (10.84, 3.61), (p_x_cons[0]-0.14, 3.61), color=C_TEAL,  lw=1.45, ms=9)
    arrow(ax, (10.84, 2.75), (p_x_asym[0]-0.14, 2.75), color=C_CORAL, lw=1.45, ms=9)

    circle_node(ax, *p_x_add,  0.13, "$\\times$", fc="#DCE3EC", ec=C_SLATE_DARK, lw=1.2, fs=9.5, tc=C_SLATE_DARK, zorder=7)
    circle_node(ax, *p_x_cons, 0.13, "$\\times$", fc=C_TEAL_SOFT, ec=C_TEAL,     lw=1.2, fs=9.5, tc=C_TEAL_DARK,  zorder=7)
    circle_node(ax, *p_x_asym, 0.13, "$\\times$", fc=C_CORAL_TAG, ec=C_CORAL,    lw=1.2, fs=9.5, tc=C_CORAL_DARK, zorder=7)
    circle_node(ax, *p_tvd_p,  0.14, "+",         fc="white",     ec=C_EDGE,     lw=1.35, fs=11, tc=C_EDGE,       zorder=7)

    poly_arrow(ax, [(p_x_add[0]+0.13, 4.33), (p_tvd_p[0], 4.33), (p_tvd_p[0], p_tvd_p[1]+0.15)], color=C_SLATE, lw=1.45, ms=9)
    ax.text(11.87, 4.48, "$\\mathrm{xcnlin}(\\mathbf{Z}_0 + \\cdot)$", ha="center", va="center", fontsize=6.9, fontweight="bold", color=C_TEXT, zorder=6)
    ax.text(12.47, 3.96, "+", ha="center", va="center", fontsize=9.0, fontweight="bold", color=C_SLATE_DARK, zorder=6)

    arrow(ax, (p_x_cons[0]+0.13, 3.61), (p_tvd_p[0]-0.15, 3.61), color=C_TEAL, lw=1.45, ms=9)
    ax.text(12.05, 3.74, "+", ha="center", va="center", fontsize=8.8, fontweight="bold", color=C_TEAL_DARK, zorder=6)

    poly_arrow(ax, [(p_x_asym[0]+0.13, 2.75), (p_tvd_p[0], 2.75), (p_tvd_p[0], p_tvd_p[1]-0.15)], color=C_CORAL, lw=1.45, ms=9)
    ax.text(12.47, 3.26, "$-$", ha="center", va="center", fontsize=9.5, fontweight="bold", color=C_CORAL_DARK, zorder=6)

    # ==========================================================================
    # COLUMN 2B: BACKEND REGIME-AWARE MODULATION LAYER (④ RAVD)
    # ==========================================================================
    rbox(ax, 3.55, 0.28, 9.33, 1.44, fc=C_GOLD_BG, ec=C_GOLD, lw=1.35, r=0.14, zorder=1)
    draw_badge(ax, 3.76, 1.54, back_tag_w, 0.34, T["back_tag"], fc=C_GOLD_TAG, ec=C_GOLD, tc=C_GOLD_DARK, fs=8.8, r=0.08, zorder=7)

    rbox(ax, 3.78, 0.44, 5.26, 0.99, fc="white", ec=C_GOLD, lw=1.05, r=0.09, zorder=2)
    ax.text(3.94, 1.26, T["ravd_title"], ha="left", va="center", fontsize=8.5, fontweight="bold", color=C_TEXT, zorder=4)
    draw_badge(ax, 3.94, 0.91, pill_w_ravd, 0.23, T["ravd_pill"], fc=C_GOLD_BOX, ec="none", tc=C_GOLD_DARK, fs=7.4, r=0.05, zorder=4)
    ax.text(3.94, 0.65, "$[\\,\\mathbb{I}[c_0\\!=\\!0],\\;\\log(1\\!+\\!c_0),\\;\\log(1\\!+\\!m_{\\mathrm{anc}}),\\;\\mathrm{asym}_m,\\;\\mathrm{bal}_m,\\;\\log(1\\!+\\!a),\\;r_{\\mathrm{anc}}\\;\\,|\\;\\,\\cos(\\mathbf{Z}_L,\\mathbf{Z}_R)\\cdot w_{\\mathrm{bridge}}\\,]$",
            ha="left", va="center", fontsize=7.0, color=C_TEXT, zorder=4)

    rbox(ax, 9.48, 1.00, 1.30, 0.43, fc=C_GOLD_BOX, ec=C_GOLD, lw=1.1, r=0.08, zorder=3)
    ax.text(10.13, 1.215, "$\\mathrm{MLP}_{\\mathrm{gate}}(\\boldsymbol{\\phi}_q)$", ha="center", va="center", fontsize=8.3, fontweight="bold", color=C_TEXT, zorder=5)
    draw_badge(ax, 10.34, 1.33, 0.44, 0.19, "0-init", fc=C_GOLD_TAG, ec=C_GOLD, tc=C_GOLD_DARK, fs=6.4, r=0.04, zorder=6)

    rbox(ax, 9.48, 0.44, 1.30, 0.43, fc=C_GOLD_BOX, ec=C_GOLD, lw=1.1, r=0.08, zorder=3)
    ax.text(10.13, 0.655, "$\\mathrm{MLP}_{\\mathrm{res}}(\\boldsymbol{\\phi}_q)$", ha="center", va="center", fontsize=8.3, fontweight="bold", color=C_TEXT, zorder=5)
    draw_badge(ax, 10.34, 0.77, 0.44, 0.19, "0-init", fc=C_GOLD_TAG, ec=C_GOLD, tc=C_GOLD_DARK, fs=6.4, r=0.04, zorder=6)

    arrow(ax, (9.04, 1.215), (9.46, 1.215), color=C_GOLD, lw=1.45, ms=9)
    arrow(ax, (9.04, 0.655), (9.46, 0.655), color=C_GOLD, lw=1.45, ms=9)

    # ==========================================================================
    # COLUMN 3: TWO-STAGE READOUT & MARGIN GUARD
    # ==========================================================================
    rbox(ax, 13.64, 3.04, 2.56, 3.84, fc=C_NAVY_BG, ec=C_NAVY, lw=1.35, r=0.14, zorder=1)
    draw_badge(ax, 14.08, 6.70, 1.68, 0.35, T["readout_tag"], fc=C_NAVY_TAG, ec=C_NAVY, tc=C_NAVY_DARK, fs=8.8, r=0.08, zorder=7)

    rbox(ax, 13.84, 5.34, 2.16, 1.14, fc=C_NAVY_BOX, ec=C_NAVY, lw=1.1, r=0.10, zorder=2)
    ax.text(14.92, 6.24, T["stage1_t"], ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_NAVY_DARK, zorder=4)
    ax.text(14.92, 5.88, "$\\mathrm{xijlin}(\\tilde{\\mathbf{h}}_{uv}) + \\beta \\cdot \\mathbf{H}_{\\mathrm{cn}}$",
            ha="center", va="center", fontsize=8.2, fontweight="bold", color=C_TEXT, zorder=4)
    ax.text(14.92, 5.56, "$\\mathrm{lin}(\\cdot) \\rightarrow s_{\\mathrm{vec}}$",
            ha="center", va="center", fontsize=8.2, fontweight="bold", color=C_TEXT, zorder=4)

    p_s2 = (14.92, 4.44)
    arrow(ax, (14.92, 5.34), (14.92, p_s2[1]+0.21), color=C_NAVY, lw=1.6, ms=10)
    circle_node(ax, *p_s2, 0.19, "+", fc="white", ec=C_NAVY, lw=1.5, fs=13, tc=C_NAVY_DARK, zorder=7)
    ax.text(15.20, 4.44, T["stage2_t"], ha="left", va="center", fontsize=7.9, fontweight="bold", color=C_TEXT, zorder=5)

    arrow(ax, (14.92, p_s2[1]-0.20), (14.92, 3.84), color=C_NAVY, lw=1.6, ms=10)
    rbox(ax, 13.84, 3.24, 2.16, 0.56, fc=C_NAVY, ec=C_NAVY_DARK, lw=1.2, r=0.12, zorder=4)
    ax.text(14.92, 3.52, T["final_score"], ha="center", va="center", fontsize=8.8, fontweight="bold", color="white", zorder=5)

    rbox(ax, 13.64, 0.28, 2.56, 2.34, fc=C_CORAL_BG, ec=C_CORAL, lw=1.25, r=0.14, ls="--", zorder=1)
    draw_badge(ax, 13.84, 2.44, 2.16, 0.34, T["margin_tag"], fc=C_CORAL_TAG, ec=C_CORAL, tc=C_CORAL_DARK, fs=8.3, r=0.08, zorder=7)

    ax.text(14.92, 2.06, "$\\mathcal{L} = \\mathcal{L}_{\\mathrm{BCE}} + \\mu \\cdot \\mathcal{L}_{\\mathrm{margin}}$",
            ha="center", va="center", fontsize=9.2, fontweight="bold", color=C_TEXT, zorder=4)
    ax.text(14.92, 1.54, T["margin_sub"], ha="center", va="center", fontsize=7.4, color=C_SUBTEXT, zorder=4)

    y_ax = 0.86
    arrow(ax, (13.82, y_ax), (16.06, y_ax), color=C_SLATE_DARK, lw=1.3, ms=9, zorder=3)
    for xdot in [14.04, 14.24, 14.44]:
        circle_node(ax, xdot, y_ax, 0.065, "", fc=C_CORAL, ec=C_CORAL_DARK, lw=0.8, zorder=5)
    for xdot, fc_d in [(15.38, C_TEAL), (15.58, C_NAVY), (15.78, C_NAVY)]:
        circle_node(ax, xdot, y_ax, 0.065, "", fc=fc_d, ec=C_EDGE, lw=0.8, zorder=5)
    ax.plot([14.54, 14.54], [0.72, 1.10], color=C_SLATE, lw=1.0, ls="--", zorder=4)
    ax.plot([15.28, 15.28], [0.72, 1.10], color=C_SLATE, lw=1.0, ls="--", zorder=4)
    arrow(ax, (14.54, 1.04), (15.28, 1.04), color=C_SLATE_DARK, lw=1.1, style="<|-|>", ms=7, zorder=5)
    ax.text(14.91, 1.17, T["margin_lbl"], ha="center", va="center", fontsize=7.4, fontweight="bold", color=C_TEXT)
    ax.text(14.24, 0.64, "$s^-$", ha="center", va="center", fontsize=8.4, fontweight="bold", color=C_CORAL_DARK)
    ax.text(14.24, 0.43, T["hard_neg"], ha="center", va="center", fontsize=7.0, color=C_SUBTEXT)
    ax.text(15.58, 0.64, "$s^+$", ha="center", va="center", fontsize=8.4, fontweight="bold", color=C_NAVY_DARK)
    ax.text(15.58, 0.43, T["pos_lbl"], ha="center", va="center", fontsize=7.0, color=C_SUBTEXT)

    # ==========================================================================
    # CROSS-MODULE CONNECTORS (ZERO OVERLAP, CLEAN ORTHOGONAL ROUTING)
    # ==========================================================================
    # 1. Shared GCN Encoder -> VETU (h_u and h_v)
    poly_arrow(ax, [(2.66, 4.20), (2.98, 4.20), (2.98, 6.46), (8.22, 6.46)], color=C_EDGE, lw=1.4, ms=9, zorder=6)
    ax.text(5.48, 6.57, "$\\mathbf{h}_u$", ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_TEXT,
            bbox=dict(facecolor=C_FRONT_BG, edgecolor="none", pad=1.2), zorder=7)

    poly_arrow(ax, [(2.66, 3.98), (3.12, 3.98), (3.12, 6.24), (8.22, 6.24)], color=C_EDGE, lw=1.4, ms=9, zorder=6)
    ax.text(5.48, 6.32, "$\\mathbf{h}_v$", ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_TEXT,
            bbox=dict(facecolor=C_FRONT_BG, edgecolor="none", pad=1.2), zorder=7)

    # 2. 1-Hop Overlap -> Z_0 (up to VETU), c_0 (down to RAVD), Unilateral C_10, C_01 (into SALC)
    ax.plot([2.66, 3.36], [2.74, 2.74], color=C_EDGE, lw=1.4, zorder=6)
    ax.text(3.01, 2.88, "$C_{11}\\!\\to\\!\\mathbf{Z}_0, c_0$", ha="center", va="center", fontsize=7.0, fontweight="bold", color=C_TEXT,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.6, alpha=0.88), zorder=7)

    poly_arrow(ax, [(3.36, 2.74), (3.36, 6.04), (8.22, 6.04)], color=C_EDGE, lw=1.25, ls="-", ms=8, zorder=5)
    ax.text(3.36, 3.55, "$\\mathbf{Z}_0$", ha="center", va="center", fontsize=8.0, fontweight="bold", color=C_TEXT,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.0), zorder=7)

    poly_arrow(ax, [(3.36, 2.74), (3.36, 0.94), (3.76, 0.94)], color=C_EDGE, lw=1.4, ms=9, zorder=6)
    ax.text(3.36, 1.54, "$c_0$", ha="center", va="center", fontsize=8.2, fontweight="bold", color=C_TEXT,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.0), zorder=7)

    arrow(ax, (2.66, 2.46), (3.74, 2.46), color=C_TEAL, lw=1.6, ms=10, zorder=6)
    ax.text(3.14, 2.21, T["unilat"], ha="center", va="center", fontsize=7.1, fontweight="bold", color=C_TEAL_DARK,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.5, alpha=0.88), zorder=7)

    # 3. SALC -> TVD & SALC -> VETU (branch at x=7.42 so label at x=7.84 has ZERO crossing)
    arrow(ax, (7.20, 3.61), (8.22, 3.61), color=C_EDGE, lw=1.5, ms=9, zorder=6)
    ax.text(7.84, 3.78, "$(\\mathbf{Z}_L, \\mathbf{Z}_R,$", ha="center", va="center", fontsize=7.1, fontweight="bold", color=C_TEXT)
    ax.text(7.84, 3.44, "$\\mathbf{Z}_L^{\\mathrm{anc}}, \\mathbf{Z}_R^{\\mathrm{anc}})$", ha="center", va="center", fontsize=7.1, fontweight="bold", color=C_TEXT)

    poly_arrow(ax, [(7.42, 3.61), (7.42, 5.64), (8.22, 5.64)], color=C_EDGE, lw=1.4, ms=9, zorder=6)
    ax.text(7.42, 4.90, "$(\\mathbf{Z}_L, \\mathbf{Z}_R)$", ha="center", va="center", fontsize=7.4, fontweight="bold", color=C_TEXT,
            bbox=dict(facecolor=C_FRONT_BG, edgecolor="none", pad=1.0), zorder=7)

    # 4. SALC -> RAVD (Anchor & Balance Stats, stops cleanly at top of RAVD pill with airy label in white gap)
    arrow(ax, (5.48, 2.38), (5.48, 1.89), color=C_TEAL, lw=1.55, ms=10, zorder=6)
    ax.text(5.60, 2.04, T["anchor_stats"], ha="left", va="center", fontsize=7.6, fontweight="bold", color=C_TEAL_DARK,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.7), zorder=7)

    # 5. RAVD MLP_gate -> 3 staggered vertical amber lines into TVD × gates
    poly_arrow(ax, [(10.78, 1.34), (11.18, 1.34), (11.18, 4.18)], color=C_GOLD, lw=1.45, ms=9, zorder=6)
    ax.text(11.31, 4.05, "$g_{\\mathrm{add}}$", ha="left", va="center", fontsize=7.4, fontweight="bold", color=C_GOLD_DARK, zorder=7)

    poly_arrow(ax, [(10.78, 1.22), (11.56, 1.22), (11.56, 3.46)], color=C_GOLD, lw=1.45, ms=9, zorder=6)
    ax.text(11.69, 3.31, "$g_{\\mathrm{cons}}$", ha="left", va="center", fontsize=7.4, fontweight="bold", color=C_GOLD_DARK, zorder=7)

    poly_arrow(ax, [(10.78, 1.10), (11.94, 1.10), (11.94, 2.60)], color=C_GOLD, lw=1.45, ms=9, zorder=6)
    ax.text(12.08, 2.50, "$g_{\\mathrm{asym}}$", ha="left", va="center", fontsize=7.4, fontweight="bold", color=C_GOLD_DARK, zorder=7)

    ax.text(11.56, 1.98, "$(g_{\\mathrm{add}}, g_{\\mathrm{cons}}, g_{\\mathrm{asym}})$",
            ha="center", va="center", fontsize=7.6, fontweight="bold", color=C_GOLD_DARK,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.0), zorder=7)

    # 6. RAVD MLP_res -> Stage 2 (+) scalar residual s_regime
    poly_arrow(ax, [(10.78, 0.655), (13.44, 0.655), (13.44, 4.44), (14.71, 4.44)], color=C_GOLD, lw=1.6, ms=10, zorder=6)
    ax.text(11.94, 0.83, T["scalar_res"], ha="center", va="center", fontsize=7.5, fontweight="bold", color=C_TEXT)
    ax.text(11.94, 0.51, "$s_{\\mathrm{regime}}$", ha="center", va="center", fontsize=8.0, fontweight="bold", color=C_GOLD_DARK)
    ax.text(14.18, 4.58, "$s_{\\mathrm{regime}}$", ha="center", va="center", fontsize=8.0, fontweight="bold", color=C_GOLD_DARK,
            bbox=dict(facecolor=C_NAVY_BG, edgecolor="none", pad=0.6), zorder=7)

    # 7. VETU -> Stage 1 (\tilde{h}_{uv})
    arrow(ax, (12.64, 5.96), (13.82, 5.96), color=C_EDGE, lw=1.55, ms=10, zorder=6)
    ax.text(13.10, 6.12, "$\\tilde{\\mathbf{h}}_{uv}$", ha="center", va="center", fontsize=8.8, fontweight="bold", color=C_TEXT)

    # 8. TVD (+) -> Stage 1 (H_cn)
    poly_arrow(ax, [(12.49, 3.61), (13.08, 3.61), (13.08, 5.62), (13.82, 5.62)], color=C_EDGE, lw=1.55, ms=10, zorder=6)
    ax.text(13.08, 4.80, "$\\mathbf{H}_{\\mathrm{cn}}$", ha="center", va="center", fontsize=8.8, fontweight="bold", color=C_TEXT,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.2), zorder=7)

    out_dir = OUT_EN if lang == "EN" else OUT_CN
    pdf_path = os.path.join(out_dir, "fig2_verincn_architecture.pdf")
    svg_path = os.path.join(out_dir, "fig2_verincn_architecture.svg")
    png_path = os.path.join(PREVIEW_DIR, f"fig2_verincn_architecture_{lang}.png")
    fig.savefig(pdf_path, format="pdf", bbox_inches="tight", pad_inches=0.06)
    fig.savefig(svg_path, format="svg", bbox_inches="tight", pad_inches=0.06)
    fig.savefig(png_path, format="png", dpi=220, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print(f"[OK] Saved {lang}: {pdf_path}, {svg_path}, {png_path}")

if __name__ == "__main__":
    draw_figure2("EN")
    draw_figure2("CN")
