#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VeriNCN Independent Held-Out Test Set & Stage-4 Ablation Figure Generator (Submission Final).
Generates publication-grade flat vector PDF + SVG figures (Nature / Okabe-Ito palette,
3-seed ±1 SD error bars from official CSVs, zero 3D/gradient/shadow/watermark, zero text overlap)
in both English (EN) and Chinese (CN) editions, aligned 100% with FINAL_TEST_EVAL_202612 CSVs.

Usage:
  python plot_verincn_test_figures.py --lang BOTH --out-en ./figures_EN --out-cn ./figures_CN
  python plot_verincn_test_figures.py --lang EN   --out-en ./figures
"""
import argparse
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# ---------------------------------------------------------------------------
# Colorblind-safe Nature / Okabe-Ito Palette
# ---------------------------------------------------------------------------
C_DARK   = "#242C37"
C_MUTED  = "#5A6675"
C_NCN    = "#6B7A8C"
C_NCNC   = "#C8553D"
C_VERI   = "#1D4E89"
C_VERIH  = "#1B7A6E"
C_GOLD   = "#C68B2C"
C_LIGHT  = "#D8DEE6"
C_GRID   = "#E5E9F0"


def configure_style(lang: str = "EN"):
    # Note: Linux NotoSansCJK .ttc registers under "Noto Sans CJK JP" in Matplotlib font_manager
    # while containing the complete Simplified Chinese (SC) glyph set.
    sans_list = (
        ["Noto Sans CJK SC", "Noto Sans CJK JP", "SimHei", "Microsoft YaHei", "DejaVu Sans"]
        if lang == "CN"
        else ["DejaVu Sans", "Arial", "Helvetica"]
    )
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": sans_list,
        "mathtext.fontset": "stix",
        "axes.unicode_minus": False,
        "axes.edgecolor": C_DARK,
        "axes.linewidth": 0.85,
        "axes.labelsize": 10.0,
        "axes.titlesize": 11.0,
        "xtick.labelsize": 8.8,
        "ytick.labelsize": 8.8,
        "legend.fontsize": 8.4,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
        "savefig.facecolor": "white",
        "figure.facecolor": "white",
    })


def _clean_ax(ax, grid_axis="y"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis=grid_axis, color=C_GRID, linewidth=0.65, linestyle="-", zorder=0)
    ax.set_axisbelow(True)


def _save_both(fig, out_dir: Path, stem: str):
    out_dir.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "svg"):
        fig.savefig(out_dir / f"{stem}.{ext}", bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)


# ===========================================================================
# Fig. 3: Top-Rank Hits@20 Reversal & Top-20 FP Max Endpoint Degree
# ===========================================================================
def plot_fig3_degradation_reversal(out_dir: Path, lang: str = "EN"):
    cn = (lang == "CN")
    ds_names = ["Photo", "Computers", "Coauthor-CS", "ogbl-collab", "Actor", "PubMed"]
    ncn_h20   = [30.12, 36.50, 66.94, 50.67, 20.96, 50.82]
    ncnc_h20  = [20.40, 32.86, 60.15, 48.22, 17.09, 55.09]
    veri_h20  = [32.90, 39.00, 62.62, 55.24, 20.49, 60.23]
    verih_h20 = [33.34, 39.09, 63.03, 54.13, 22.76, 58.50]

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(12.4, 4.25), dpi=300, gridspec_kw={"width_ratios": [1.55, 1.0]}
    )

    # Panel (a)
    _clean_ax(ax1, "y")
    x = np.arange(len(ds_names))
    w = 0.19
    ax1.bar(x - 1.5*w, ncn_h20,   w, label="NCN (1-hop)" if not cn else "NCN (1-hop)",
            color=C_NCN, edgecolor=C_DARK, lw=0.55, zorder=3)
    ax1.bar(x - 0.5*w, ncnc_h20,  w, label="NCNC (Host)" if not cn else "NCNC (宿主基线)",
            color=C_NCNC, edgecolor=C_DARK, lw=0.55, zorder=3)
    ax1.bar(x + 0.5*w, veri_h20,  w, label="VeriNCN",
            color=C_VERI, edgecolor=C_DARK, lw=0.55, zorder=3)
    ax1.bar(x + 1.5*w, verih_h20, w, label="VeriNCN-H",
            color=C_VERIH, edgecolor=C_DARK, lw=0.55, zorder=3)

    for i in range(len(ds_names)):
        best_v = max(veri_h20[i], verih_h20[i])
        delta = best_v - ncnc_h20[i]
        ax1.text(x[i] + 1.05*w, best_v + 1.35, f"+{delta:.1f}",
                 ha="center", va="bottom", fontsize=7.9, color=C_VERI, fontweight="bold")
        if ncnc_h20[i] < ncn_h20[i]:
            ax1.text(x[i] - 0.5*w, ncnc_h20[i] + 1.05, f"{ncnc_h20[i]-ncn_h20[i]:.1f}",
                     ha="center", va="bottom", fontsize=6.8, color=C_NCNC, fontweight="bold")

    ax1.set_title(
        "(a) 独立测试集前排 Hits@20 退化逆转（3 种子均值）" if cn
        else "(a) Independent Test Top-Rank Hits@20 Reversal (3-Seed Mean)",
        fontweight="bold", pad=9
    )
    ax1.set_xticks(x)
    ax1.set_xticklabels(ds_names)
    ax1.set_ylabel("测试集 Hits@20 (%)" if cn else "Test Hits@20 (%)")
    ax1.set_ylim(0, 78)
    ax1.legend(frameon=False, ncol=2, loc="upper left")

    # Panel (b)
    _clean_ax(ax2, "y")
    fp_ds    = ["Amazon-Computers", "Actor", "ogbl-collab"]
    fp_ncn   = [282.4, 75.7,  26.1]
    fp_ncnc  = [377.3, 116.0, 29.4]
    fp_veri  = [222.9, 85.3,  30.5]
    fp_verih = [210.7, 101.2, 28.1]
    x2 = np.arange(len(fp_ds))

    ax2.bar(x2 - 1.5*w, fp_ncn,   w, color=C_NCN,   edgecolor=C_DARK, lw=0.55, zorder=3)
    ax2.bar(x2 - 0.5*w, fp_ncnc,  w, color=C_NCNC,  edgecolor=C_DARK, lw=0.55, zorder=3)
    ax2.bar(x2 + 0.5*w, fp_veri,  w, color=C_VERI,  edgecolor=C_DARK, lw=0.55, zorder=3)
    ax2.bar(x2 + 1.5*w, fp_verih, w, color=C_VERIH, edgecolor=C_DARK, lw=0.55, zorder=3)

    ax2.text(0 - 0.5*w, 377.3 + 7, "377.3", ha="center", va="bottom", fontsize=7.6, color=C_NCNC, fontweight="bold")
    ax2.text(0 + 1.5*w, 210.7 + 9, "210.7\n(-44.2%)", ha="center", va="bottom", fontsize=7.8, color=C_VERIH, fontweight="bold")
    ax2.text(1 - 0.5*w, 116.0 + 7, "116.0", ha="center", va="bottom", fontsize=7.6, color=C_NCNC, fontweight="bold")
    ax2.text(1 + 0.85*w, 116.0 + 30, "VeriNCN: 85.3\n(-26.5%)", ha="center", va="bottom", fontsize=7.6, color=C_VERI, fontweight="bold")
    ax2.annotate("", xy=(1 + 0.5*w, 87.5), xytext=(1 + 0.85*w, 142),
                 arrowprops=dict(arrowstyle="->", color=C_VERI, lw=0.85, shrinkA=2, shrinkB=2))
    ax2.text(2 + 1.5*w, 30.5 + 8, "28.1\n(-4.4%)", ha="center", va="bottom", fontsize=7.6, color=C_VERIH, fontweight="bold")

    ax2.set_title(
        "(b) Top-20 假阳性最大端点度均值（越低枢纽偏置越弱）" if cn
        else "(b) Top-20 FP Mean Max Degree (Lower = Less Hub Bias)",
        fontweight="bold", pad=9
    )
    ax2.set_xticks(x2)
    ax2.set_xticklabels(fp_ds)
    ax2.set_ylabel("平均最大端点度" if cn else "Mean Max Endpoint Degree")
    ax2.set_ylim(0, 440)

    plt.tight_layout(w_pad=2.2)
    _save_both(fig, out_dir, "fig3_degradation_reversal_test")


# ===========================================================================
# Fig. 4: Stage-4 Ablation Ladder, Three-Tier Attribution & Leave-One-Out
# ===========================================================================
def plot_fig4_ablation(out_dir: Path, lang: str = "EN"):
    cn = (lang == "CN")
    fig, axes = plt.subplots(
        1, 3, figsize=(14.8, 4.45), dpi=300, gridspec_kw={"width_ratios": [1.18, 1.08, 1.16]}
    )

    # Panel (a): Suite A Accumulation Ladder
    ax = axes[0]
    _clean_ax(ax, "y")
    stages = ["S0\nNCNC+m", "S1\n+SALC", "S2\n+TVD", "S3\n+VETU", "S4\n+RAVD\n(BCE)"]
    xs = np.arange(len(stages))
    # Exact values matching Table 7 & Sec. 6.3 (Coauthor-CS S3->S4 = 81.13->83.77 = +2.64 pp)
    trajs = {
        "Photo":       [0.00, -0.54, -0.19, -0.06, +5.06],
        "Coauthor-CS": [0.00, -0.36, +0.59, +0.76, +3.40],
        "Computers":   [0.00, +0.37, -0.43, -0.28, +2.31],
        "Actor":       [0.00, -1.48, -1.59, -1.75, +2.39],
        "PubMed":      [0.00, -0.17, +1.30, +0.85, +2.09],
        "9-DS Mean":   [0.00, -0.24, -0.18, +0.13, +2.05],
    }
    lbl_map = {
        "Photo": "Photo", "Coauthor-CS": "Coauthor-CS", "Computers": "Computers",
        "Actor": "Actor", "PubMed": "PubMed",
        "9-DS Mean": "9 图均值" if cn else "9-DS Mean",
    }
    styles = {
        "Photo":       dict(color=C_VERI,  ls="-",  marker="o", lw=1.55, ms=5.0),
        "Coauthor-CS": dict(color=C_VERIH, ls="-",  marker="s", lw=1.55, ms=4.8),
        "Computers":   dict(color=C_GOLD,  ls="--", marker="^", lw=1.40, ms=5.0),
        "Actor":       dict(color=C_NCNC,  ls="--", marker="D", lw=1.40, ms=4.6),
        "PubMed":      dict(color=C_NCN,   ls=":",  marker="v", lw=1.40, ms=5.0),
        "9-DS Mean":   dict(color="#111827", ls="-", marker="*", lw=2.40, ms=8.0),
    }
    ax.axhline(0.0, color=C_DARK, lw=0.75, ls=":", zorder=1)
    ax.axvspan(3.0, 4.32, color="#E8F0F8", alpha=0.70, zorder=0)
    for name, ys in trajs.items():
        ax.plot(xs, ys, label=lbl_map[name], **styles[name], zorder=4 if name == "9-DS Mean" else 3)

    ax.text(4.08, 5.06, "+5.06", va="center", ha="left", fontsize=7.6, color=C_VERI, fontweight="bold")
    ax.text(4.08, 3.40, "+3.40", va="center", ha="left", fontsize=7.6, color=C_VERIH, fontweight="bold")
    ax.text(4.08, 1.92, "+2.05", va="center", ha="left", fontsize=7.8, color="#111827", fontweight="bold")

    ax.text(
        3.50, 4.85,
        "RAVD\n协同跃升" if cn else "RAVD\nSynergy\nJump",
        ha="center", va="center", fontsize=8.2, color=C_VERI, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=C_VERI, lw=0.7, alpha=0.9)
    )
    ax.set_title(
        "(a) Suite A 累积阶梯消融（相对 S0 增量）" if cn
        else "(a) Suite A Accumulation Ladder ($\\Delta$ vs. S0)",
        fontweight="bold", pad=9
    )
    ax.set_xticks(xs)
    ax.set_xticklabels(stages, fontsize=8.1)
    # Use Unicode Δ in CN to avoid mathtext CJK fallback issue
    ax.set_ylabel("测试集主指标增量 Δ (pp)" if cn else "Test Pure Gain $\\Delta$ (pp)")
    ax.set_xlim(-0.22, 4.55)
    ax.set_ylim(-2.35, 6.25)
    ax.legend(frameon=False, ncol=2, loc="upper left", fontsize=7.8, columnspacing=1.0, handlelength=2.0)

    # Panel (b): Three-Tier Causal Attribution
    ax = axes[1]
    _clean_ax(ax, "y")
    tier_names = (
        ["NCNC\n基线", "纯 MLP\n等容量", "S0\n冷负例", "乱序\n7/8 φq", "VeriNCN\nBCE", "VeriNCN-H\n完整版"]
        if cn else
        ["NCNC\nBase", "Pure-MLP\nCapacity", "S0\nMargin", "Shuffled\n7/8 $\\phi_q$", "VeriNCN\nBCE", "VeriNCN-H\nFull"]
    )
    tier_vals = [75.84, 75.98, 75.90, 77.80, 77.95, 77.93]
    tier_cols = [C_NCNC, C_LIGHT, "#B8A99A", C_GOLD, C_VERI, C_VERIH]
    xt = np.arange(len(tier_names))
    ax.axhline(75.84, color=C_NCNC, lw=0.85, ls="--", alpha=0.65, zorder=2)
    ax.bar(xt, tier_vals, width=0.56, color=tier_cols, edgecolor=C_DARK, lw=0.65, zorder=3)
    for xi, v in zip(xt, tier_vals):
        delta = v - 75.84
        lbl = f"{v:.2f}%" if xi == 0 else f"{v:.2f}%\n({delta:+.2f})"
        ax.text(xi, v + 0.08, lbl, ha="center", va="bottom", fontsize=7.5,
                color=C_DARK, fontweight="bold" if xi >= 3 else "normal")
    ax.set_title(
        "(b) 三层因果归因对照（9 图均值）" if cn
        else "(b) Three-Tier Causal Attribution (9-Graph Mean)",
        fontweight="bold", pad=9
    )
    ax.set_xticks(xt)
    ax.set_xticklabels(tier_names, fontsize=7.9)
    ax.set_ylabel("9 图均值测试集 Pure (%)" if cn else "9-Graph Mean Test Pure (%)")
    ax.set_ylim(74.8, 78.85)

    # Panel (c): Same-Loss Suite B Leave-One-Out Heatmap
    ax = axes[2]
    b_ds = ["Computers", "Photo", "Coauthor-CS", "PubMed", "Actor", "Cora*"]
    b_cols = (
        ["去 3-hop\n(B1)", "去 LOO\n(B2)", "去共鸣\n(B3)", "去失衡\n(B4)", "去 LN\n(B5)"]
        if cn else
        ["w/o 3-hop\n(B1)", "w/o LOO\n(B2)", "w/o Cons\n(B3)", "w/o Asym\n(B4)", "w/o LN\n(B5)"]
    )
    mat = np.array([
        [-0.69, -0.40, -1.34, -0.96, -0.51],
        [-0.99, -0.43, -0.11, -0.22, +0.05],
        [-0.38, +0.04, -0.42, -0.25, -0.17],
        [-0.40, +0.42, -0.21, -0.03, +0.13],
        [-0.40, +0.32, +0.64, +0.51, +0.92],
        [+0.03, +0.03, +0.31, +0.03, +0.25],
    ])
    im = ax.imshow(mat, cmap="RdBu", vmin=-1.35, vmax=1.35, aspect="auto")
    ax.set_xticks(np.arange(len(b_cols)) - 0.5, minor=True)
    ax.set_yticks(np.arange(len(b_ds)) - 0.5, minor=True)
    ax.grid(which="minor", color="white", linestyle="-", linewidth=1.1)
    ax.tick_params(which="minor", bottom=False, left=False)

    ax.set_xticks(np.arange(len(b_cols)))
    ax.set_xticklabels(b_cols, fontsize=8.1)
    ax.set_yticks(np.arange(len(b_ds)))
    ax.set_yticklabels(b_ds, fontsize=8.5)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat[i, j]
            txt_c = "white" if abs(v) > 0.78 else C_DARK
            ax.text(j, i, f"{v:+.2f}", ha="center", va="center", fontsize=8.2,
                    color=txt_c, fontweight="bold" if v <= -0.35 else "normal")
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.035)
    cbar.ax.tick_params(labelsize=7.8)
    cbar.set_label(
        "相对完整 VeriNCN-H 增量 (pp)" if cn else "$\\Delta$ vs. Full VeriNCN-H (pp)",
        fontsize=8.2
    )
    ax.set_title(
        "(c) 同损失 Suite B 留一子项消融 (μ=0.08)" if cn
        else "(c) Same-Loss Suite B Leave-One-Out ($\\mu=0.08$)",
        fontweight="bold", pad=9
    )
    ax.set_xlabel(
        "*Cora H@100 趋于饱和；各子项移除后 H@20 下降 -0.72 至 -5.43 pp" if cn
        else "*Cora H@100 near-sat.; H@20 drops -0.72 to -5.43 pp",
        fontsize=7.6, color=C_MUTED, labelpad=5
    )

    plt.tight_layout(w_pad=1.8)
    _save_both(fig, out_dir, "fig4_ablation_causal_test")


# ===========================================================================
# Fig. 5: Learned Scalars & Operator Weight Norms (with 3-Seed ±1 SD Bars)
# ===========================================================================
def plot_fig5_learned_scalars(out_dir: Path, lang: str = "EN"):
    cn = (lang == "CN")
    ds = ["PubMed", "CiteSeer", "Chameleon", "Cora", "Coauthor-CS", "ogbl-collab", "Actor", "Photo", "Computers"]

    # Exact 3-seed mean & SD from FINAL_LEARNED_SCALARS_9DS.csv (verincn_h_clean_bce)
    gamma_rel    = np.array([+0.1490, +0.0812, +0.0588, +0.0086, -0.0385, -0.0453, -0.0619, -0.0922, -0.1080])
    gamma_rel_sd = np.array([ 0.1241,  0.0079,  0.0748,  0.0036,  0.0165,  0.0785,  0.0486,  0.0320,  0.0395])

    tvd_cons     = np.array([2.5192, 2.0156, 0.9447, 1.2276, 1.4673, 0.2323, 1.8827, 1.6312, 1.1636])
    tvd_cons_sd  = np.array([0.3493, 0.3804, 0.1637, 1.1557, 0.4665, 0.4023, 0.2401, 0.1310, 0.3343])

    tvd_asym     = np.array([1.3433, 1.5238, 0.8612, 0.6996, 0.8571, 0.6441, 2.2109, 1.3529, 1.2715])
    tvd_asym_sd  = np.array([0.2461, 0.1087, 0.1493, 0.3544, 0.3231, 1.1156, 0.5260, 0.5156, 0.3630])

    ravd_gate    = np.array([0.5349, 0.7089, 0.3118, 0.1155, 0.8284, 0.3045, 0.6874, 0.6517, 0.5510])
    ravd_gate_sd = np.array([0.1250, 0.0532, 0.0179, 0.1134, 0.1258, 0.5275, 0.1202, 0.0549, 0.1065])

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(12.4, 4.2), dpi=300, gridspec_kw={"width_ratios": [1.05, 1.05]}
    )

    # Panel (a): Horizontal bar with ±1 SD error bars
    _clean_ax(ax1, "x")
    y = np.arange(len(ds))
    cols = [C_VERI if v >= 0 else C_NCNC for v in gamma_rel]
    ax1.barh(
        y, gamma_rel, xerr=gamma_rel_sd, height=0.60, color=cols,
        edgecolor=C_DARK, lw=0.6, zorder=3,
        error_kw=dict(ecolor=C_DARK, elinewidth=0.95, capsize=2.5, capthick=0.9, zorder=4)
    )
    ax1.axvline(0.0, color=C_DARK, lw=0.95, zorder=2)

    for yi, v, sd in zip(y, gamma_rel, gamma_rel_sd):
        if v >= 0:
            x_txt = v + sd + 0.008
            ha = "left"
        else:
            x_txt = v - sd - 0.008
            ha = "right"
        ax1.text(x_txt, yi, f"{v:+.3f}", va="center", ha=ha, fontsize=8.0, color=C_DARK, fontweight="bold")

    ax1.set_yticks(y)
    ax1.set_yticklabels(ds)
    ax1.invert_yaxis()
    ax1.set_xlim(-0.22, 0.355)
    ax1.set_xlabel(
        "收敛后的 LOO 校准标量 γ_rel（3 种子均值 ± SD）" if cn
        else "Learned LOO Calibration Scalar $\\gamma_{\\mathrm{rel}}$ (3-Seed Mean $\\pm$ SD)"
    )
    ax1.set_title(
        "(a) LOO 去偏标量跨图谱体制自发符号分叉" if cn
        else "(a) Spontaneous Sign Bifurcation of LOO Debiasing",
        fontweight="bold", pad=9
    )
    p_pos = mpatches.Patch(
        facecolor=C_VERI, edgecolor=C_DARK, lw=0.5,
        label="正值：稀疏／高闭合图谱锐化" if cn else "Positive: Sparse / High-Closure Sharpening"
    )
    p_neg = mpatches.Patch(
        facecolor=C_NCNC, edgecolor=C_DARK, lw=0.5,
        label="负值：枢纽／异配图谱抑制" if cn else "Negative: Hub / Heterophilic Suppression"
    )
    ax1.legend(handles=[p_pos, p_neg], frameon=False, loc="lower right", fontsize=7.9)

    # Panel (b): Grouped bar with ±1 SD error bars (lower clipped at 0 for norms)
    _clean_ax(ax2, "y")
    x = np.arange(len(ds))
    w = 0.26
    err_kw = dict(ecolor=C_DARK, elinewidth=0.8, capsize=2.0, capthick=0.8, zorder=4)
    ax2.bar(
        x - w, tvd_cons, w,
        yerr=[np.minimum(tvd_cons, tvd_cons_sd), tvd_cons_sd],
        label=("TVD 共鸣流 ||W_cons||_F" if cn else "TVD Consonance $\\|W_{\\mathrm{cons}}\\|_F$"),
        color=C_VERIH, edgecolor=C_DARK, lw=0.5, zorder=3, error_kw=err_kw
    )
    ax2.bar(
        x, tvd_asym, w,
        yerr=[np.minimum(tvd_asym, tvd_asym_sd), tvd_asym_sd],
        label=("TVD 失衡流 ||W_asym||_F" if cn else "TVD Asymmetry $\\|W_{\\mathrm{asym}}\\|_F$"),
        color=C_GOLD, edgecolor=C_DARK, lw=0.5, zorder=3, error_kw=err_kw
    )
    ax2.bar(
        x + w, ravd_gate, w,
        yerr=[np.minimum(ravd_gate, ravd_gate_sd), ravd_gate_sd],
        label=("RAVD 门控 ||W_gate||_F" if cn else "RAVD Gate $\\|W_{\\mathrm{gate}}\\|_F$"),
        color=C_VERI, edgecolor=C_DARK, lw=0.5, zorder=3, error_kw=err_kw
    )
    ax2.set_xticks(x)
    ax2.set_xticklabels(ds, rotation=28, ha="right", fontsize=8.4)
    ax2.set_ylabel("Frobenius 权重范数（均值 ± SD）" if cn else "Frobenius Weight Norm (Mean $\\pm$ SD)")
    # Extra top headroom so Actor's error bar cap (2.74) never touches legend
    ax2.set_ylim(0, 3.65)
    ax2.set_title(
        "(b) 跨图谱体制收敛后的核心算子权重范数" if cn
        else "(b) Converged Operator Weight Norms Across Regimes",
        fontweight="bold", pad=9
    )
    ax2.legend(frameon=False, loc="upper right", fontsize=8.0)

    plt.tight_layout(w_pad=2.0)
    _save_both(fig, out_dir, "fig5_learned_scalars_test")


# ===========================================================================
# Fig. 6: Large-Scale ogbl-collab Accuracy-Memory Trade-Off (3-Seed SD Bars)
# ===========================================================================
def plot_fig_pareto_collab(out_dir: Path, lang: str = "EN"):
    cn = (lang == "CN")
    # Exact values & 3-seed SDs from FINAL_COMBINED_TEST_TABLES_9DS.csv (ogbl_collab)
    pts = [
        ("VeriNCN",     1707.2, 65.59, 0.98, 77.92, C_VERI,    "*"),
        ("VeriNCN-H",   1717.5, 65.36, 1.06, 77.93, C_VERIH,   "P"),
        ("CORE (26)",   1624.4, 65.36, 0.97, 77.31, "#4C72B0", "s"),
        ("IECNC (25)",  1691.2, 64.74, 1.40, 77.47, "#55A868", "D"),
        ("NCNC",        1618.9, 64.21, 3.18, 75.84, C_NCNC,    "o"),
        ("OCN-Clean",   1701.1, 63.31, 0.46, 74.95, "#8172B3", "^"),
        ("NCN",         1605.9, 63.22, 0.54, 75.03, C_NCN,     "v"),
        ("MPLP+ (24)",  5028.8, 60.36, 1.11, 77.54, C_GOLD,    "X"),
        ("HL-GNN (24)", 5331.3, 40.49, 0.46, 65.90, "#8C96A4", "d"),
    ]

    fig, ax = plt.subplots(figsize=(6.8, 4.35), dpi=300)
    _clean_ax(ax, "both")

    # Subtle shaded low-memory linear regime (< 2.0 GiB)
    ax.axvspan(1.30, 1.98, color="#EDF4FA", alpha=0.75, zorder=0)
    ax.text(
        1.64, 38.4,
        "线性显存区间 (< 2 GiB)" if cn else "Linear-Memory Regime (< 2 GiB)",
        ha="center", va="bottom", fontsize=7.6, color=C_VERI, fontweight="bold"
    )

    # Clear ~3.0x memory-savings double arrow between linear cluster & MPLP+
    ax.annotate(
        "", xy=(4.86, 51.5), xytext=(2.02, 51.5),
        arrowprops=dict(arrowstyle="<->", color=C_VERI, lw=1.1, ls="--")
    )
    ax.text(
        3.44, 52.3,
        "峰值显存降低约 3.0×" if cn else "~3.0× Lower Peak Memory",
        ha="center", va="bottom", fontsize=7.9, color=C_VERI, fontweight="bold"
    )

    callout = {
        "VeriNCN":     (2.12, 69.5, "left"),
        "VeriNCN-H":   (2.12, 65.5, "left"),
        "CORE (26)":   (0.38, 68.8, "left"),
        "IECNC (25)":  (2.12, 61.3, "left"),
        "NCNC":        (0.38, 61.2, "left"),
        "OCN-Clean":   (2.12, 56.8, "left"),
        "NCN":         (0.38, 55.6, "left"),
        "MPLP+ (24)":  (4.78, 65.8, "center"),
        "HL-GNN (24)": (4.42, 45.2, "center"),
    }

    for name, vram, h50, sd, m9, col, mk in pts:
        xv = vram / 1024.0
        ms = 165 if mk == "*" else (100 if name == "VeriNCN-H" else 64)
        ax.errorbar(
            xv, h50, yerr=sd, fmt="none", ecolor=col, elinewidth=1.05,
            capsize=2.4, capthick=0.9, alpha=0.75, zorder=3
        )
        ax.scatter(xv, h50, s=ms, color=col, marker=mk, edgecolor=C_DARK, lw=0.75, zorder=5)
        tx, ty, ha = callout[name]
        lbl = f"{name} ({'9图' if cn else '9-DS'}: {m9:.2f}%)"
        ax.annotate(
            lbl,
            xy=(xv, h50), xytext=(tx, ty), ha=ha, va="center",
            fontsize=7.7, color=C_DARK,
            fontweight="bold" if "VeriNCN" in name else "normal",
            arrowprops=dict(arrowstyle="-", color="#9AA5B1", lw=0.75, shrinkA=2, shrinkB=4),
            zorder=6,
        )

    ax.set_xlabel(
        "ogbl-collab 峰值显存占用 (GiB)" if cn else "Peak GPU Memory on ogbl-collab (GiB)"
    )
    ax.set_ylabel(
        "ogbl-collab 测试集 Hits@50 (% ± SD)" if cn else "ogbl-collab Test Hits@50 (% ± SD)"
    )
    ax.set_title(
        "大规模 ogbl-collab（235K 节点）精度–显存权衡" if cn
        else "Accuracy–Memory Trade-Off on Large-Scale ogbl-collab (235K Nodes)",
        fontweight="bold", pad=10
    )
    ax.set_xlim(0.30, 5.85)
    ax.set_ylim(37.2, 72.2)

    plt.tight_layout()
    _save_both(fig, out_dir, "fig_external_pareto_test")


def main():
    parser = argparse.ArgumentParser(description="Generate polished EN/CN VeriNCN vector figures (Fig. 3–6).")
    parser.add_argument("--lang", choices=["EN", "CN", "BOTH"], default="BOTH")
    parser.add_argument("--out-en", type=Path, default=Path("figures_EN"))
    parser.add_argument("--out-cn", type=Path, default=Path("figures_CN"))
    args = parser.parse_args()

    langs = [("EN", args.out_en), ("CN", args.out_cn)] if args.lang == "BOTH" else [
        (args.lang, args.out_en if args.lang == "EN" else args.out_cn)
    ]
    for lang, out_dir in langs:
        configure_style(lang)
        plot_fig3_degradation_reversal(out_dir, lang)
        plot_fig4_ablation(out_dir, lang)
        plot_fig5_learned_scalars(out_dir, lang)
        plot_fig_pareto_collab(out_dir, lang)
        print(f"[OK] Generated polished {lang} vector figures (Fig. 3–6) in: {out_dir.resolve()}")


if __name__ == "__main__":
    main()
