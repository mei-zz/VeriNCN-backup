import os
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Circle, Polygon, FancyArrowPatch, Rectangle
import numpy as np

OUT_EN = "/working_dir/c_6477a21396129b47/artifacts/file_generation/ttl=63d/output/figures_EN"
OUT_CN = "/working_dir/c_6477a21396129b47/artifacts/file_generation/ttl=63d/output/figures_CN"
PREVIEW_DIR = "/working_dir/c_6477a21396129b47/artifacts/file_generation/ttl=63d/intermediate/fig1_preview"
os.makedirs(OUT_EN, exist_ok=True)
os.makedirs(OUT_CN, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)

# Register system Noto CJK fonts so Matplotlib renders crisp Chinese glyphs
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
            prop = font_manager.FontProperties(fname=fpath)
            fam = prop.get_name()
            if fam not in REGISTERED_CJK_FAMILIES:
                REGISTERED_CJK_FAMILIES.append(fam)
        except Exception as e:
            print(f"[WARN] Could not add font {fpath}: {e}")

# Exact publication palette
C_BG_CARD   = "#F4F7FA"
C_BORDER    = "#B5C3D4"
C_EDGE      = "#242C37"
C_TEXT      = "#242C37"
C_SLATE     = "#6B7A8C"
C_SLATE_DARK= "#3B4A5E"
C_CORAL     = "#C8553D"
C_CORAL_DARK= "#963723"
C_CORAL_BG  = "#FDF0ED"
C_NAVY      = "#1D4E89"
C_NAVY_DARK = "#12345E"
C_TEAL      = "#1B7A6E"
C_TEAL_DARK = "#10554C"
C_TEAL_BG   = "#EBF7F5"
C_GOLD      = "#C68B2C"
C_GOLD_DARK = "#936317"
C_MUTED     = "#5A677A"
C_GRID      = "#E6ECF2"

def setup_fonts(lang="EN"):
    if lang == "CN":
        plt.rcParams["font.sans-serif"] = REGISTERED_CJK_FAMILIES + ["Noto Sans CJK SC", "Noto Sans CJK JP", "Droid Sans Fallback", "DejaVu Sans"]
    else:
        plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["pdf.fonttype"] = 42
    plt.rcParams["ps.fonttype"] = 42
    plt.rcParams["svg.fonttype"] = "none"

def add_round_box(ax, x, y, w, h, fc, ec, lw=1.2, r=0.025, ls="-", zorder=1):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=zorder
    )
    ax.add_patch(box)
    return box

def draw_node(ax, x, y, r, label, fc, ec=C_NAVY_DARK, lw=1.4, fontsize=10.5, text_color="white", italic=True, zorder=6):
    circ = Circle((x, y), r, facecolor=fc, edgecolor=ec, linewidth=lw, zorder=zorder)
    ax.add_patch(circ)
    if label:
        ax.text(
            x, y, label, ha="center", va="center",
            fontsize=fontsize, color=text_color, fontweight="bold",
            style=("italic" if italic else "normal"), zorder=zorder+1
        )

def draw_arrow(ax, p1, p2, color, lw=1.8, ls="-", arrowstyle="-|>", mutation_scale=11, rad=0.0, zorder=5):
    arr = FancyArrowPatch(
        p1, p2,
        arrowstyle=arrowstyle,
        mutation_scale=mutation_scale,
        color=color, linewidth=lw, linestyle=ls,
        connectionstyle=f"arc3,rad={rad}",
        zorder=zorder
    )
    ax.add_patch(arr)
    return arr

