import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch, Arc
import numpy as np

OUT_EN = "/working_dir/c_6477a21396129b47/artifacts/file_generation/ttl=63d/output/figures_EN"
OUT_CN = "/working_dir/c_6477a21396129b47/artifacts/file_generation/ttl=63d/output/figures_CN"
PREVIEW_DIR = "/working_dir/c_6477a21396129b47/artifacts/file_generation/ttl=63d/intermediate/fig2_preview"
os.makedirs(OUT_EN, exist_ok=True)
os.makedirs(OUT_CN, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)

# Register system Noto CJK & Liberation/Arial-like sans fonts
FONT_FILES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
REGISTERED_CJK = []
for fpath in FONT_FILES:
    if os.path.exists(fpath):
        try:
            font_manager.fontManager.addfont(fpath)
            fam = font_manager.FontProperties(fname=fpath).get_name()
            if "CJK" in fam or "Droid" in fam:
                if fam not in REGISTERED_CJK:
                    REGISTERED_CJK.append(fam)
        except Exception as e:
            print(f"[WARN] Font load failed for {fpath}: {e}")

# Exact specification color palette
C_TITLE      = "#1A202C"
C_SUBTITLE   = "#5A6573"
C_COL_HDR    = "#1E293B"
C_TEXT       = "#1E293B"
C_SUBTEXT    = "#475569"
C_MUTED      = "#64748B"
C_WIRE       = "#242C37"
C_DIVIDER    = "#E2E8F0"

# Left Column
C_HOST_BG    = "#F9F9FB"
C_HOST_BD    = "#929BA5"
C_HOST_BOX   = "#EEEEF3"
C_HOST_BOXBD = "#64748B"
C_NODE_NAVY  = "#23548E"
C_NODE_NEI   = "#D5DCE6"
C_NODE_EDGE  = "#334155"

# Center Top (Frontend)
C_FRONT_BG   = "#F8F9FB"
C_FRONT_BD   = "#8E99A8"
C_FRONT_TAG  = "#DFE4EC"

# Module 1: SALC
C_SALC_BG    = "#E6F4F2"
C_SALC_BD    = "#2E7D78"
C_SALC_TITLE = "#14534F"
C_SALC_IN_BG = "#F7FCFB"
C_SALC_IN_BD = "#658C8B"
C_TEAL       = "#1B7A6E"

# Module 3: VETU & Module 2: TVD
C_VETU_BG    = "#ECEEF4"
C_TVD_BG     = "#F0F3F8"
C_MOD_BD     = "#4C5E73"
C_BADGE_BG   = "#D5DCE6"

# TVD Streams
C_ADD_BG     = "#E7EBF3"
C_ADD_BD     = "#6B7A8C"
C_CONS_BG    = "#E4F2F0"
C_CONS_PILL  = "#CBE6E2"
C_SW_BG      = "#D7DFE9"
C_ASYM_BG    = "#FAE8E2"
C_ASYM_BD    = "#C8553D"
C_ASYM_TITLE = "#9B3423"
C_ASYM_PILL  = "#F4CFC5"

# Center Bottom (RAVD)
C_RAVD_BG    = "#FEF7E7"
C_RAVD_BD    = "#C68B2C"
C_RAVD_TAG   = "#FBEAD0"
C_RAVD_TXT   = "#8C5A14"
C_RAVD_IN_BD = "#D4A75B"
C_RAVD_STRIP = "#FDF0D5"
C_RAVD_MLP   = "#FDEBCD"
C_RAVD_BADGE = "#F5DBA8"

# Right Column (Readout & Margin Guard)
C_RO_BG      = "#EFF4FB"
C_RO_BD      = "#23548E"
C_RO_TAG     = "#D5E4F6"
C_RO_TAGBD   = "#3B679A"
C_RO_TITLE   = "#163A63"
C_RO_S1      = "#DCE8F5"
C_NAVY       = "#1D4E89"

C_MG_BG      = "#FEF2F0"
C_MG_TAG     = "#FADBD4"

def setup_fonts(lang="EN"):
    if lang == "CN":
        plt.rcParams["font.sans-serif"] = REGISTERED_CJK + ["Noto Sans CJK SC", "Noto Sans CJK JP", "Droid Sans Fallback", "DejaVu Sans"]
    else:
        plt.rcParams["font.sans-serif"] = ["Liberation Sans", "Arial", "Helvetica", "DejaVu Sans"]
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

def circle_node(ax, x, y, r, label="", fc="white", ec=C_WIRE, lw=1.3, fs=10, tc=C_WIRE, bold=True, italic=False, zorder=8):
    c = Circle((x, y), r, facecolor=fc, edgecolor=ec, linewidth=lw, zorder=zorder)
    ax.add_patch(c)
    if label:
        ax.text(x, y, label, ha="center", va="center", fontsize=fs, color=tc,
                fontweight=("bold" if bold else "normal"),
                style=("italic" if italic else "normal"), zorder=zorder+1)
    return c

def num_badge(ax, x, y, num_str, fc, r=0.125, fs=8.8, zorder=9):
    """Crisp native filled vector circle with centered bold white numeral (NO Unicode circled chars)."""
    c = Circle((x, y), r, facecolor=fc, edgecolor="none", zorder=zorder)
    ax.add_patch(c)
    ax.text(x, y - 0.005, num_str, ha="center", va="center", fontsize=fs, color="white", fontweight="bold", zorder=zorder+1)

def arrow(ax, p1, p2, color=C_WIRE, lw=1.45, ls="-", style="-|>", ms=10, rad=0.0, zorder=6):
    arr = FancyArrowPatch(
        p1, p2, arrowstyle=style, mutation_scale=ms,
        color=color, linewidth=lw, linestyle=ls,
        connectionstyle=f"arc3,rad={rad}", zorder=zorder
    )
    ax.add_patch(arr)
    return arr

def poly_arrow(ax, pts, color=C_WIRE, lw=1.45, ls="-", ms=10, zorder=6):
    if len(pts) > 2:
        xs = [p[0] for p in pts[:-1]]
        ys = [p[1] for p in pts[:-1]]
        ax.plot(xs, ys, color=color, lw=lw, ls=ls, solid_joinstyle="round", zorder=zorder)
    arrow(ax, pts[-2], pts[-1], color=color, lw=lw, ls=ls, ms=ms, zorder=zorder)