def draw_figure1(lang="EN"):
    setup_fonts(lang)
    fig = plt.figure(figsize=(13.8, 7.6), dpi=300, facecolor="white")

    if lang == "EN":
        T = {
            "a_title": "(a) Sparse Homophilic: Valid Completion",
            "a_query": "Query Pair ($u, v$)",
            "a_anc": "3-hop anchored\n($c_e \\geq 1$)",
            "a_pill": "Bilaterally corroborated $\\rightarrow$ Valid completion",
            "b_title": "(b) Hub / Heterophilic: NCNC Blind Over-Completion",
            "b_hub": "Hub",
            "b_query": "($u, v$), $c_0 = 0$\n(no observed CN)",
            "b_unanc": "Unanchored hub/hetero legs ($c_e = 0$)",
            "b_warn": "NCNC Blind Sum: $\\mathbf{Z}_0\\,(=0) + \\mathbf{Z}_L + \\mathbf{Z}_R$",
            "b_ovf": "(unilateral overflow)",
            "b_pill": "Unilateral mass inflation $\\rightarrow$ Top-rank hub-FP surge",
            "c_title": "(c) VeriNCN: Anchored & Regime-Aware Verification",
            "c_in": "Input candidate legs",
            "c_s1": "Step 1\n(SALC)",
            "c_s2": "Step 2\n(Bilateral\nDecoupling)",
            "c_s3": "Step 3\n(RAVD)",
            "c_anc": "Anchored\n($c_e \\geq 1$)",
            "c_unanc": "Unanchored",
            "c_supp": "($c_e = 0$, suppressed $\\downarrow$)",
            "c_add": "Additive\n($\\mathbf{Z}_{\\mathrm{add}}$)",
            "c_cons": "Consonance\n($\\mathbf{Z}_{\\mathrm{cons}}$)",
            "c_asym": "Asymmetry\n($\\mathbf{Z}_{\\mathrm{asym}}$)",
            "c_reg": "Regime\nState $\\boldsymbol{\\phi}_q$",
            "c_gates": "stream gates",
            "c_score": "Calibrated Score $s(u, v)$",
            "leg_obs": "Observed edge",
            "leg_anc": "3-hop anchored leg ($c_e \\geq 1$)",
            "leg_unanc": "Unanchored leg ($c_e = 0$)",
            "leg_qry": "Query pair ($u, v$)",
            "d_title": "(d) Amazon-Photo (Test Hits@20)",
            "e_title": "(e) Coauthor-CS (Test Hits@100)",
            "f_title": "(f) Actor (Test Hits@20)",
            "ylabel": "Test Score (%)",
        }
        card_title_fs = 9.9
        c_box_fs = 7.4
    else:
        T = {
            "a_title": "(a) 稀疏同配图：有效补全",
            "a_query": "查询节点对 ($u, v$)",
            "a_anc": "3-hop 锚定\n($c_e \\geq 1$)",
            "a_pill": "双侧相互印证 $\\rightarrow$ 有效缺失腿补全",
            "b_title": "(b) 高枢纽 / 异配图：NCNC 盲加过补全",
            "b_hub": "枢纽节点",
            "b_query": "($u, v$), $c_0 = 0$\n(无已观测 CN)",
            "b_unanc": "无锚定枢纽/异配腿 ($c_e = 0$)",
            "b_warn": "NCNC 盲加算子：$\\mathbf{Z}_0\\,(=0) + \\mathbf{Z}_L + \\mathbf{Z}_R$",
            "b_ovf": "(单侧枢纽溢流)",
            "b_pill": "单侧质量膨胀 $\\rightarrow$ 前排高枢纽假阳性激增",
            "c_title": "(c) VeriNCN：锚定校验与状态感知调节",
            "c_in": "候选缺失腿输入",
            "c_s1": "步骤 1\n(SALC)",
            "c_s2": "步骤 2\n(双侧解耦)",
            "c_s3": "步骤 3\n(RAVD)",
            "c_anc": "锚定流\n($c_e \\geq 1$)",
            "c_unanc": "非锚定流",
            "c_supp": "($c_e = 0$, 抑制 $\\downarrow$)",
            "c_add": "加性流\n($\\mathbf{Z}_{\\mathrm{add}}$)",
            "c_cons": "双侧共鸣\n($\\mathbf{Z}_{\\mathrm{cons}}$)",
            "c_asym": "单侧失衡\n($\\mathbf{Z}_{\\mathrm{asym}}$)",
            "c_reg": "结构状态\n$\\boldsymbol{\\phi}_q$",
            "c_gates": "流门控",
            "c_score": "校准打分 $s(u, v)$",
            "leg_obs": "已观测边",
            "leg_anc": "3-hop 锚定缺失腿 ($c_e \\geq 1$)",
            "leg_unanc": "无锚定缺失腿 ($c_e = 0$)",
            "leg_qry": "目标查询对 ($u, v$)",
            "d_title": "(d) Amazon-Photo (测试 Hits@20)",
            "e_title": "(e) Coauthor-CS (测试 Hits@100)",
            "f_title": "(f) Actor (测试 Hits@20)",
            "ylabel": "测试指标 (%)",
        }
        card_title_fs = 10.2
        c_box_fs = 7.7

    # ==========================================================================
    # TOP ROW: 3 CONCEPTUAL CARDS (a), (b), (c)
    # ==========================================================================
    card_w = 0.308
    card_h = 0.515
    card_y = 0.460
    card_xs = [0.018, 0.346, 0.674]

    # ---------- CARD (a) ----------
    ax_a = fig.add_axes([card_xs[0], card_y, card_w, card_h])
    ax_a.set_xlim(0, 1)
    ax_a.set_ylim(0, 1)
    ax_a.axis("off")
    add_round_box(ax_a, 0.005, 0.005, 0.99, 0.99, C_BG_CARD, C_BORDER, lw=1.2, r=0.03, zorder=0)
    ax_a.text(0.50, 0.935, T["a_title"], ha="center", va="center", fontsize=card_title_fs, fontweight="bold", color=C_TEXT)

    p_u  = (0.20, 0.60)
    p_v  = (0.80, 0.60)
    p_w1 = (0.38, 0.80)
    p_z1 = (0.62, 0.80)
    p_z2 = (0.38, 0.40)
    p_w2 = (0.62, 0.40)

    # Observed solid edges
    for p1, p2 in [(p_u, p_w1), (p_w1, p_z1), (p_z1, p_v), (p_u, p_z2), (p_z2, p_w2), (p_w2, p_v)]:
        ax_a.plot([p1[0], p2[0]], [p1[1], p2[1]], color=C_EDGE, lw=1.8, zorder=2)

    # 3-hop anchored green dashed legs
    ax_a.plot([p_w1[0], p_v[0]], [p_w1[1], p_v[1]], color=C_TEAL, lw=2.0, ls="--", zorder=3)
    ax_a.plot([p_u[0], p_w2[0]], [p_u[1], p_w2[1]], color=C_TEAL, lw=2.0, ls="--", zorder=3)

    # Query pair blue dashed double arrow
    draw_arrow(ax_a, (p_u[0]+0.055, p_u[1]), (p_v[0]-0.055, p_v[1]),
               color=C_NAVY, lw=1.8, ls="--", arrowstyle="<|-|>", mutation_scale=11, zorder=4)
    ax_a.text(0.50, 0.635, T["a_query"], ha="center", va="bottom", fontsize=8.9, fontweight="bold", color=C_NAVY)

    # Green annotations
    ax_a.text(0.84, 0.78, T["a_anc"], ha="center", va="center", fontsize=8.2, fontweight="bold", color=C_TEAL)
    ax_a.text(0.17, 0.41, T["a_anc"], ha="center", va="center", fontsize=8.2, fontweight="bold", color=C_TEAL)

    r_main = 0.052
    r_sub  = 0.048
    draw_node(ax_a, *p_u,  r_main, "u",     C_NAVY,  C_NAVY_DARK, fontsize=11)
    draw_node(ax_a, *p_v,  r_main, "v",     C_NAVY,  C_NAVY_DARK, fontsize=11)
    draw_node(ax_a, *p_w1, r_sub,  "$w_1$", C_SLATE, C_SLATE_DARK, fontsize=9.5, italic=False)
    draw_node(ax_a, *p_z1, r_sub,  "$z_1$", C_SLATE, C_SLATE_DARK, fontsize=9.5, italic=False)
    draw_node(ax_a, *p_z2, r_sub,  "$z_2$", C_SLATE, C_SLATE_DARK, fontsize=9.5, italic=False)
    draw_node(ax_a, *p_w2, r_sub,  "$w_2$", C_SLATE, C_SLATE_DARK, fontsize=9.5, italic=False)

    # Revision 4: Clean symmetric converging bracket lines from Z_L and Z_R into bottom capsule
    add_round_box(ax_a, 0.28, 0.218, 0.165, 0.074, C_TEAL, C_TEAL_DARK, lw=1.1, r=0.015, zorder=5)
    ax_a.text(0.3625, 0.255, "$\\mathbf{Z}_L$", ha="center", va="center", fontsize=10.5, color="white", fontweight="bold", zorder=6)
    add_round_box(ax_a, 0.555, 0.218, 0.165, 0.074, C_TEAL, C_TEAL_DARK, lw=1.1, r=0.015, zorder=5)
    ax_a.text(0.6375, 0.255, "$\\mathbf{Z}_R$", ha="center", va="center", fontsize=10.5, color="white", fontweight="bold", zorder=6)

    # Symmetric orthogonal converging polyline -> centered arrow down to pill
    ax_a.plot([0.3625, 0.3625, 0.6375, 0.6375], [0.218, 0.172, 0.172, 0.218], color=C_TEAL, lw=1.6, zorder=4)
    draw_arrow(ax_a, (0.50, 0.172), (0.50, 0.114), color=C_TEAL, lw=1.7, mutation_scale=10, zorder=5)

    # Bottom pill
    add_round_box(ax_a, 0.10, 0.042, 0.80, 0.068, C_TEAL_BG, C_TEAL, lw=1.2, r=0.018, zorder=3)
    ax_a.text(0.50, 0.076, T["a_pill"], ha="center", va="center", fontsize=8.6, fontweight="bold", color=C_TEAL_DARK, zorder=4)

    # ---------- CARD (b) ----------
    ax_b = fig.add_axes([card_xs[1], card_y, card_w, card_h])
    ax_b.set_xlim(0, 1)
    ax_b.set_ylim(0, 1)
    ax_b.axis("off")
    add_round_box(ax_b, 0.005, 0.005, 0.99, 0.99, C_BG_CARD, C_BORDER, lw=1.2, r=0.03, zorder=0)
    ax_b.text(0.50, 0.935, T["b_title"], ha="center", va="center", fontsize=card_title_fs, fontweight="bold", color=C_TEXT)

    # Revision 1: Hub u connected to ALL 5 1-hop neighbors via solid charcoal edges (lw=1.6)
    p_hu = (0.24, 0.64)
    p_hv = (0.80, 0.64)

    # 5 1-hop neighbors around u: 1 on far left, 4 on upper/right/lower-right sides
    n_left  = (0.10, 0.67)
    n_top   = (0.31, 0.81)   # upper-right
    n_midr  = (0.37, 0.56)   # right-lower 1
    n_lowr  = (0.31, 0.48)   # right-lower 2
    n_bot   = (0.18, 0.48)   # lower
    all_5_sats = [n_left, n_top, n_midr, n_lowr, n_bot]
    unanc_4_sats = [n_top, n_midr, n_lowr, n_bot]

    # Solid observed edges from u to all 5 1-hop neighbors (lw=1.6)
    for sx, sy in all_5_sats:
        ax_b.plot([p_hu[0], sx], [p_hu[1], sy], color=C_EDGE, lw=1.6, zorder=2)

    # 4 brick-red dotted unanchored legs directly from the 4 upper/right/lower neighbors -> v (no relay z)
    for idx, (sx, sy) in enumerate(unanc_4_sats):
        if idx == 0:
            # Slight upward gentle curve on top leg so it cleanly clears the (u, v) query label
            arr_dot = FancyArrowPatch(
                (sx, sy), (p_hv[0], p_hv[1]),
                arrowstyle="-", color=C_CORAL, lw=1.6, ls=":",
                connectionstyle="arc3,rad=-0.10", zorder=3
            )
            ax_b.add_patch(arr_dot)
        else:
            ax_b.plot([sx, p_hv[0]], [sy, p_hv[1]], color=C_CORAL, lw=1.6, ls=":", zorder=3)

    # Draw the 5 neighbor nodes on top of edges
    for sx, sy in all_5_sats:
        draw_node(ax_b, sx, sy, 0.022, "", C_SLATE, C_SLATE_DARK, lw=1.1, zorder=5)

    # Satellite of v (observed solid edge)
    ax_b.plot([p_hv[0], 0.91], [p_hv[1], 0.71], color=C_EDGE, lw=1.6, zorder=2)
    draw_node(ax_b, 0.91, 0.71, 0.022, "", C_SLATE, C_SLATE_DARK, lw=1.1, zorder=5)

    # Query pair blue dashed double arrow
    draw_arrow(ax_b, (p_hu[0]+0.068, p_hu[1]), (p_hv[0]-0.052, p_hv[1]),
               color=C_NAVY, lw=1.8, ls="--", arrowstyle="<|-|>", mutation_scale=11, zorder=4)
    ax_b.text(0.53, 0.692, T["b_query"], ha="center", va="center", fontsize=7.9, color=C_SLATE_DARK, fontweight="bold",
              bbox=dict(facecolor=C_BG_CARD, edgecolor="none", pad=0.6, alpha=0.88), zorder=6)
    ax_b.text(0.18, 0.752, T["b_hub"], ha="center", va="center", fontsize=8.8, fontweight="bold", color=C_TEXT)

    # Unanchored legs label placed cleanly below the bundle of red dotted legs
    ax_b.text(0.57, 0.415, T["b_unanc"], ha="center", va="center", fontsize=7.9, fontweight="bold", color=C_CORAL)

    draw_node(ax_b, *p_hu, 0.060, "u", C_NAVY,  C_NAVY_DARK, fontsize=12)
    draw_node(ax_b, *p_hv, 0.045, "v", C_SLATE, C_SLATE_DARK, fontsize=10.5)

    # Coral box (NO warning triangle icon, pure bold centered title)
    add_round_box(ax_b, 0.13, 0.145, 0.74, 0.215, C_CORAL_BG, C_CORAL, lw=1.2, r=0.02, zorder=2)
    ax_b.text(0.50, 0.322, T["b_warn"], ha="center", va="center", fontsize=8.3, fontweight="bold", color=C_TEXT, zorder=4)

    # Asymmetric mass bars
    ax_b.plot([0.21, 0.79], [0.168, 0.168], color=C_EDGE, lw=1.4, zorder=4)
    add_round_box(ax_b, 0.23, 0.168, 0.285, 0.112, C_CORAL, C_CORAL_DARK, lw=1.0, r=0.012, zorder=5)
    ax_b.text(0.3725, 0.242, "$\\mathbf{Z}_L$", ha="center", va="center", fontsize=10.2, color="white", fontweight="bold", zorder=6)
    ax_b.text(0.3725, 0.196, T["b_ovf"], ha="center", va="center", fontsize=7.5, color="#FFF0EC", zorder=6)
    add_round_box(ax_b, 0.56, 0.168, 0.185, 0.022, C_CORAL, C_CORAL_DARK, lw=1.0, r=0.006, zorder=5)
    ax_b.text(0.6525, 0.222, "$\\mathbf{Z}_R$", ha="center", va="center", fontsize=10.0, color=C_TEXT, fontweight="bold", zorder=6)

    # Bottom pill
    add_round_box(ax_b, 0.06, 0.042, 0.88, 0.068, C_CORAL_BG, C_CORAL, lw=1.2, r=0.018, zorder=3)
    ax_b.text(0.50, 0.076, T["b_pill"], ha="center", va="center", fontsize=8.4, fontweight="bold", color=C_CORAL_DARK, zorder=4)

    # ---------- CARD (c) ----------
    ax_c = fig.add_axes([card_xs[2], card_y, card_w, card_h])
    ax_c.set_xlim(0, 1)
    ax_c.set_ylim(0, 1)
    ax_c.axis("off")
    add_round_box(ax_c, 0.005, 0.005, 0.99, 0.99, C_BG_CARD, C_BORDER, lw=1.2, r=0.03, zorder=0)
    ax_c.text(0.50, 0.935, T["c_title"], ha="center", va="center", fontsize=card_title_fs, fontweight="bold", color=C_TEXT)

    # Left step labels
    ax_c.text(0.105, 0.74, T["c_s1"], ha="center", va="center", fontsize=8.1, fontweight="bold", color=C_TEXT)
    ax_c.text(0.105, 0.47, T["c_s2"], ha="center", va="center", fontsize=8.1, fontweight="bold", color=C_TEXT)
    ax_c.text(0.105, 0.21, T["c_s3"], ha="center", va="center", fontsize=8.1, fontweight="bold", color=C_TEXT)

    # Center x for main vertical backbone
    cx = 0.490

    # Input candidate legs & split
    ax_c.text(cx, 0.865, T["c_in"], ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_TEXT)
    ax_c.plot([cx, cx], [0.840, 0.812], color=C_TEAL, lw=1.9, zorder=3)
    draw_arrow(ax_c, (cx, 0.812), (0.365, 0.768), color=C_TEAL, lw=1.9, mutation_scale=9, rad=0.16, zorder=4)
    draw_arrow(ax_c, (cx, 0.812), (0.615, 0.768), color="#9AA8B8", lw=1.5, mutation_scale=9, rad=-0.16, zorder=4)

    # Anchored / Unanchored branch labels
    ax_c.text(0.365, 0.725, T["c_anc"], ha="center", va="center", fontsize=7.9, fontweight="bold", color=C_TEAL)
    ax_c.text(0.615, 0.740, T["c_unanc"], ha="center", va="center", fontsize=7.9, fontweight="bold", color=C_CORAL)
    ax_c.text(0.615, 0.700, T["c_supp"], ha="center", va="center", fontsize=6.9, color=C_MUTED)

    # Revision 2: Both branches converge into a compact flat pill "(Z_L, Z_R)"
    pill_y = 0.592
    pill_h = 0.046
    pill_w = 0.250
    draw_arrow(ax_c, (0.365, 0.684), (cx - 0.045, pill_y + pill_h + 0.002), color=C_TEAL, lw=1.8, mutation_scale=9, rad=0.15, zorder=4)
    draw_arrow(ax_c, (0.615, 0.680), (cx + 0.045, pill_y + pill_h + 0.002), color="#9AA8B8", lw=1.4, mutation_scale=9, rad=-0.15, zorder=4)

    add_round_box(ax_c, cx - pill_w/2, pill_y, pill_w, pill_h, "white", C_SLATE, lw=1.2, r=0.014, zorder=5)
    ax_c.text(cx, pill_y + pill_h/2, "$(\\mathbf{Z}_L,\\, \\mathbf{Z}_R)$", ha="center", va="center", fontsize=8.6, fontweight="bold", color=C_TEXT, zorder=6)

    # Centered downward arrow from (Z_L, Z_R) into Step 2 dashed box
    step2_y = 0.398
    step2_h = 0.146
    step2_x = 0.210
    step2_w = 0.560
    draw_arrow(ax_c, (cx, pill_y), (cx, step2_y + step2_h + 0.002), color=C_EDGE, lw=1.7, mutation_scale=9, zorder=5)

    # Step 2 dashed container
    add_round_box(ax_c, step2_x, step2_y, step2_w, step2_h, "white", C_BORDER, lw=1.2, r=0.02, ls="--", zorder=2)

    # Three equal-height side-by-side capsules: Additive (Z_add), Consonance (Z_cons), Asymmetry (Z_asym)
    cap_y = step2_y + 0.022
    cap_h = step2_h - 0.044
    cap_w = 0.166
    gap   = 0.015
    x1 = step2_x + 0.016
    x2 = x1 + cap_w + gap
    x3 = x2 + cap_w + gap
    c1, c2, c3 = x1 + cap_w/2, x2 + cap_w/2, x3 + cap_w/2

    add_round_box(ax_c, x1, cap_y, cap_w, cap_h, C_SLATE, C_SLATE_DARK, lw=1.0, r=0.015, zorder=4)
    ax_c.text(c1, cap_y + cap_h/2, T["c_add"], ha="center", va="center", fontsize=c_box_fs, color="white", fontweight="bold", zorder=5)

    add_round_box(ax_c, x2, cap_y, cap_w, cap_h, C_TEAL, C_TEAL_DARK, lw=1.0, r=0.015, zorder=4)
    ax_c.text(c2, cap_y + cap_h/2, T["c_cons"], ha="center", va="center", fontsize=c_box_fs, color="white", fontweight="bold", zorder=5)

    add_round_box(ax_c, x3, cap_y, cap_w, cap_h, C_CORAL, C_CORAL_DARK, lw=1.0, r=0.015, zorder=4)
    ax_c.text(c3, cap_y + cap_h/2, T["c_asym"], ha="center", va="center", fontsize=c_box_fs, color="white", fontweight="bold", zorder=5)

    # Multiplication gate circle (×) directly below Step 2
    p_mul  = (cx, 0.304)
    p_plus = (cx, 0.194)
    p_ravd = (0.855, 0.304)

    # Three streams converging into (×)
    draw_arrow(ax_c, (c1, cap_y), (p_mul[0]-0.016, p_mul[1]+0.024), color=C_SLATE, lw=1.8, mutation_scale=9, rad=0.16, zorder=4)
    draw_arrow(ax_c, (c2, cap_y), (p_mul[0],      p_mul[1]+0.028), color=C_TEAL,  lw=1.8, mutation_scale=9, rad=0.0,  zorder=4)
    draw_arrow(ax_c, (c3, cap_y), (p_mul[0]+0.016, p_mul[1]+0.024), color=C_CORAL, lw=1.8, mutation_scale=9, rad=-0.16, zorder=4)

    draw_node(ax_c, p_mul[0],  p_mul[1],  0.025, "$\\times$", "white", C_EDGE, lw=1.4, fontsize=11, text_color=C_EDGE, italic=False, zorder=6)
    draw_node(ax_c, p_plus[0], p_plus[1], 0.025, "+",         "white", C_EDGE, lw=1.4, fontsize=11, text_color=C_EDGE, italic=False, zorder=6)

    # (×) -> (+) -> Calibrated Score
    draw_arrow(ax_c, (cx, p_mul[1]-0.026),  (cx, p_plus[1]+0.027), color=C_EDGE, lw=1.8, mutation_scale=9, zorder=5)
    draw_arrow(ax_c, (cx, p_plus[1]-0.026), (cx, 0.123),           color=C_NAVY, lw=1.9, mutation_scale=10, zorder=5)

    # Calibrated Score box
    add_round_box(ax_c, 0.290, 0.044, 0.400, 0.076, C_NAVY, C_NAVY_DARK, lw=1.1, r=0.016, zorder=5)
    ax_c.text(cx, 0.082, T["c_score"], ha="center", va="center", fontsize=8.5, color="white", fontweight="bold", zorder=6)

    # Regime State φ_q originating from right side of (Z_L, Z_R) convergence pill -> down into RAVD
    y_reg_start = pill_y + pill_h/2
    ax_c.plot([cx + pill_w/2, p_ravd[0]], [y_reg_start, y_reg_start], color=C_SLATE, lw=1.5, zorder=3)
    draw_arrow(ax_c, (p_ravd[0], y_reg_start), (p_ravd[0], p_ravd[1]+0.064), color=C_SLATE, lw=1.5, mutation_scale=10, zorder=4)
    ax_c.text(0.922, 0.485, T["c_reg"], ha="center", va="center", fontsize=7.4, color=C_TEXT)

    # RAVD amber circle
    draw_node(ax_c, p_ravd[0], p_ravd[1], 0.062, "RAVD", C_GOLD, C_GOLD_DARK, lw=1.3, fontsize=8.3, italic=False, zorder=6)

    # Upper amber arrow: RAVD -> (×) labeled "stream gates"
    draw_arrow(ax_c, (p_ravd[0]-0.064, p_ravd[1]), (p_mul[0]+0.028, p_mul[1]), color=C_GOLD, lw=1.8, mutation_scale=10, zorder=5)
    ax_c.text(0.658, p_mul[1] - 0.030, T["c_gates"], ha="center", va="center", fontsize=7.6, color=C_TEXT)

    # Lower amber polyline arrow: bottom of RAVD -> (+) labeled "+ s_regime"
    ax_c.plot([p_ravd[0], p_ravd[0]], [p_ravd[1]-0.062, p_plus[1]], color=C_GOLD, lw=1.8, zorder=4)
    draw_arrow(ax_c, (p_ravd[0], p_plus[1]), (p_plus[0]+0.028, p_plus[1]), color=C_GOLD, lw=1.8, mutation_scale=10, zorder=5)
    ax_c.text(0.700, p_plus[1] - 0.032, "$+\\,s_{\\mathrm{regime}}$", ha="center", va="center", fontsize=7.9, color=C_TEXT)

    # ==========================================================================
    # MIDDLE ROW: FULL-WIDTH LEGEND BAR
    # ==========================================================================
    leg_w = 0.964
    leg_h = 0.044
    ax_leg = fig.add_axes([0.018, 0.394, leg_w, leg_h])
    aspect_ratio = (leg_w * 13.8) / (leg_h * 7.6)
    ax_leg.set_xlim(0, aspect_ratio)
    ax_leg.set_ylim(0, 1)
    ax_leg.axis("off")
    add_round_box(ax_leg, 0.06, 0.06, aspect_ratio - 0.12, 0.88, C_BG_CARD, C_BORDER, lw=1.1, r=0.22, zorder=0)

    S = aspect_ratio
    ax_leg.plot([0.165*S, 0.200*S], [0.50, 0.50], color=C_EDGE, lw=2.0)
    ax_leg.text(0.208*S, 0.50, T["leg_obs"], ha="left", va="center", fontsize=9.1, color=C_TEXT)
    ax_leg.plot([0.335*S, 0.370*S], [0.50, 0.50], color=C_TEAL, lw=2.2, ls="--")
    ax_leg.text(0.378*S, 0.50, T["leg_anc"], ha="left", va="center", fontsize=9.1, color=C_TEXT)
    ax_leg.plot([0.560*S, 0.595*S], [0.50, 0.50], color=C_CORAL, lw=2.2, ls=":")
    ax_leg.text(0.603*S, 0.50, T["leg_unanc"], ha="left", va="center", fontsize=9.1, color=C_TEXT)
    draw_arrow(ax_leg, (0.755*S, 0.50), (0.793*S, 0.50), color=C_NAVY, lw=1.8, ls="--", arrowstyle="<|-|>", mutation_scale=9)
    ax_leg.text(0.800*S, 0.50, T["leg_qry"], ha="left", va="center", fontsize=9.1, color=C_TEXT)

    # ==========================================================================
    # BOTTOM ROW: 3 HELD-OUT TEST BAR PANELS (d), (e), (f)
    # ==========================================================================
    panels = [
        {
            "pos": [0.058, 0.068, 0.258, 0.260],
            "title": T["d_title"],
            "vals": [30.12, 20.40, 32.90, 33.34],
            "ylim": (0, 45.0),
            "yticks": [0, 10, 20, 30, 40],
            "drop_txt": "-9.72 pp",
            "gain_txt": "+12.94 pp",
            "gain_y": 42.2,
            "drop_xy": (0.83, 27.6),
            "inside_v2": False,
        },
        {
            "pos": [0.386, 0.068, 0.258, 0.260],
            "title": T["e_title"],
            "vals": [83.27, 80.31, 84.14, 84.58],
            "ylim": (76, 87.2),
            "yticks": [76, 78, 80, 82, 84, 86],
            "drop_txt": "-2.96 pp",
            "gain_txt": "+4.27 pp",
            "gain_y": 86.5,
            "drop_xy": (0.82, 82.45),
            "inside_v2": False,
        },
        {
            "pos": [0.714, 0.068, 0.258, 0.260],
            "title": T["f_title"],
            "vals": [20.96, 17.09, 20.49, 22.76],
            "ylim": (10, 27.2),
            "yticks": [10, 15, 20, 25],
            "drop_txt": "-3.87 pp",
            "gain_txt": "+5.67 pp",
            "gain_y": 25.9,
            "drop_xy": (0.82, 19.90),
            "inside_v2": True,
        },
    ]

    bar_colors = [C_SLATE, C_CORAL, C_NAVY, C_TEAL]
    bar_labels = ["NCN", "NCNC", "VeriNCN", "VeriNCN-H"]

    for p in panels:
        ax = fig.add_axes(p["pos"])
        vals = p["vals"]
        xs = np.arange(4)
        ax.bar(xs, vals, width=0.62, color=bar_colors, edgecolor="none", zorder=3)

        # Horizontal dashed baseline at NCN
        ax.axhline(vals[0], color=C_SLATE, lw=1.3, ls="--", zorder=2)

        # Light horizontal grid
        ax.yaxis.grid(True, color=C_GRID, lw=0.8, zorder=0)
        ax.set_axisbelow(True)

        # Clean spines
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(C_SLATE_DARK)
        ax.spines["bottom"].set_color(C_SLATE_DARK)
        ax.spines["left"].set_linewidth(1.0)
        ax.spines["bottom"].set_linewidth(1.0)

        ax.set_ylim(*p["ylim"])
        ax.set_yticks(p["yticks"])
        ax.set_xticks(xs)
        ax.set_xticklabels(bar_labels, fontsize=8.8, color=C_TEXT)
        ax.tick_params(axis="y", labelsize=8.5, colors=C_TEXT)
        ax.set_ylabel(T["ylabel"], fontsize=9.0, color=C_TEXT, labelpad=4)
        ax.set_title(p["title"], fontsize=10.1, fontweight="bold", color=C_TEXT, pad=10)

        yrange = p["ylim"][1] - p["ylim"][0]

        # Revision 3: Value labels above bars
        for i, v in enumerate(vals):
            if i == 1:
                # Shift NCNC bar-top value slightly left to left-half of NCNC bar so right-half clears teal vertical leg
                ax.text(0.86, v + 0.018 * yrange, f"{v:.2f}", ha="center", va="bottom",
                        fontsize=8.5, color=C_TEXT, zorder=6)
            elif i == 2 and p["inside_v2"]:
                # Panel (f) Actor: place 20.49 inside top of dark navy bar in white bold to eliminate dashed-line overlap
                ax.text(i, v - 0.032 * yrange, f"{v:.2f}", ha="center", va="top",
                        fontsize=8.5, fontweight="bold", color="white", zorder=6)
            else:
                ax.text(i, v + 0.018 * yrange, f"{v:.2f}", ha="center", va="bottom",
                        fontsize=8.6, fontweight="bold" if i == 3 else "normal", color=C_TEXT, zorder=5)

        # Red drop arrow shifted slightly left to stay cleanly left of teal vertical leg
        y_top = vals[0] - 0.012 * yrange
        y_bot = vals[1] + 0.025 * yrange
        ax.annotate(
            "", xy=(0.64, y_bot), xytext=(0.35, y_top),
            arrowprops=dict(arrowstyle="-|>", color=C_CORAL, lw=1.7, mutation_scale=10),
            zorder=6
        )
        dx, dy = p["drop_xy"]
        ax.text(dx, dy, p["drop_txt"],
                ha="center", va="center", fontsize=8.2, fontweight="bold", color=C_CORAL,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.5, alpha=0.88), zorder=7)

        # Revision 3: Teal gain bracket left leg anchored right above upper-right of NCNC bar (x=1.20, 2-3px gap above NCNC top)
        gy = p["gain_y"]
        x_left_leg = 1.20
        y_start = vals[1] + 0.024 * yrange
        y_end = vals[3] + 0.105 * yrange
        ax.plot([x_left_leg, x_left_leg, 3.0], [y_start, gy, gy], color=C_TEAL, lw=1.5, zorder=5)
        ax.annotate(
            "", xy=(3.0, y_end), xytext=(3.0, gy),
            arrowprops=dict(arrowstyle="-|>", color=C_TEAL, lw=1.5, mutation_scale=10),
            zorder=5
        )
        ax.text((x_left_leg + 3.0) / 2.0, gy + 0.018 * yrange, p["gain_txt"],
                ha="center", va="bottom", fontsize=8.8, fontweight="bold", color=C_TEAL, zorder=6)

    out_dir = OUT_EN if lang == "EN" else OUT_CN
    pdf_path = os.path.join(out_dir, "fig1_motivation_paradox.pdf")
    svg_path = os.path.join(out_dir, "fig1_motivation_paradox.svg")
    png_path = os.path.join(PREVIEW_DIR, f"fig1_motivation_paradox_{lang}.png")
    fig.savefig(pdf_path, format="pdf", bbox_inches="tight", pad_inches=0.06)
    fig.savefig(svg_path, format="svg", bbox_inches="tight", pad_inches=0.06)
    fig.savefig(png_path, format="png", dpi=220, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print(f"[OK] Saved {lang}: {pdf_path}, {svg_path}, {png_path}")

if __name__ == "__main__":
    draw_figure1("EN")
    draw_figure1("CN")