def draw_badge(ax, x, y, w, h, text, fc, ec, tc=C_TEXT, fs=7.8, r=0.06, lw=0.95, zorder=8):
    rbox(ax, x, y, w, h, fc=fc, ec=ec, lw=lw, r=r, zorder=zorder)
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fs, fontweight="bold", color=tc, zorder=zorder+1)

def draw_figure2(lang="EN"):
    setup_fonts(lang)
    # 16:9-ish wide proportion matching 1440 x 780 px (16.0 x 8.67 in)
    W, H = 16.0, 8.67
    fig = plt.figure(figsize=(W, H), dpi=300, facecolor="#FFFFFF")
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
            "salc_t1": "SALC: Zero-Traversal",
            "salc_t2": "3-Hop Anchoring & LOO",
            "salc_b1_t": "depth=0 Zero-Traversal Stats",
            "salc_b2_t": "LOO Debiasing (3 Active Scalars, 0-init)",
            "salc_b3_t": "Complementary Mass Split",
            "salc_b3_sub": "[exact mass conservation]",
            "unilat": "Unilateral\n$C_{10}, C_{01}$",
            "anchor_stats": "Anchor & Balance Stats",
            "vetu_title": "VETU: Cross-Side Endpoint Writeback",
            "tvd_title": "TVD: Anchor-Verified Tri-Stream Decoupling",
            "tvd_add": "Additive:",
            "tvd_cons": "Consonance:",
            "tvd_switch": "Switch: VeriNCN (soft) / VeriNCN-H (hard, $\\tau_{\\mathrm{anc}} = 0.25$)",
            "tvd_asym": "Asymmetry:",
            "back_tag_pre": "Backend Regime-Aware Modulation Layer (",
            "back_tag_post": "RAVD)",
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
        front_tag_w = 5.15
        back_tag_w  = 3.72
        ravd_badge_x = 6.50
        pill_w_ravd = 3.85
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
            "salc_t1": "SALC：零遍历 3-Hop",
            "salc_t2": "锚定与 LOO 去偏校准",
            "salc_b1_t": "depth=0 零遍历锚定统计",
            "salc_b2_t": "LOO 留一去偏 (3 个活跃标量, 零初始化)",
            "salc_b3_t": "互补锚定 / 非锚定质量划分",
            "salc_b3_sub": "[严格质量守恒]",
            "unilat": "单侧邻接\n$C_{10}, C_{01}$",
            "anchor_stats": "锚定与平衡统计量",
            "vetu_title": "VETU：对侧虚拟证据端点回写",
            "tvd_title": "TVD：锚定校验的三流向量解耦",
            "tvd_add": "加性流：",
            "tvd_cons": "共鸣流：",
            "tvd_switch": "模式：VeriNCN (软门控) / VeriNCN-H (硬阈值 $\\tau_{\\mathrm{anc}} = 0.25$)",
            "tvd_asym": "失衡流：",
            "back_tag_pre": "后端状态感知调节层 (",
            "back_tag_post": "RAVD)",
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
        front_tag_w = 4.35
        back_tag_w  = 2.52
        ravd_badge_x = 5.30
        pill_w_ravd = 3.70

    # ==========================================================================
    # HEADER & COLUMN DIVIDERS
    # ==========================================================================
    ax.text(W/2, 8.32, T["title"], ha="center", va="center", fontsize=18.5, fontweight="bold", color=C_TITLE)
    ax.text(W/2, 7.98, T["subtitle"], ha="center", va="center", fontsize=10.5, color=C_SUBTITLE)

    # 3 Column Headers (Left ~18%, Center ~60%, Right ~22%)
    ax.text(1.48, 7.36, T["col1"], ha="center", va="center", fontsize=11.8, fontweight="bold", color=C_COL_HDR)
    ax.text(7.92, 7.42, T["col2"], ha="center", va="center", fontsize=12.0, fontweight="bold", color=C_COL_HDR)
    ax.text(14.34, 7.36, T["col3"], ha="center", va="center", fontsize=11.8, fontweight="bold", color=C_COL_HDR)

    ax.plot([2.96, 2.96], [0.24, 7.62], color=C_DIVIDER, lw=1.0, zorder=1)
    ax.plot([12.76, 12.76], [0.24, 7.62], color=C_DIVIDER, lw=1.0, zorder=1)

    # ==========================================================================
    # COLUMN 1: INPUT & UNCHANGED OUTER HOST (x = 0.24 .. 2.72)
    # ==========================================================================
    rbox(ax, 0.24, 1.96, 2.48, 4.92, fc=C_HOST_BG, ec=C_HOST_BD, lw=1.2, r=0.14, ls="--", zorder=1)

    # 1a. Visible Graph G- & Query (u, v)
    rbox(ax, 0.42, 4.86, 2.12, 1.80, fc="#FFFFFF", ec=C_HOST_BOXBD, lw=1.15, r=0.10, zorder=2)
    ax.text(1.48, 6.37, T["vis_graph"], ha="center", va="center", fontsize=9.4, fontweight="bold", color=C_TEXT, zorder=4)

    gu   = (1.25, 5.68)
    gv   = (1.72, 5.30)
    gc11 = (0.93, 5.95)
    gc10 = (1.82, 5.88)
    gc01 = (1.04, 5.20)
    gext = (2.06, 5.60)
    for p1, p2 in [(gu, gc11), (gv, gc11), (gu, gc10), (gu, gc01), (gv, gc01), (gv, gext), (gc10, gext)]:
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=C_NODE_EDGE, lw=1.35, zorder=3)
    ax.plot([gu[0], gv[0]], [gu[1], gv[1]], color=C_NODE_NAVY, lw=1.7, ls="--", zorder=4)
    circle_node(ax, *gu,   0.135, "u", fc=C_NODE_NAVY, ec="#163A63", lw=1.2, fs=9.4, tc="white", italic=True, zorder=6)
    circle_node(ax, *gv,   0.135, "v", fc=C_NODE_NAVY, ec="#163A63", lw=1.2, fs=9.4, tc="white", italic=True, zorder=6)
    for pt in [gc11, gc10, gc01, gext]:
        circle_node(ax, *pt, 0.082, "", fc=C_NODE_NEI, ec=C_SUBTEXT, lw=1.05, zorder=5)
    ax.text(0.76, 5.66, "$C_{11}$", ha="center", va="center", fontsize=8.4, fontweight="bold", color=C_TEXT)
    ax.text(2.16, 5.88, "$C_{10}$", ha="center", va="center", fontsize=8.4, fontweight="bold", color=C_TEXT)
    ax.text(2.10, 5.15, "$C_{01}$", ha="center", va="center", fontsize=8.4, fontweight="bold", color=C_TEXT)

    # 1b. Shared GCN Encoder
    rbox(ax, 0.42, 3.60, 2.12, 0.80, fc=C_HOST_BOX, ec=C_HOST_BOXBD, lw=1.1, r=0.10, zorder=2)
    ax.text(1.48, 4.10, T["gcn"], ha="center", va="center", fontsize=9.2, fontweight="bold", color=C_TEXT, zorder=4)
    ax.text(1.48, 3.80, T["gcn_sub"], ha="center", va="center", fontsize=8.0, color=C_SUBTEXT, zorder=4)

    # 1c. 1-Hop Overlap
    rbox(ax, 0.42, 2.14, 2.12, 0.80, fc=C_HOST_BOX, ec=C_HOST_BOXBD, lw=1.1, r=0.10, zorder=2)
    ax.text(1.48, 2.64, T["ovlp"], ha="center", va="center", fontsize=9.2, fontweight="bold", color=C_TEXT, zorder=4)
    ax.text(1.48, 2.34, T["ovlp_sub"], ha="center", va="center", fontsize=8.2, color=C_SUBTEXT, zorder=4)

    arrow(ax, (1.48, 4.86), (1.48, 4.42), color=C_WIRE, lw=1.45, ms=9)
    arrow(ax, (1.48, 3.60), (1.48, 2.96), color=C_WIRE, lw=1.45, ms=9)
    ax.text(1.56, 3.28, "$\\mathbf{H}, \\mathbf{X}_{\\mathrm{proj}}$", ha="left", va="center", fontsize=8.6, fontweight="bold", color=C_TEXT)

    # ==========================================================================
    # COLUMN 2A: FRONTEND EVIDENCE-CONSTRUCTION LAYER (x = 3.38 .. 12.40)
    # ==========================================================================
    rbox(ax, 3.38, 2.16, 9.02, 4.88, fc=C_FRONT_BG, ec=C_FRONT_BD, lw=1.25, r=0.14, zorder=1)
    draw_badge(ax, 3.58, 6.86, front_tag_w, 0.36, T["front_tag"], fc=C_FRONT_TAG, ec=C_FRONT_BD, tc=C_TEXT, fs=9.2, r=0.08, lw=1.1, zorder=7)

    # --- [1] SALC (compact top=5.32 so h_u, h_v, Z_0 run cleanly above it!) ---
    rbox(ax, 3.58, 2.34, 3.36, 2.98, fc=C_SALC_BG, ec=C_SALC_BD, lw=1.4, r=0.12, zorder=2)
    # Native vector teal circle "1" + title
    num_badge(ax, 3.84, 5.06, "1", fc=C_TEAL, r=0.125, fs=8.8, zorder=8)
    ax.text(4.06, 5.11, T["salc_t1"], ha="left", va="center", fontsize=9.6, fontweight="bold", color=C_SALC_TITLE, zorder=4)
    ax.text(4.06, 4.89, T["salc_t2"], ha="left", va="center", fontsize=9.6, fontweight="bold", color=C_SALC_TITLE, zorder=4)

    # Sub-box 1: depth=0
    rbox(ax, 3.72, 4.18, 3.08, 0.56, fc=C_SALC_IN_BG, ec=C_SALC_IN_BD, lw=1.0, r=0.08, zorder=3)
    ax.text(5.26, 4.58, T["salc_b1_t"], ha="center", va="center", fontsize=8.2, fontweight="bold", color=C_TEXT, zorder=4)
    ax.text(5.26, 4.33, "$c_e = |\\mathcal{N}(v)\\cap\\mathcal{N}(w)\\setminus\\{u\\}|,\\;\\; a_e = 1 - \\exp(-c_e)$",
            ha="center", va="center", fontsize=8.3, color=C_TEXT, zorder=4)

    # Sub-box 2: LOO Debiasing
    rbox(ax, 3.72, 3.28, 3.08, 0.80, fc=C_SALC_IN_BG, ec=C_SALC_IN_BD, lw=1.0, r=0.08, zorder=3)
    ax.text(5.26, 3.94, T["salc_b2_t"], ha="center", va="center", fontsize=8.2, fontweight="bold", color=C_TEXT, zorder=4)
    ax.text(5.26, 3.69, "$\\tilde{\\ell}_e = \\ell_e + \\alpha_{\\mathrm{topo}}\\log(1+c_e) + \\gamma_{\\mathrm{rel}}\\,\\mathrm{rel}_e$",
            ha="center", va="center", fontsize=8.3, color=C_TEXT, zorder=4)
    ax.text(5.26, 3.44, "$+\\;\\gamma_{\\mathrm{cos}}(1 - a_e)\\,\\mathrm{rel}_e^{\\mathrm{cos}}$",
            ha="center", va="center", fontsize=8.3, color=C_TEXT, zorder=4)

    # Sub-box 3: Complementary Mass Split (STACKED VERTICALLY ON TWO SEPARATE LINES!)
    rbox(ax, 3.72, 2.44, 3.08, 0.76, fc=C_SALC_IN_BG, ec=C_SALC_IN_BD, lw=1.0, r=0.08, zorder=3)
    ax.text(5.26, 3.08, T["salc_b3_t"], ha="center", va="center", fontsize=8.2, fontweight="bold", color=C_TEXT, zorder=4)
    ax.text(5.26, 2.88, "$\\hat{p}_e^{\\mathrm{anc}} = p_e \\cdot a_e$", ha="center", va="center", fontsize=8.6, fontweight="bold", color=C_TEAL, zorder=4)
    ax.text(5.26, 2.69, "$\\hat{p}_e^{\\mathrm{unanc}} = p_e \\cdot (1 - a_e)$", ha="center", va="center", fontsize=8.4, color=C_SUBTEXT, zorder=4)
    ax.text(5.26, 2.52, T["salc_b3_sub"], ha="center", va="center", fontsize=7.4, color=C_MUTED, zorder=4)

    # --- [3] VETU (top-right, #ECEEF4 fill, strictly aligned h_u=6.20, h_v=5.62) ---
    rbox(ax, 7.90, 5.14, 4.30, 1.56, fc=C_VETU_BG, ec=C_MOD_BD, lw=1.3, r=0.12, zorder=2)
    num_badge(ax, 8.12, 6.48, "3", fc=C_NAVY, r=0.115, fs=8.5, zorder=8)
    ax.text(8.30, 6.48, T["vetu_title"], ha="left", va="center", fontsize=9.4, fontweight="bold", color=C_TEXT, zorder=4)
    draw_badge(ax, 11.58, 6.37, 0.50, 0.22, "0-init", fc=C_BADGE_BG, ec=C_HOST_BOXBD, tc=C_TEXT, fs=7.5, r=0.05, zorder=5)

    # VETU top row (y = 6.12)
    y_hu = 6.12
    ax.text(8.16, y_hu, "$\\mathbf{h}_u$", ha="center", va="center", fontsize=9.8, fontweight="bold", color=C_TEXT, zorder=5)
    arrow(ax, (8.36, y_hu), (9.04, y_hu), color=C_WIRE, lw=1.45, ms=9)
    circle_node(ax, 9.20, y_hu, 0.145, "$\\times$", fc=C_BADGE_BG, ec=C_WIRE, lw=1.2, fs=10.5, zorder=6)
    ax.text(9.20, y_hu - 0.27, "$[1 + \\tanh(g_u(\\mathbf{Z}_0 + \\mathbf{Z}_R))]$", ha="center", va="center", fontsize=7.5, color=C_TEXT, zorder=5)
    arrow(ax, (9.36, y_hu), (10.00, y_hu), color=C_WIRE, lw=1.45, ms=9)
    ax.text(10.18, y_hu, "$\\tilde{\\mathbf{h}}_u$", ha="center", va="center", fontsize=10.0, fontweight="bold", color=C_TEXT, zorder=5)

    # VETU bottom row (y = 5.54)
    y_hv = 5.54
    ax.text(8.16, y_hv, "$\\mathbf{h}_v$", ha="center", va="center", fontsize=9.8, fontweight="bold", color=C_TEXT, zorder=5)
    arrow(ax, (8.36, y_hv), (9.04, y_hv), color=C_WIRE, lw=1.45, ms=9)
    circle_node(ax, 9.20, y_hv, 0.145, "$\\times$", fc=C_BADGE_BG, ec=C_WIRE, lw=1.2, fs=10.5, zorder=6)
    ax.text(9.20, y_hv - 0.27, "$[1 + \\tanh(g_v(\\mathbf{Z}_0 + \\mathbf{Z}_L))]$", ha="center", va="center", fontsize=7.5, color=C_TEXT, zorder=5)
    arrow(ax, (9.36, y_hv), (10.00, y_hv), color=C_WIRE, lw=1.45, ms=9)
    ax.text(10.18, y_hv, "$\\tilde{\\mathbf{h}}_v$", ha="center", va="center", fontsize=10.0, fontweight="bold", color=C_TEXT, zorder=5)

    p_had = (10.80, 5.83)
    poly_arrow(ax, [(10.36, y_hu), (10.80, y_hu), (10.80, p_had[1]+0.16)], color=C_WIRE, lw=1.4, ms=8)
    poly_arrow(ax, [(10.36, y_hv), (10.80, y_hv), (10.80, p_had[1]-0.16)], color=C_WIRE, lw=1.4, ms=8)
    circle_node(ax, p_had[0], p_had[1], 0.15, "$\\odot$", fc="#FFFFFF", ec=C_WIRE, lw=1.35, fs=11.5, zorder=6)
    ax.text(11.56, p_had[1], "$\\tilde{\\mathbf{h}}_{uv} = \\tilde{\\mathbf{h}}_u \\odot \\tilde{\\mathbf{h}}_v$",
            ha="center", va="center", fontsize=8.8, fontweight="bold", color=C_TEXT, zorder=5)

    # --- [2] TVD (bottom-right, #F0F3F8 fill) ---
    rbox(ax, 7.90, 2.34, 4.30, 2.60, fc=C_TVD_BG, ec=C_MOD_BD, lw=1.3, r=0.12, zorder=2)
    num_badge(ax, 8.12, 4.74, "2", fc=C_NAVY, r=0.115, fs=8.5, zorder=8)
    ax.text(8.30, 4.74, T["tvd_title"], ha="left", va="center", fontsize=9.4, fontweight="bold", color=C_TEXT, zorder=4)

    # Row 1: Additive
    rbox(ax, 8.04, 4.02, 2.42, 0.52, fc=C_ADD_BG, ec=C_ADD_BD, lw=1.1, r=0.08, zorder=3)
    ax.text(8.15, 4.39, T["tvd_add"], ha="left", va="center", fontsize=8.2, fontweight="bold", color=C_TEXT, zorder=4)
    ax.text(8.15, 4.16, "$\\mathbf{Z}_{\\mathrm{add}} = \\mathbf{Z}_L + \\mathbf{Z}_R$", ha="left", va="center", fontsize=8.4, fontweight="bold", color=C_TEXT, zorder=4)

    # Row 2: Consonance
    rbox(ax, 8.04, 3.24, 2.42, 0.66, fc=C_CONS_BG, ec=C_TEAL, lw=1.1, r=0.08, zorder=3)
    ax.text(8.15, 3.74, T["tvd_cons"], ha="left", va="center", fontsize=8.2, fontweight="bold", color=C_SALC_TITLE, zorder=4)
    draw_badge(ax, 9.52, 3.63, 0.88, 0.21, "$P_{\\mathrm{cons}}$ (0-init)", fc=C_CONS_PILL, ec=C_TEAL, tc=C_SALC_TITLE, fs=6.6, r=0.04, zorder=5)
    ax.text(8.15, 3.43, "$\\mathbf{Z}_{\\mathrm{cons}} = \\mathrm{LN}(\\mathbf{Z}_L)\\!\\odot\\!\\mathrm{LN}(\\mathbf{Z}_R)\\cdot w_{\\mathrm{bridge}}\\,(+\\,\\mathbb{I}_H\\mathbf{Z}_{\\mathrm{cons}}^{\\mathrm{anc}})$",
            ha="left", va="center", fontsize=6.45, color=C_TEXT, zorder=4)
    # Switch badge underneath Consonance
    rbox(ax, 8.04, 3.02, 2.42, 0.18, fc=C_SW_BG, ec="none", lw=0, r=0.04, zorder=3)
    ax.text(9.25, 3.11, T["tvd_switch"], ha="center", va="center", fontsize=6.35, fontweight="bold", color=C_NODE_EDGE, zorder=4)

    # Row 3: Asymmetry
    rbox(ax, 8.04, 2.44, 2.42, 0.50, fc=C_ASYM_BG, ec=C_ASYM_BD, lw=1.1, r=0.08, zorder=3)
    ax.text(8.15, 2.80, T["tvd_asym"], ha="left", va="center", fontsize=8.2, fontweight="bold", color=C_ASYM_TITLE, zorder=4)
    draw_badge(ax, 9.52, 2.70, 0.88, 0.20, "$P_{\\mathrm{asym}}$ (0-init)", fc=C_ASYM_PILL, ec=C_ASYM_BD, tc=C_ASYM_TITLE, fs=6.6, r=0.04, zorder=5)
    ax.text(8.15, 2.57, "$\\mathbf{Z}_{\\mathrm{asym}} = |\\mathbf{Z}_L - \\mathbf{Z}_R|$", ha="left", va="center", fontsize=8.4, fontweight="bold", color=C_TEXT, zorder=4)

    # Staggered × circles and + circle in TVD
    p_x_add  = (10.78, 4.28)
    p_x_cons = (11.15, 3.57)
    p_x_asym = (11.52, 2.69)
    p_tvd_p  = (11.92, 3.57)

    arrow(ax, (10.46, 4.28), (p_x_add[0]-0.14,  4.28), color=C_ADD_BD,  lw=1.5, ms=9)
    arrow(ax, (10.46, 3.57), (p_x_cons[0]-0.14, 3.57), color=C_TEAL,    lw=1.5, ms=9)
    arrow(ax, (10.46, 2.69), (p_x_asym[0]-0.14, 2.69), color=C_ASYM_BD, lw=1.5, ms=9)

    circle_node(ax, *p_x_add,  0.135, "$\\times$", fc=C_ADD_BG,  ec=C_ADD_BD,  lw=1.25, fs=10, tc=C_TEXT,       zorder=7)
    circle_node(ax, *p_x_cons, 0.135, "$\\times$", fc=C_CONS_BG, ec=C_TEAL,    lw=1.25, fs=10, tc=C_SALC_TITLE, zorder=7)
    circle_node(ax, *p_x_asym, 0.135, "$\\times$", fc=C_ASYM_BG, ec=C_ASYM_BD, lw=1.25, fs=10, tc=C_ASYM_TITLE, zorder=7)
    circle_node(ax, *p_tvd_p,  0.145, "+",         fc="#FFFFFF", ec=C_WIRE,    lw=1.4,  fs=11.5, tc=C_WIRE,     zorder=7)

    poly_arrow(ax, [(p_x_add[0]+0.135, 4.28), (p_tvd_p[0], 4.28), (p_tvd_p[0], p_tvd_p[1]+0.155)], color=C_ADD_BD, lw=1.5, ms=9)
    ax.text(11.46, 4.44, "$\\mathrm{xcnlin}(\\mathbf{Z}_0 + \\cdot)$", ha="center", va="center", fontsize=7.4, fontweight="bold", color=C_TEXT, zorder=6)
    ax.text(12.05, 3.92, "+", ha="center", va="center", fontsize=9.5, fontweight="bold", color=C_SUBTEXT, zorder=6)

    arrow(ax, (p_x_cons[0]+0.135, 3.57), (p_tvd_p[0]-0.155, 3.57), color=C_TEAL, lw=1.5, ms=9)
    ax.text(11.63, 3.71, "+", ha="center", va="center", fontsize=9.5, fontweight="bold", color=C_TEAL, zorder=6)

    poly_arrow(ax, [(p_x_asym[0]+0.135, 2.69), (p_tvd_p[0], 2.69), (p_tvd_p[0], p_tvd_p[1]-0.155)], color=C_ASYM_BD, lw=1.5, ms=9)
    ax.text(12.05, 3.22, "$-$", ha="center", va="center", fontsize=10.5, fontweight="bold", color=C_ASYM_BD, zorder=6)

    # ==========================================================================
    # COLUMN 2B: BACKEND REGIME-AWARE MODULATION LAYER ([4] RAVD)
    # ==========================================================================
    rbox(ax, 3.38, 0.24, 9.02, 1.48, fc=C_RAVD_BG, ec=C_RAVD_BD, lw=1.4, r=0.14, zorder=1)
    # Header pill with native amber-brown vector circle "4"
    rbox(ax, 3.58, 1.54, back_tag_w, 0.34, fc=C_RAVD_TAG, ec=C_RAVD_BD, lw=1.1, r=0.08, zorder=7)
    ax.text(3.72, 1.71, T["back_tag_pre"], ha="left", va="center", fontsize=9.0, fontweight="bold", color=C_RAVD_TXT, zorder=8)
    num_badge(ax, ravd_badge_x, 1.71, "4", fc=C_RAVD_TXT, r=0.105, fs=7.8, zorder=9)
    ax.text(ravd_badge_x + 0.14, 1.71, T["back_tag_post"], ha="left", va="center", fontsize=9.0, fontweight="bold", color=C_RAVD_TXT, zorder=8)

    # Left white box: 8D Descriptor
    rbox(ax, 3.58, 0.39, 5.14, 1.02, fc="#FFFFFF", ec=C_RAVD_IN_BD, lw=1.1, r=0.09, zorder=2)
    ax.text(3.73, 1.23, T["ravd_title"], ha="left", va="center", fontsize=9.0, fontweight="bold", color=C_TEXT, zorder=4)
    draw_badge(ax, 3.73, 0.87, pill_w_ravd, 0.24, T["ravd_pill"], fc=C_RAVD_STRIP, ec="none", tc=C_RAVD_TXT, fs=7.9, r=0.05, lw=0, zorder=4)
    ax.text(3.73, 0.60, "$[\\,\\mathbb{I}[c_0\\!=\\!0],\\;\\log(1\\!+\\!c_0),\\;\\log(1\\!+\\!m_{\\mathrm{anc}}),\\;\\mathrm{asym}_m,\\;\\mathrm{bal}_m,\\;\\log(1\\!+\\!a),\\;r_{\\mathrm{anc}}\\;\\,|\\;\\,\\cos(\\mathbf{Z}_L,\\mathbf{Z}_R)\\cdot w_{\\mathrm{bridge}}\\,]$",
            ha="left", va="center", fontsize=7.4, color=C_TEXT, zorder=4)

    # Right two MLP boxes with clean non-overlapping 0-init badges flush top-right inside/aligned
    rbox(ax, 9.10, 0.96, 1.32, 0.46, fc=C_RAVD_MLP, ec=C_RAVD_BD, lw=1.15, r=0.08, zorder=3)
    ax.text(9.72, 1.15, "$\\mathrm{MLP}_{\\mathrm{gate}}(\\boldsymbol{\\phi}_q)$", ha="center", va="center", fontsize=8.6, fontweight="bold", color=C_TEXT, zorder=5)
    draw_badge(ax, 9.96, 1.32, 0.44, 0.19, "0-init", fc=C_RAVD_BADGE, ec=C_RAVD_BD, tc=C_RAVD_TXT, fs=6.6, r=0.04, lw=0.85, zorder=6)

    rbox(ax, 9.10, 0.39, 1.32, 0.46, fc=C_RAVD_MLP, ec=C_RAVD_BD, lw=1.15, r=0.08, zorder=3)
    ax.text(9.72, 0.58, "$\\mathrm{MLP}_{\\mathrm{res}}(\\boldsymbol{\\phi}_q)$", ha="center", va="center", fontsize=8.6, fontweight="bold", color=C_TEXT, zorder=5)
    draw_badge(ax, 9.96, 0.75, 0.44, 0.19, "0-init", fc=C_RAVD_BADGE, ec=C_RAVD_BD, tc=C_RAVD_TXT, fs=6.6, r=0.04, lw=0.85, zorder=6)

    arrow(ax, (8.72, 1.18), (9.08, 1.18), color=C_RAVD_BD, lw=1.5, ms=9)
    arrow(ax, (8.72, 0.62), (9.08, 0.62), color=C_RAVD_BD, lw=1.5, ms=9)

    # ==========================================================================
    # COLUMN 3: TWO-STAGE READOUT & MARGIN GUARD (x = 13.08 .. 15.74)
    # ==========================================================================
    rbox(ax, 13.08, 2.94, 2.66, 3.80, fc=C_RO_BG, ec=C_RO_BD, lw=1.4, r=0.14, zorder=1)
    draw_badge(ax, 13.52, 6.56, 1.78, 0.35, T["readout_tag"], fc=C_RO_TAG, ec=C_RO_TAGBD, tc=C_RO_TITLE, fs=9.2, r=0.08, lw=1.1, zorder=7)

    # Stage 1: Vector Fusion
    rbox(ax, 13.28, 5.20, 2.26, 1.16, fc=C_RO_S1, ec=C_RO_TAGBD, lw=1.15, r=0.10, zorder=2)
    ax.text(14.41, 6.13, T["stage1_t"], ha="center", va="center", fontsize=9.0, fontweight="bold", color=C_RO_TITLE, zorder=4)
    ax.text(14.41, 5.76, "$\\mathrm{xijlin}(\\tilde{\\mathbf{h}}_{uv}) + \\beta \\cdot \\mathbf{H}_{\\mathrm{cn}}$",
            ha="center", va="center", fontsize=8.8, fontweight="bold", color=C_TEXT, zorder=4)
    ax.text(14.41, 5.42, "$\\mathrm{lin}(\\cdot) \\rightarrow s_{\\mathrm{vec}}$",
            ha="center", va="center", fontsize=8.8, fontweight="bold", color=C_TEXT, zorder=4)

    # Stage 2: Scalar Calibration (+)
    p_s2 = (14.41, 4.32)
    arrow(ax, (14.41, 5.20), (14.41, p_s2[1]+0.21), color=C_RO_BD, lw=1.65, ms=10)
    circle_node(ax, *p_s2, 0.19, "+", fc="#FFFFFF", ec=C_RO_BD, lw=1.6, fs=13.5, tc=C_RO_TITLE, zorder=7)
    ax.text(14.70, 4.32, T["stage2_t"], ha="left", va="center", fontsize=8.4, fontweight="bold", color=C_TEXT, zorder=5)

    # Final Link Score pill
    arrow(ax, (14.41, p_s2[1]-0.20), (14.41, 3.74), color=C_RO_BD, lw=1.65, ms=10)
    rbox(ax, 13.28, 3.14, 2.26, 0.56, fc=C_NAVY, ec="#12345E", lw=1.2, r=0.12, zorder=4)
    ax.text(14.41, 3.42, T["final_score"], ha="center", va="center", fontsize=9.2, fontweight="bold", color="#FFFFFF", zorder=5)

    # Bottom Card: Training-Only Margin Guard
    rbox(ax, 13.08, 0.24, 2.66, 2.32, fc=C_MG_BG, ec=C_ASYM_BD, lw=1.3, r=0.14, ls="--", zorder=1)
    draw_badge(ax, 13.26, 2.39, 2.30, 0.34, T["margin_tag"], fc=C_MG_TAG, ec=C_ASYM_BD, tc=C_ASYM_TITLE, fs=8.7, r=0.08, lw=1.1, zorder=7)

    ax.text(14.41, 2.02, "$\\mathcal{L} = \\mathcal{L}_{\\mathrm{BCE}} + \\mu \\cdot \\mathcal{L}_{\\mathrm{margin}}$",
            ha="center", va="center", fontsize=9.8, fontweight="bold", color=C_TEXT, zorder=4)
    ax.text(14.41, 1.50, T["margin_sub"], ha="center", va="center", fontsize=7.9, color=C_SUBTEXT, zorder=4)

    y_ax = 0.84
    arrow(ax, (13.24, y_ax), (15.58, y_ax), color=C_SUBTEXT, lw=1.35, ms=9, zorder=3)
    for xdot in [13.48, 13.70, 13.92]:
        circle_node(ax, xdot, y_ax, 0.068, "", fc=C_ASYM_BD, ec=C_ASYM_TITLE, lw=0.85, zorder=5)
    for xdot, fc_d in [(14.88, C_TEAL), (15.10, C_NAVY), (15.32, C_NAVY)]:
        circle_node(ax, xdot, y_ax, 0.068, "", fc=fc_d, ec=C_WIRE, lw=0.85, zorder=5)
    ax.plot([14.03, 14.03], [0.70, 1.09], color=C_MUTED, lw=1.0, ls="--", zorder=4)
    ax.plot([14.77, 14.77], [0.70, 1.09], color=C_MUTED, lw=1.0, ls="--", zorder=4)
    arrow(ax, (14.03, 1.03), (14.77, 1.03), color=C_TEXT, lw=1.15, style="<|-|>", ms=7, zorder=5)
    ax.text(14.40, 1.16, T["margin_lbl"], ha="center", va="center", fontsize=7.9, fontweight="bold", color=C_TEXT)
    ax.text(13.70, 0.62, "$s^-$", ha="center", va="center", fontsize=8.8, fontweight="bold", color=C_ASYM_TITLE)
    ax.text(13.70, 0.40, T["hard_neg"], ha="center", va="center", fontsize=7.4, color=C_SUBTEXT)
    ax.text(15.10, 0.62, "$s^+$", ha="center", va="center", fontsize=8.8, fontweight="bold", color=C_NAVY)
    ax.text(15.10, 0.40, T["pos_lbl"], ha="center", va="center", fontsize=7.4, color=C_SUBTEXT)

    # ==========================================================================
    # CROSS-MODULE CONNECTORS (STRICT ROW ALIGNMENT, LINE-JUMP BRIDGE, WHITE PILLS)
    # ==========================================================================
    # 1. Shared GCN Encoder -> VETU: strictly aligned horizontally with h_u (y=6.12) and h_v (y=5.54)!
    poly_arrow(ax, [(2.54, 4.14), (2.82, 4.14), (2.82, y_hu), (7.88, y_hu)], color=C_NODE_NAVY, lw=1.5, ms=9, zorder=6)
    ax.text(5.26, y_hu, "$\\mathbf{h}_u$", ha="center", va="center", fontsize=9.0, fontweight="bold", color=C_TEXT,
            bbox=dict(facecolor="#FFFFFF", edgecolor="none", pad=1.8), zorder=8)

    poly_arrow(ax, [(2.54, 3.90), (2.98, 3.90), (2.98, y_hv), (7.88, y_hv)], color=C_NODE_NAVY, lw=1.5, ms=9, zorder=6)
    ax.text(5.26, y_hv, "$\\mathbf{h}_v$", ha="center", va="center", fontsize=9.0, fontweight="bold", color=C_TEXT,
            bbox=dict(facecolor="#FFFFFF", edgecolor="none", pad=1.8), zorder=8)

    # 2. 1-Hop Overlap -> C_11 -> Z_0, c_0 (splits outside SALC at x=3.18)
    x_z0 = 3.18
    y_c11 = 2.74
    y_teal = 2.46
    ax.plot([2.54, x_z0], [y_c11, y_c11], color=C_WIRE, lw=1.45, zorder=6)
    ax.text(2.86, y_c11 + 0.16, "$C_{11}\\!\\to\\!\\mathbf{Z}_0, c_0$", ha="center", va="center", fontsize=7.3, fontweight="bold", color=C_TEXT,
            bbox=dict(facecolor="#FFFFFF", edgecolor="none", pad=1.0), zorder=8)

    # Upward branch Z_0: runs up outside SALC, turns right cleanly at y=5.39 (between SALC top=5.32 and h_v=5.54),
    # and branches at x=7.56 to feed BOTH VETU (side/bottom at y=5.39) AND TVD (down to y=4.34)!
    y_z0_corr = 5.39
    x_z0_split = 7.56
    ax.plot([x_z0, x_z0, x_z0_split], [y_c11, y_z0_corr, y_z0_corr], color=C_WIRE, lw=1.35, zorder=6)
    # Branch 1 -> VETU
    arrow(ax, (x_z0_split, y_z0_corr), (7.88, y_z0_corr), color=C_WIRE, lw=1.35, ms=8, zorder=6)
    # Branch 2 -> TVD (Additive / xcnlin(Z_0 + ·))
    poly_arrow(ax, [(x_z0_split, y_z0_corr), (x_z0_split, 4.34), (7.88, 4.34)], color=C_WIRE, lw=1.35, ms=8, zorder=6)
    ax.text(x_z0, 3.55, "$\\mathbf{Z}_0$", ha="center", va="center", fontsize=8.8, fontweight="bold", color=C_TEXT,
            bbox=dict(facecolor="#FFFFFF", edgecolor="none", pad=1.8), zorder=8)

    # Downward branch c_0 with SEMICIRCULAR LINE-JUMP BRIDGE over the horizontal teal wire at (x_z0, y_teal)!
    r_jump = 0.085
    ax.plot([x_z0, x_z0], [y_c11, y_teal + r_jump], color=C_WIRE, lw=1.45, zorder=6)
    jump_arc = Arc((x_z0, y_teal), width=2*r_jump, height=2*r_jump, angle=0, theta1=-90, theta2=90,
                   color=C_WIRE, lw=1.45, zorder=7)
    ax.add_patch(jump_arc)
    poly_arrow(ax, [(x_z0, y_teal - r_jump), (x_z0, 0.90), (3.56, 0.90)], color=C_WIRE, lw=1.45, ms=9, zorder=6)
    ax.text(x_z0, 1.50, "$c_0$", ha="center", va="center", fontsize=8.8, fontweight="bold", color=C_TEXT,
            bbox=dict(facecolor="#FFFFFF", edgecolor="none", pad=1.8), zorder=8)

    # Bottom teal wire: Unilateral C_10, C_01 straight horizontally into SALC
    arrow(ax, (2.54, y_teal), (3.56, y_teal), color=C_TEAL, lw=1.65, ms=10, zorder=5)
    ax.text(2.84, y_teal - 0.25, T["unilat"], ha="center", va="center", fontsize=7.5, fontweight="bold", color=C_SALC_TITLE,
            bbox=dict(facecolor="#FFFFFF", edgecolor="none", pad=1.0), zorder=8)

    # 3. SALC Outputs: ONE single trunk exiting right of bottom box (y=2.84), splitting into:
    # (i) horizontal wire (Z_L, Z_R, Z_L^anc, Z_R^anc) -> TVD (y=3.57)
    # (ii) upward wire (Z_L, Z_R) -> VETU bottom/modulation inputs (y=5.24)
    x_salc_split = 7.24
    ax.plot([6.94, x_salc_split], [2.84, 2.84], color=C_WIRE, lw=1.5, zorder=6)
    # Branch to TVD
    poly_arrow(ax, [(x_salc_split, 2.84), (x_salc_split, 3.57), (7.88, 3.57)], color=C_WIRE, lw=1.5, ms=9, zorder=6)
    ax.text(7.55, 3.80, "$(\\mathbf{Z}_L, \\mathbf{Z}_R,$", ha="center", va="center", fontsize=7.3, fontweight="bold", color=C_TEXT,
            bbox=dict(facecolor=C_FRONT_BG, edgecolor="none", pad=0.8), zorder=8)
    ax.text(7.55, 3.35, "$\\mathbf{Z}_L^{\\mathrm{anc}}, \\mathbf{Z}_R^{\\mathrm{anc}})$", ha="center", va="center", fontsize=7.3, fontweight="bold", color=C_TEXT,
            bbox=dict(facecolor=C_FRONT_BG, edgecolor="none", pad=0.8), zorder=8)

    # Branch up to VETU modulation inputs (at y=5.24)
    poly_arrow(ax, [(x_salc_split, 3.57), (x_salc_split, 5.24), (7.88, 5.24)], color=C_WIRE, lw=1.45, ms=9, zorder=6)
    ax.text(x_salc_split, 4.74, "$(\\mathbf{Z}_L, \\mathbf{Z}_R)$", ha="center", va="center", fontsize=7.8, fontweight="bold", color=C_TEXT,
            bbox=dict(facecolor="#FFFFFF", edgecolor="none", pad=1.8), zorder=8)

    # Downward teal arrow from SALC -> RAVD ("Anchor & Balance Stats")
    arrow(ax, (5.26, 2.34), (5.26, 1.89), color=C_TEAL, lw=1.6, ms=10, zorder=6)
    ax.text(5.38, 2.02, T["anchor_stats"], ha="left", va="center", fontsize=8.0, fontweight="bold", color=C_SALC_TITLE,
            bbox=dict(facecolor="#FFFFFF", edgecolor="none", pad=1.2), zorder=8)

    # 4. RAVD MLP_gate -> 3 staggered vertical amber arrows into TVD × circles
    poly_arrow(ax, [(10.42, 1.30), (10.78, 1.30), (10.78, 4.13)], color=C_RAVD_BD, lw=1.5, ms=9, zorder=6)
    ax.text(10.89, 3.99, "$g_{\\mathrm{add}}$", ha="left", va="center", fontsize=8.0, fontweight="bold", color=C_RAVD_TXT, zorder=8)

    poly_arrow(ax, [(10.42, 1.18), (11.15, 1.18), (11.15, 3.42)], color=C_RAVD_BD, lw=1.5, ms=9, zorder=6)
    ax.text(11.26, 3.28, "$g_{\\mathrm{cons}}$", ha="left", va="center", fontsize=8.0, fontweight="bold", color=C_RAVD_TXT, zorder=8)

    poly_arrow(ax, [(10.42, 1.06), (11.52, 1.06), (11.52, 2.54)], color=C_RAVD_BD, lw=1.5, ms=9, zorder=6)
    ax.text(11.63, 2.45, "$g_{\\mathrm{asym}}$", ha="left", va="center", fontsize=8.0, fontweight="bold", color=C_RAVD_TXT, zorder=8)

    # Group label on opaque white pill so 3 amber wires do NOT cut through text
    ax.text(11.15, 1.94, "$(g_{\\mathrm{add}}, g_{\\mathrm{cons}}, g_{\\mathrm{asym}})$",
            ha="center", va="center", fontsize=8.0, fontweight="bold", color=C_RAVD_TXT,
            bbox=dict(facecolor="#FFFFFF", edgecolor="none", pad=2.0), zorder=8)

    # 5. RAVD MLP_res -> Stage 2 (+) scalar residual s_regime (NEVER crosses H_cn!)
    poly_arrow(ax, [(10.42, 0.62), (12.90, 0.62), (12.90, 4.32), (14.20, 4.32)], color=C_RAVD_BD, lw=1.65, ms=10, zorder=6)
    ax.text(11.54, 0.80, T["scalar_res"], ha="center", va="center", fontsize=8.0, fontweight="bold", color=C_TEXT)
    ax.text(11.54, 0.48, "$s_{\\mathrm{regime}}$", ha="center", va="center", fontsize=8.6, fontweight="bold", color=C_RAVD_TXT)
    ax.text(13.66, 4.48, "$s_{\\mathrm{regime}}$", ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_RAVD_TXT,
            bbox=dict(facecolor=C_RO_BG, edgecolor="none", pad=1.0), zorder=8)

    # 6. VETU -> Stage 1 (h̃_uv)
    arrow(ax, (12.20, 5.88), (13.26, 5.88), color=C_NODE_NAVY, lw=1.6, ms=10, zorder=6)
    ax.text(12.66, 6.06, "$\\tilde{\\mathbf{h}}_{uv}$", ha="center", va="center", fontsize=9.4, fontweight="bold", color=C_TEXT,
            bbox=dict(facecolor="#FFFFFF", edgecolor="none", pad=1.5), zorder=8)

    # 7. TVD (+) -> Stage 1 (H_cn, routed in corridor at x=12.60, completely left of s_regime at x=12.90!)
    poly_arrow(ax, [(12.07, 3.57), (12.58, 3.57), (12.58, 5.52), (13.26, 5.52)], color=C_NODE_NAVY, lw=1.6, ms=10, zorder=6)
    ax.text(12.58, 4.70, "$\\mathbf{H}_{\\mathrm{cn}}$", ha="center", va="center", fontsize=9.4, fontweight="bold", color=C_TEXT,
            bbox=dict(facecolor="#FFFFFF", edgecolor="none", pad=2.0), zorder=8)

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
