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
import matplotlib.gridspec as gridspec
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
import csv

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
# Fig. 3: Top-Rank Hits@20 Reversal & Relative Top-20 FP Hub-Degree Bias
# ===========================================================================
def plot_fig3_degradation_reversal(out_dir: Path, lang: str = "EN", preview_png: Path = None):
    cn = (lang == "CN")

    # Panel (a) exact 7-group data
    ds_names = [
        "Photo", "Computers", "Coauthor-CS", "ogbl-collab", "Actor", "PubMed",
        "9 图均值" if cn else "9-Graph Mean"
    ]
    ncn_h20   = [30.12, 36.50, 66.94, 50.67, 20.96, 50.82, 53.72]
    ncnc_h20  = [20.40, 32.86, 60.15, 48.22, 17.09, 55.09, 51.42]
    veri_h20  = [32.90, 39.00, 62.62, 55.24, 20.49, 60.23, 55.75]
    verih_h20 = [33.34, 39.09, 63.03, 54.13, 22.76, 58.50, 55.76]

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13.2, 4.6), dpi=300,
        gridspec_kw={"width_ratios": [1.48, 1.0]}
    )
    fig.patch.set_facecolor("#FFFFFF")

    # -----------------------------------------------------------------------
    # Panel (a): Independent Test Top-Rank Hits@20 Reversal (3-Seed Mean)
    # -----------------------------------------------------------------------
    _clean_ax(ax1, "y")
    ax1.set_facecolor("#FFFFFF")
    x = np.arange(len(ds_names))
    w = 0.19

    # Highlight 9-Graph Mean column & regime dividers
    ax1.axvspan(5.5, 6.52, color="#F4F7FB", zorder=0)
    ax1.axvline(4.5, color="#B8C2CE", lw=0.85, ls=":", zorder=1)
    ax1.axvline(5.5, color="#B8C2CE", lw=0.85, ls=":", zorder=1)

    ax1.bar(x - 1.5*w, ncn_h20,   w, label="NCN (1-hop)",
            color=C_NCN, edgecolor=C_DARK, lw=0.6, zorder=3)
    ax1.bar(x - 0.5*w, ncnc_h20,  w, label="NCNC (宿主基线)" if cn else "NCNC (Host)",
            color=C_NCNC, edgecolor=C_DARK, lw=0.6, zorder=3)
    ax1.bar(x + 0.5*w, veri_h20,  w, label="VeriNCN",
            color=C_VERI, edgecolor=C_DARK, lw=0.6, zorder=3)
    ax1.bar(x + 1.5*w, verih_h20, w, label="VeriNCN-H",
            color=C_VERIH, edgecolor=C_DARK, lw=0.6, zorder=3)

    # Regime header labels inside Panel (a)
    ax1.text(2.0, 77.8,
             "非引文图（退化与逆转区）" if cn else "Non-Citation Regimes (Degradation & Reversal)",
             ha="center", va="center", fontsize=8.3, style="italic", color=C_MUTED)
    ax1.text(5.0, 77.8,
             "引文图" if cn else "Citation",
             ha="center", va="center", fontsize=8.3, style="italic", color=C_MUTED)
    ax1.text(6.0, 77.8,
             "9 图均值" if cn else "9-Graph Mean",
             ha="center", va="center", fontsize=8.4, fontweight="bold", color=C_DARK)

    # De-cluttered annotations:
    # (i) per-group thin dashed NCN baseline across the cluster
    # (ii) red drop label above NCNC when NCNC < NCN
    # (iii) bold teal/navy net-gain (+X.XX pp) above best VeriNCN/VeriNCN-H
    for i in range(len(ds_names)):
        ax1.hlines(ncn_h20[i], x[i] - 2.05*w, x[i] + 2.05*w,
                   colors="#8E99A8", linestyles="--", linewidths=0.85, zorder=2)

        drop = ncnc_h20[i] - ncn_h20[i]
        if drop < 0:
            y_drop = ncnc_h20[i] + 1.05
            if i in (2, 3, 6):
                y_drop = ncnc_h20[i] + 0.85
            ax1.text(
                x[i] - 0.5*w, y_drop, f"{drop:.2f}",
                ha="center", va="bottom", fontsize=6.8, color=C_NCNC, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.08", fc="#FFFFFF", ec="none", alpha=0.88),
                zorder=6
            )

        if verih_h20[i] >= veri_h20[i]:
            best_v = verih_h20[i]
            best_x = x[i] + 1.25*w
            best_col = C_VERIH
        else:
            best_v = veri_h20[i]
            best_x = x[i] + 0.85*w
            best_col = C_VERI
        gain = best_v - ncnc_h20[i]
        y_gain = max(best_v, ncn_h20[i]) + 2.5 if i != 2 else max(best_v + 3.2, ncn_h20[i] + 1.8)
        ax1.text(
            best_x, y_gain, f"+{gain:.2f} pp",
            ha="center", va="bottom", fontsize=8.0, color=best_col, fontweight="bold",
            zorder=6
        )

    ax1.set_title(
        "(a) 独立测试集前排 Hits@20 退化逆转（3 种子均值）" if cn
        else "(a) Independent Test Top-Rank Hits@20 Reversal (3-Seed Mean)",
        fontweight="bold", fontsize=10.8, color=C_DARK, pad=10
    )
    ax1.set_xticks(x)
    ax1.set_xticklabels(ds_names, fontsize=8.7)
    ax1.set_ylabel("测试集 Hits@20 (%)" if cn else "Test Hits@20 (%)", fontsize=9.8, color=C_DARK)
    ax1.set_xlim(-0.56, 6.52)
    ax1.set_ylim(0, 82)
    ax1.set_yticks([0, 10, 20, 30, 40, 50, 60, 70, 80])

    # -----------------------------------------------------------------------
    # Panel (b): Relative Top-20 FP Hub-Degree Bias (Normalized to NCN = 1.00x)
    # -----------------------------------------------------------------------
    _clean_ax(ax2, "y")
    fp_ds = ["Computers", "Actor", "ogbl-collab", "9 图均值" if cn else "9-Graph Mean"]
    raw_ncn   = np.array([282.4,  75.7, 26.1, 81.3])
    raw_ncnc  = np.array([377.3, 116.0, 29.4, 93.3])
    raw_veri  = np.array([222.9,  85.3, 30.5, 77.8])
    raw_verih = np.array([210.7, 101.2, 28.1, 79.4])

    r_ncn   = raw_ncn   / raw_ncn
    r_ncnc  = raw_ncnc  / raw_ncn
    r_veri  = raw_veri  / raw_ncn
    r_verih = raw_verih / raw_ncn

    x2 = np.arange(len(fp_ds))
    w2 = 0.19

    # Background regime shading: y > 1.0 light warm coral, y < 1.0 light mint teal; 9-Graph Mean highlighted
    split_frac = (2.5 - (-0.54)) / (3.54 - (-0.54))
    ax2.axhspan(1.0, 1.90, xmin=0.0, xmax=split_frac, color="#FDF5F3", zorder=0)
    ax2.axhspan(0.0, 1.0,  xmin=0.0, xmax=split_frac, color="#F2F8F7", zorder=0)
    ax2.axvspan(2.5, 3.54, color="#F4F7FB", zorder=0)
    ax2.axvline(2.5, color="#B8C2CE", lw=0.85, ls=":", zorder=1)
    ax2.axhline(1.0, color="#6B7A8C", lw=1.1, ls="--", zorder=2)

    ax2.bar(x2 - 1.5*w2, r_ncn,   w2, color=C_NCN,   edgecolor=C_DARK, lw=0.6, zorder=3)
    ax2.bar(x2 - 0.5*w2, r_ncnc,  w2, color=C_NCNC,  edgecolor=C_DARK, lw=0.6, zorder=3)
    ax2.bar(x2 + 0.5*w2, r_veri,  w2, color=C_VERI,  edgecolor=C_DARK, lw=0.6, zorder=3)
    ax2.bar(x2 + 1.5*w2, r_verih, w2, color=C_VERIH, edgecolor=C_DARK, lw=0.6, zorder=3)

    # Compact two-row micro-pills in top-left whitespace explaining upper/lower shaded zones
    ax2.text(
        -0.48, 1.81,
        "▲ > 1.0×：枢纽膨胀区" if cn else "▲ > 1.0×: Hub Inflation",
        ha="left", va="center", fontsize=6.6, style="italic", color="#9B3423", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.15", fc="#FDF5F3", ec="#E4BFB7", lw=0.65),
        zorder=6
    )
    ax2.text(
        -0.48, 1.69,
        "▼ < 1.0×：偏置压降区" if cn else "▼ < 1.0×: Lower Hub Bias",
        ha="left", va="center", fontsize=6.6, style="italic", color="#14534F", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.15", fc="#F2F8F7", ec="#B8DBD7", lw=0.65),
        zorder=6
    )
    ax2.text(3.0, 1.81,
             "9 图均值" if cn else "9-Graph Mean",
             ha="center", va="center", fontsize=8.4, fontweight="bold", color=C_DARK)

    # NCN baseline raw degree ticks (crisp 6.5pt centered on gray bar, clearing both left divider & right red bar)
    for i, val in enumerate(raw_ncn):
        ax2.text(x2[i] - 1.5*w2, 1.022, f"{val:.1f}",
                 ha="center", va="bottom", fontsize=6.5, color=C_MUTED, zorder=5)

    def _call(ax, xy, xytext, text, color, ha="center", fs=7.3, pad=0.14, conn=None):
        ap = dict(arrowstyle="-", color=color, lw=0.75, shrinkA=1, shrinkB=2)
        if conn is not None:
            ap["connectionstyle"] = conn
        ax.annotate(
            text, xy=xy, xytext=xytext,
            ha=ha, va="bottom", fontsize=fs, color=color, fontweight="bold",
            linespacing=1.15,
            bbox=dict(boxstyle=f"round,pad={pad}", fc="#FFFFFF", ec="none", alpha=0.88),
            arrowprops=ap,
            zorder=7
        )

    # Group 0: Computers (nudged +0.07 right for symmetric white margin between red bar & Actor 75.7)
    ax2.text(0 - 0.5*w2, r_ncnc[0] + 0.03, f"{r_ncnc[0]:.2f}×\n({raw_ncnc[0]:.1f})",
             ha="center", va="bottom", fontsize=7.3, color=C_NCNC, fontweight="bold", linespacing=1.15, zorder=6)
    _call(ax2, (0 + 1.65*w2, r_verih[0] + 0.01), (0.405, 1.15),
          f"{r_verih[0]:.2f}×\n({raw_verih[0]:.1f}, -44.2%)", C_VERIH, fs=6.6, pad=0.08)

    # Group 1: Actor (orthogonal angle leader goes left above green bar, then straight down to blue bar top)
    ax2.text(1 - 0.5*w2, r_ncnc[1] + 0.03, f"{r_ncnc[1]:.2f}×\n({raw_ncnc[1]:.1f})",
             ha="center", va="bottom", fontsize=7.3, color=C_NCNC, fontweight="bold", linespacing=1.15, zorder=6)
    _call(ax2, (1 + 0.5*w2, r_veri[1] + 0.01), (1.48, 1.58),
          f"{r_veri[1]:.2f}×\n({raw_veri[1]:.1f}, -26.5%)", C_VERI, fs=7.0, pad=0.10,
          conn="angle,angleA=180,angleB=90,rad=2")

    # Group 2: ogbl-collab (short leader line for NCNC, clean horizontal & vertical separation from teal label)
    _call(ax2, (2 - 0.5*w2, r_ncnc[2] + 0.01), (1.80, 1.27),
          f"{r_ncnc[2]:.2f}×\n({raw_ncnc[2]:.1f})", C_NCNC, fs=7.0, pad=0.09)
    _call(ax2, (2 + 1.5*w2, r_verih[2] + 0.01), (2.29, 1.35),
          f"{r_verih[2]:.2f}×\n({raw_verih[2]:.1f}, -4.4%)", C_VERIH, fs=6.8, pad=0.09)

    # Group 3: 9-Graph Mean
    ax2.text(3 - 0.5*w2, r_ncnc[3] + 0.03, f"{r_ncnc[3]:.2f}×\n({raw_ncnc[3]:.1f})",
             ha="center", va="bottom", fontsize=7.4, color=C_NCNC, fontweight="bold", linespacing=1.15, zorder=6)
    _call(ax2, (3 + 0.5*w2, r_veri[3] + 0.01), (3.18, 1.40),
          f"{r_veri[3]:.2f}×\n({raw_veri[3]:.1f}, -16.6%)", C_VERI, fs=7.2, pad=0.11)

    ax2.set_title(
        "(b) Top-20 假阳性相对枢纽度偏置（以 NCN = 1.00× 归一化）" if cn
        else "(b) Relative Top-20 FP Hub-Degree Bias (Normalized to NCN = 1.00×)",
        fontweight="bold", fontsize=10.8, color=C_DARK, pad=10
    )
    ax2.set_xticks(x2)
    ax2.set_xticklabels(fp_ds, fontsize=8.7)
    ax2.set_ylabel("FP20 最大端点度比值（相对 NCN）" if cn else "FP20 Max Degree Ratio (vs. NCN)",
                   fontsize=9.8, color=C_DARK)
    ax2.set_xlim(-0.54, 3.54)
    ax2.set_ylim(0.0, 1.90)
    ax2.set_yticks([0.0, 0.5, 1.0, 1.5])

    # Shared top-center single-row legend in clean light-gray rounded box
    handles, labels = ax1.get_legend_handles_labels()
    leg = fig.legend(
        handles, labels,
        loc="upper center", bbox_to_anchor=(0.5, 1.00),
        ncol=4, frameon=True, fancybox=True, framealpha=1.0,
        facecolor="#FFFFFF", edgecolor="#D8DEE6",
        fontsize=9.0, handlelength=1.8, handleheight=0.85, columnspacing=1.8, borderpad=0.45
    )
    leg.get_frame().set_linewidth(0.85)

    plt.tight_layout(rect=[0.0, 0.0, 1.0, 0.90], w_pad=2.0)

    if preview_png is not None:
        preview_png.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(preview_png, dpi=300, bbox_inches="tight", pad_inches=0.06)
    _save_both(fig, out_dir, "fig3_degradation_reversal_test")


# ===========================================================================
# Fig. 4: Stage-4 Ablation Ladder, Three-Tier Attribution & Leave-One-Out
# ===========================================================================
def _draw_bracket(ax, x1, x2, y, h, color, lw=1.05, tick_down=True):
    dy = -h if tick_down else h
    ax.plot([x1, x1, x2, x2], [y + dy, y, y, y + dy], color=color, lw=lw, clip_on=False, zorder=6)


def plot_fig4_ablation(out_dir: Path, lang: str = "EN", preview_png: Path = None):
    cn = (lang == "CN")
    fig = plt.figure(figsize=(16.0, 5.05), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    gs = gridspec.GridSpec(
        1, 3, figure=fig,
        width_ratios=[1.20, 1.15, 1.25],
        wspace=0.34,
        left=0.052, right=0.945, top=0.84, bottom=0.175
    )
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[0, 2])

    # -----------------------------------------------------------------------
    # Panel (a): Suite A Accumulation Ladder (Δ vs. S0)
    # -----------------------------------------------------------------------
    _clean_ax(ax1, "y")
    ax1.set_facecolor("#FFFFFF")
    stages = ["S0\nNCNC+m", "S1\n+SALC", "S2\n+TVD", "S3\n+VETU", "S4\n+RAVD\n(BCE)"]
    xs = np.arange(len(stages))
    trajs = {
        "Photo":        [0.00, -0.54, -0.19, -0.06, +5.06],
        "Coauthor-CS":  [0.00, -0.36, +0.58, +0.76, +3.40],
        "Actor":        [0.00, -1.47, -1.59, -1.75, +2.39],
        "Computers":    [0.00, +0.37, -0.43, -0.28, +2.31],
        "PubMed":       [0.00, -0.17, +1.30, +0.85, +2.10],
        "9-Graph Mean": [0.00, -0.24, -0.18, +0.13, +2.05],
    }
    lbl_map = {
        "Photo": "Photo", "Coauthor-CS": "Coauthor-CS", "Actor": "Actor",
        "Computers": "Computers", "PubMed": "PubMed",
        "9-Graph Mean": "9 图均值" if cn else "9-Graph Mean",
    }
    styles = {
        "Photo":        dict(color=C_VERI,    ls="-",  marker="o", lw=1.65, ms=5.2),
        "Coauthor-CS":  dict(color=C_VERIH,   ls="-",  marker="s", lw=1.65, ms=5.0),
        "Actor":        dict(color=C_NCNC,    ls="--", marker="D", lw=1.45, ms=4.8),
        "Computers":    dict(color=C_GOLD,    ls="--", marker="^", lw=1.45, ms=5.2),
        "PubMed":       dict(color=C_NCN,     ls=":",  marker="v", lw=1.45, ms=5.2),
        "9-Graph Mean": dict(color="#1A202C", ls="-",  marker="*", lw=2.50, ms=8.5),
    }

    ax1.axhline(0.0, color="#64748B", lw=0.85, ls=":", zorder=1)
    ax1.axvspan(3.0, 4.0, color="#EDF4FA", zorder=0)

    for name, ys in trajs.items():
        ax1.plot(xs, ys, label=lbl_map[name], **styles[name],
                 zorder=5 if name == "9-Graph Mean" else 4)

    # RAVD Synergy Jump callout at top of S3-S4 band
    ax1.text(
        3.50, 5.82,
        "RAVD 协同跃升\n+1.92 pp（9 图均值）" if cn else "RAVD Synergy Jump\n+1.92 pp (9-Graph Mean)",
        ha="center", va="center", fontsize=7.5, color=C_VERI, fontweight="bold",
        linespacing=1.18,
        bbox=dict(boxstyle="round,pad=0.28", fc="#FFFFFF", ec=C_VERI, lw=0.85, alpha=0.96),
        zorder=6
    )

    # De-cluttered S4 right-side endpoint labels in strict descending vertical order
    ax1.text(4.09, 5.06, "+5.06", va="center", ha="left", fontsize=7.9, color=C_VERI, fontweight="bold", zorder=6)
    ax1.text(4.09, 3.40, "+3.40", va="center", ha="left", fontsize=7.9, color=C_VERIH, fontweight="bold", zorder=6)
    ax1.annotate(
        "+2.39", xy=(4.04, 2.39), xytext=(4.15, 2.66),
        va="center", ha="left", fontsize=7.8, color=C_NCNC, fontweight="bold",
        arrowprops=dict(arrowstyle="-", color=C_NCNC, lw=0.75, shrinkA=1, shrinkB=2),
        zorder=6
    )
    ax1.annotate(
        "+2.05", xy=(4.04, 2.05), xytext=(4.15, 1.74),
        va="center", ha="left", fontsize=8.0, color="#1A202C", fontweight="bold",
        arrowprops=dict(arrowstyle="-", color="#1A202C", lw=0.80, shrinkA=1, shrinkB=2),
        zorder=6
    )

    ax1.set_title(
        "(a) Suite A 累积阶梯消融（相对 S0 增量）" if cn
        else "(a) Suite A Accumulation Ladder (Δ vs. S0)",
        fontweight="bold", fontsize=10.8, color=C_DARK, pad=24
    )
    ax1.set_xticks(xs)
    ax1.set_xticklabels(stages, fontsize=8.1)
    ax1.set_ylabel("测试集主指标增量 Δ (pp)" if cn else "Test Pure Gain Δ vs. S0 (pp)", fontsize=9.4, color=C_DARK)
    ax1.set_xlim(-0.22, 4.68)
    ax1.set_ylim(-2.4, 6.5)
    yticks_a = [-2.4, -1.6, -0.8, 0.0, 0.8, 1.6, 2.4, 3.2, 4.0, 4.8, 5.6, 6.4]
    ax1.set_yticks(yticks_a)
    ax1.set_yticklabels([f"{t:+.1f}" if t > 0 else f"{t:.1f}" for t in yticks_a], fontsize=8.0)
    ax1.legend(
        frameon=False, ncol=2, loc="upper left",
        fontsize=7.6, columnspacing=0.9, handlelength=1.9, handletextpad=0.5, borderaxespad=0.45
    )

    # -----------------------------------------------------------------------
    # Panel (b): Three-Tier Causal Attribution (9-Graph Mean)
    # -----------------------------------------------------------------------
    _clean_ax(ax2, "y")
    ax2.set_facecolor("#FFFFFF")
    tier_names = (
        ["NCNC\n基线", "纯 MLP\n等容量", "S0\n冷负例", "乱序\n7/8 φq", "VeriNCN\nBCE", "VeriNCN-H\n完整版"]
        if cn else
        ["NCNC\nBase", "Pure-MLP\nCapacity", "S0\nMargin", "Shuffled\n7/8 $\phi_q$", "VeriNCN\nBCE", "VeriNCN-H\nFull"]
    )
    tier_vals = [75.84, 75.98, 75.90, 77.80, 77.95, 77.93]
    tier_cols = [C_NCNC, "#CBD5E1", "#C2B8AE", C_GOLD, C_VERI, C_VERIH]
    xt = np.arange(len(tier_names))

    ax2.axhline(75.84, color=C_NCNC, lw=0.95, ls="--", alpha=0.75, zorder=2)
    ax2.bar(xt, tier_vals, width=0.58, color=tier_cols, edgecolor=C_DARK, lw=0.65, zorder=3)

    for xi, v in zip(xt, tier_vals):
        delta = v - 75.84
        lbl = f"{v:.2f}%" if xi == 0 else f"{v:.2f}%\n({delta:+.2f})"
        ax2.text(
            xi, v + 0.06, lbl,
            ha="center", va="bottom", fontsize=7.3,
            color=C_DARK, fontweight="bold" if xi >= 3 else "normal",
            linespacing=1.12, zorder=5
        )

    # Three crisp non-overlapping tier brackets
    # Tier 1: across bars 1-2 (y=76.58)
    _draw_bracket(ax2, 0.72, 2.28, 76.58, 0.09, "#64748B", lw=0.95)
    ax2.text(
        1.50, 76.64,
        "第一层：基线对照\n(+0.06–0.14)" if cn else "Tier 1: Controls\n(+0.06–0.14)",
        ha="center", va="bottom", fontsize=7.1, color="#475569", fontweight="bold",
        linespacing=1.15, zorder=6
    )

    # Tier 2: across bar 3 only (y=78.48)
    _draw_bracket(ax2, 2.66, 3.34, 78.48, 0.09, "#8C5A14", lw=1.05)
    ax2.text(
        3.00, 78.55,
        "第二层：7/8 φq\n(一阶统计)" if cn else "Tier 2: 7/8 $\phi_q$\n(1st-Order)",
        ha="center", va="bottom", fontsize=7.3, color="#8C5A14", fontweight="bold",
        linespacing=1.14, zorder=6
    )

    # Tier 3: across bars 4-5 (y=79.18)
    _draw_bracket(ax2, 3.70, 5.30, 79.18, 0.09, C_VERI, lw=1.15)
    ax2.text(
        4.50, 79.25,
        "第三层：完整对齐\n(+1.45 Deg-M H20)" if cn else "Tier 3: Full Alignment\n(+1.45 Deg-M H20)",
        ha="center", va="bottom", fontsize=7.4, color=C_VERI, fontweight="bold",
        linespacing=1.14, zorder=6
    )

    ax2.set_title(
        "(b) 三层因果归因对照（9 图均值）" if cn
        else "(b) Three-Tier Causal Attribution (9-Graph Mean)",
        fontweight="bold", fontsize=10.8, color=C_DARK, pad=24
    )
    ax2.set_xticks(xt)
    ax2.set_xticklabels(tier_names, fontsize=7.9)
    ax2.set_ylabel("9 图均值测试集 Pure (%)" if cn else "9-Graph Mean Test Pure (%)", fontsize=9.4, color=C_DARK)
    ax2.set_xlim(-0.65, 5.75)
    ax2.set_ylim(74.8, 80.05)
    ax2.set_yticks([75, 76, 77, 78, 79])
    ax2.set_yticklabels(["75.0", "76.0", "77.0", "78.0", "79.0"], fontsize=8.2)

    # -----------------------------------------------------------------------
    # Panel (c): Same-Loss Suite B Leave-One-Out (μ = 0.08)
    # -----------------------------------------------------------------------
    b_ds = [
        "Computers", "Photo", "Coauthor-CS", "PubMed", "Actor", "Cora*",
        "5 图均值†" if cn else "5-DS Mean†"
    ]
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
        [-0.57, -0.01, -0.29, -0.19, +0.08],
    ])

    # Custom diverging colormap with muted low-saturation positive blue-slate end
    cmap_b = LinearSegmentedColormap.from_list(
        "verincn_loo_div",
        [
            (0.000, "#A63422"),
            (0.167, "#CE5E48"),
            (0.333, "#F3D1C8"),
            (0.500, "#FFFFFF"),
            (0.667, "#E4ECF2"),
            (0.833, "#BCCCD9"),
            (1.000, "#95AEC2"),
        ]
    )

    im = ax3.imshow(mat, cmap=cmap_b, vmin=-1.35, vmax=1.35, aspect="auto")
    for sp in ax3.spines.values():
        sp.set_visible(False)

    ax3.set_xticks(np.arange(len(b_cols)) - 0.5, minor=True)
    ax3.set_yticks(np.arange(len(b_ds)) - 0.5, minor=True)
    ax3.grid(which="minor", color="#FFFFFF", linestyle="-", linewidth=1.2)
    ax3.tick_params(which="minor", bottom=False, left=False)

    # Dark charcoal divider above 5-DS Mean† row
    ax3.axhline(5.5, color="#1E293B", lw=1.55, zorder=5)

    ax3.set_xticks(np.arange(len(b_cols)))
    ax3.set_xticklabels(b_cols, fontsize=8.0)
    ax3.set_yticks(np.arange(len(b_ds)))
    ax3.set_yticklabels(b_ds, fontsize=8.4)
    ax3.get_yticklabels()[-1].set_fontweight("bold")
    ax3.get_yticklabels()[-1].set_color("#1E293B")

    # Unified bold & text color rule: bold ONLY if v <= -0.35; white ONLY if v <= -0.78
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat[i, j]
            txt_c = "#FFFFFF" if v <= -0.78 else "#1E293B"
            fw = "bold" if v <= -0.35 else "normal"
            ax3.text(j, i, f"{v:+.2f}", ha="center", va="center", fontsize=8.2,
                     color=txt_c, fontweight=fw, zorder=6)

    # Top column group brackets above heatmap (y=-0.72 in inverted image coords)
    _draw_bracket(ax3, -0.38, 1.38, -0.72, -0.10, "#475569", lw=0.95, tick_down=True)
    ax3.text(0.50, -0.84, "SALC (B1–B2)", ha="center", va="bottom",
             fontsize=7.7, color="#475569", fontweight="bold", clip_on=False)

    _draw_bracket(ax3, 1.62, 4.38, -0.72, -0.10, "#475569", lw=0.95, tick_down=True)
    ax3.text(3.00, -0.84, "TVD (B3–B5)", ha="center", va="bottom",
             fontsize=7.7, color="#475569", fontweight="bold", clip_on=False)

    ax3.set_title(
        "(c) 同损失 Suite B 留一子项消融（μ = 0.08）" if cn
        else "(c) Same-Loss Suite B Leave-One-Out (μ = 0.08)",
        fontweight="bold", fontsize=10.8, color=C_DARK, pad=24, x=0.46
    )

    # Colorbar slightly shortened & anchored lower so "Regime Trade-off" sits near Computers top row,
    # leaving generous whitespace below Panel (c) title
    cbar = fig.colorbar(im, ax=ax3, fraction=0.052, pad=0.035, aspect=18, shrink=0.82, anchor=(0.0, 0.35))
    cbar.outline.set_edgecolor("#94A3B8")
    cbar.outline.set_linewidth(0.7)
    cticks = [-1.2, -0.8, -0.4, 0.0, 0.4, 0.8, 1.2]
    cbar.set_ticks(cticks)
    cbar.set_ticklabels([f"{t:+.1f}" if t > 0 else f"{t:.1f}" for t in cticks])
    cbar.ax.tick_params(labelsize=7.7, length=2.5, color="#64748B")
    cbar.set_label(
        "Δ = 消融 − 完整版 (pp)" if cn else "Δ = Ablated − Full (pp)",
        fontsize=8.3, color=C_DARK, labelpad=6
    )
    cbar.ax.text(
        0.5, 1.03,
        "体制权衡" if cn else "Regime\nTrade-off",
        transform=cbar.ax.transAxes, ha="center", va="bottom",
        fontsize=6.8, color="#536B7E", fontweight="bold", linespacing=1.06, clip_on=False
    )
    cbar.ax.text(
        0.5, -0.03,
        "下降\n(关键)" if cn else "Drop\n(Essential)",
        transform=cbar.ax.transAxes, ha="center", va="top",
        fontsize=6.8, color="#A63422", fontweight="bold", linespacing=1.06, clip_on=False
    )

    # Compact footnote neatly below Panel (c)
    ax3.text(
        0.50, -0.175,
        "*Cora H@100 趋于饱和（H@20 降 -0.72 至 -5.43 pp）；†为 5 个非 Cora 图均值。" if cn
        else "*Cora H@100 near-sat. (H@20 drops -0.72 to -5.43 pp); †Mean over 5 non-Cora graphs.",
        transform=ax3.transAxes, ha="center", va="top",
        fontsize=7.1, color=C_MUTED, clip_on=False
    )

    if preview_png is not None:
        preview_png.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(preview_png, dpi=300, bbox_inches="tight", pad_inches=0.06)
    _save_both(fig, out_dir, "fig4_ablation_causal_test")


# ===========================================================================
# Fig. 5: Learned Scalars & Operator Weight Norms (with 3-Seed ±1 SD Bars)
# ===========================================================================
def _load_fig5_scalars_from_csv(csv_path: Path):
    """Dynamically load method=='verincn_h_clean_bce' rows from FINAL_LEARNED_SCALARS_9DS.csv."""
    ds_spec = [
        ("Pubmed",           "PubMed"),
        ("Citeseer",         "CiteSeer"),
        ("Chameleon",        "Chameleon"),
        ("Cora",             "Cora"),
        ("Coauthor_CS",      "Coauthor-CS"),
        ("ogbl_collab",      "ogbl-collab*"),
        ("Actor",            "Actor"),
        ("Amazon_Photo",     "Photo"),
        ("Amazon_Computers", "Computers"),
    ]
    rows_by_ds = {k: [] for k, _ in ds_spec}
    with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("method") == "verincn_h_clean_bce" and row.get("dataset") in rows_by_ds:
                rows_by_ds[row["dataset"]].append(row)

    labels, g_seeds, g_mean, g_sd = [], [], [], []
    c_mean, c_sd, a_mean, a_sd, r_mean, r_sd = [], [], [], [], [], []
    for key, disp in ds_spec:
        grp = sorted(rows_by_ds[key], key=lambda r: int(r["seed"]))
        assert len(grp) == 3, f"Expected 3 seeds for {key}, got {len(grp)}"
        gv = np.array([float(r["salc_gamma_rel"]) for r in grp], dtype=float)
        cv = np.array([float(r["tvd_cons_out_norm"]) for r in grp], dtype=float)
        av = np.array([float(r["tvd_asym_out_norm"]) for r in grp], dtype=float)
        rv = np.array([float(r["ravd_gate_out_norm"]) for r in grp], dtype=float)
        labels.append(disp)
        g_seeds.append(gv)
        g_mean.append(gv.mean()); g_sd.append(gv.std(ddof=1))
        c_mean.append(cv.mean()); c_sd.append(cv.std(ddof=1))
        a_mean.append(av.mean()); a_sd.append(av.std(ddof=1))
        r_mean.append(rv.mean()); r_sd.append(rv.std(ddof=1))

    return (
        labels, g_seeds,
        np.array(g_mean), np.array(g_sd),
        np.array(c_mean), np.array(c_sd),
        np.array(a_mean), np.array(a_sd),
        np.array(r_mean), np.array(r_sd),
    )


def plot_fig5_learned_scalars(out_dir: Path, lang: str = "EN", csv_path: Path = None, preview_png: Path = None):
    cn = (lang == "CN")
    if csv_path is None:
        candidates = [
            Path("downloads/FINAL_LEARNED_SCALARS_9DS.csv"),
            Path(__file__).resolve().parent / "FINAL_LEARNED_SCALARS_9DS.csv",
            Path("/working_dir/c_6477a21396129b47/downloads/FINAL_LEARNED_SCALARS_9DS.csv"),
        ]
        csv_path = next((p for p in candidates if p.exists()), None)
        if csv_path is None:
            raise FileNotFoundError("FINAL_LEARNED_SCALARS_9DS.csv not found.")

    (
        ds, gamma_seeds,
        gamma_rel, gamma_rel_sd,
        tvd_cons, tvd_cons_sd,
        tvd_asym, tvd_asym_sd,
        ravd_gate, ravd_gate_sd,
    ) = _load_fig5_scalars_from_csv(csv_path)

    fig = plt.figure(figsize=(13.6, 4.70), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    gs = gridspec.GridSpec(
        1, 2, figure=fig,
        width_ratios=[1.04, 1.16],
        wspace=0.26,
        left=0.082, right=0.985, top=0.90, bottom=0.175
    )
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])

    # -----------------------------------------------------------------------
    # Panel (a): Spontaneous Sign Bifurcation of LOO Debiasing
    # -----------------------------------------------------------------------
    _clean_ax(ax1, "x")
    ax1.set_facecolor("#FFFFFF")
    y = np.arange(len(ds))

    # Dual-zone background shading
    ax1.axvspan(-0.255, 0.0,   color="#FDF5F3", zorder=0)
    ax1.axvspan( 0.0,   0.385, color="#F4F8FC", zorder=0)
    ax1.axvline(0.0, color=C_DARK, lw=1.0, zorder=2)

    # Regime bifurcation horizontal dashed divider between Cora (3) and Coauthor-CS (4)
    ax1.axhline(3.5, color="#64748B", ls="--", lw=0.9, zorder=2)
    ax1.text(
        0.374, 3.38,
        "体制符号分叉 (γ_rel = 0)" if cn else "Regime Bifurcation ($\gamma_{\mathrm{rel}} = 0$)",
        ha="right", va="bottom", fontsize=7.6, style="italic", color="#475569", fontweight="bold", zorder=5
    )

    cols = [C_VERI if v >= 0 else C_NCNC for v in gamma_rel]
    ax1.barh(
        y, gamma_rel, xerr=gamma_rel_sd, height=0.58, color=cols,
        edgecolor=C_DARK, lw=0.6, zorder=3,
        error_kw=dict(ecolor=C_DARK, elinewidth=0.95, capsize=2.4, capthick=0.9, zorder=4)
    )

    # Individual seed scatter overlay (white-filled dark-bordered dots with vertical jitter)
    dy_jit = np.array([-0.12, 0.0, +0.12])
    for yi, seeds in enumerate(gamma_seeds):
        ax1.scatter(
            seeds, np.full(3, yi) + dy_jit,
            s=20, facecolor="#FFFFFF", edgecolor="#1A202C", linewidth=0.85, zorder=5
        )

    # Mean value labels strictly outside both error bar and extreme seed dot
    for yi, (v, sd, seeds) in enumerate(zip(gamma_rel, gamma_rel_sd, gamma_seeds)):
        if v >= 0:
            x_txt = max(v + sd, float(np.max(seeds))) + 0.012
            ha = "left"
            tc = C_VERI
        else:
            x_txt = min(v - sd, float(np.min(seeds))) - 0.012
            ha = "right"
            tc = C_NCNC
        ax1.text(x_txt, yi, f"{v:+.3f}", va="center", ha=ha, fontsize=7.9, color=tc, fontweight="bold", zorder=6)

    ax1.set_yticks(y)
    ax1.set_yticklabels(ds, fontsize=8.7)
    ax1.invert_yaxis()
    ax1.set_xlim(-0.255, 0.385)
    ax1.set_xticks([-0.2, -0.1, 0.0, 0.1, 0.2, 0.3])
    ax1.set_xlabel(
        "收敛后的 LOO 校准标量 γ_rel（3 种子均值 ± SD）" if cn
        else "Learned LOO Calibration Scalar $\gamma_{\mathrm{rel}}$ (3-Seed Mean $\pm$ SD)",
        fontsize=9.4, color=C_DARK
    )
    ax1.set_title(
        "(a) LOO 去偏标量跨图谱体制自发符号分叉" if cn
        else "(a) Spontaneous Sign Bifurcation of LOO Debiasing",
        fontweight="bold", fontsize=10.8, color=C_DARK, pad=10
    )

    p_pos = mpatches.Patch(
        facecolor=C_VERI, edgecolor=C_DARK, lw=0.6,
        label="正值：稀疏／高闭合锐化" if cn else "Positive: Sparse / High-Closure"
    )
    p_neg = mpatches.Patch(
        facecolor=C_NCNC, edgecolor=C_DARK, lw=0.6,
        label="负值：枢纽／异配抑制" if cn else "Negative: Hub / Heterophilic"
    )
    p_seed = Line2D(
        [0], [0], marker="o", linestyle="none", markersize=4.6,
        markerfacecolor="#FFFFFF", markeredgecolor="#1A202C", markeredgewidth=0.85,
        label="单种子观测值 (n = 3)" if cn else "Individual seeds (n = 3)"
    )
    leg1 = ax1.legend(
        handles=[p_pos, p_neg, p_seed],
        loc="lower right", frameon=True, fancybox=True, framealpha=0.96,
        facecolor="#FFFFFF", edgecolor="#D8DEE6", fontsize=7.5, borderpad=0.45, handlelength=1.4
    )
    leg1.get_frame().set_linewidth(0.75)

    # -----------------------------------------------------------------------
    # Panel (b): Converged Operator Weight Norms Across Regimes
    # -----------------------------------------------------------------------
    _clean_ax(ax2, "y")
    ax2.set_facecolor("#FFFFFF")
    x = np.arange(len(ds))
    w = 0.255

    # Matching dual-zone background shading & vertical regime divider at x = 3.5
    ax2.axvspan(-0.55, 3.5, color="#F4F8FC", zorder=0)
    ax2.axvspan( 3.5,  8.72, color="#FDF5F3", zorder=0)
    ax2.axvline(3.5, color="#64748B", ls="--", lw=0.9, zorder=2)

    err_kw = dict(ecolor=C_DARK, elinewidth=0.85, capsize=2.1, capthick=0.85, zorder=4)
    ax2.bar(
        x - w, tvd_cons, w,
        yerr=[np.minimum(tvd_cons, tvd_cons_sd), tvd_cons_sd],
        label=("TVD 共鸣流 $\|\mathbf{W}_{\mathrm{cons}}\|_F$" if cn else "TVD Consonance $\|\mathbf{W}_{\mathrm{cons}}\|_F$"),
        color=C_VERIH, edgecolor=C_DARK, lw=0.55, zorder=3, error_kw=err_kw
    )
    ax2.bar(
        x, tvd_asym, w,
        yerr=[np.minimum(tvd_asym, tvd_asym_sd), tvd_asym_sd],
        label=("TVD 失衡流 $\|\mathbf{W}_{\mathrm{asym}}\|_F$" if cn else "TVD Asymmetry $\|\mathbf{W}_{\mathrm{asym}}\|_F$"),
        color=C_NCNC, edgecolor=C_DARK, lw=0.55, zorder=3, error_kw=err_kw
    )
    ax2.bar(
        x + w, ravd_gate, w,
        yerr=[np.minimum(ravd_gate, ravd_gate_sd), ravd_gate_sd],
        label=("RAVD 门控 $\|\mathbf{W}_{\mathrm{gate}}\|_F$" if cn else "RAVD Gate $\|\mathbf{W}_{\mathrm{gate}}\|_F$"),
        color=C_GOLD, edgecolor=C_DARK, lw=0.55, zorder=3, error_kw=err_kw
    )

    # Top regime headers (right header placed cleanly left of upper-right legend)
    ax2.text(
        1.50, 3.38,
        "正 $\gamma_{\mathrm{rel}}$ 体制\n（稀疏 / 高闭合）" if cn else "Positive $\gamma_{\mathrm{rel}}$\n(Sparse / High-Closure)",
        ha="center", va="center", fontsize=7.6, style="italic", color=C_VERI, fontweight="bold", linespacing=1.15
    )
    ax2.text(
        4.68, 3.38,
        "负 $\gamma_{\mathrm{rel}}$ 体制\n（枢纽 / 异配）" if cn else "Negative $\gamma_{\mathrm{rel}}$\n(Hub / Heterophilic)",
        ha="center", va="center", fontsize=7.6, style="italic", color="#9B3423", fontweight="bold", linespacing=1.15
    )

    # Minimalist brick-red downward arrow + "Asym > Cons" right above error cap (clearing legend cleanly)
    asym_lbl = "失衡 > 共鸣" if cn else "Asym > Cons"
    for idx in range(len(ds)):
        if tvd_asym[idx] > tvd_cons[idx]:
            y_cap = tvd_asym[idx] + tvd_asym_sd[idx]
            y_tip = y_cap + 0.03
            y_txt = y_cap + 0.16
            ax2.annotate(
                asym_lbl,
                xy=(x[idx], y_tip), xytext=(x[idx], y_txt),
                ha="center", va="bottom", fontsize=6.8, color="#A63422", fontweight="bold",
                arrowprops=dict(arrowstyle="-|>,head_length=0.30,head_width=0.20", color="#A63422", lw=0.90, shrinkA=1, shrinkB=1),
                zorder=6
            )

    ax2.set_xticks(x)
    ax2.set_xticklabels(ds, rotation=30, ha="right", rotation_mode="anchor", fontsize=8.4)
    ax2.set_xlim(-0.55, 8.72)
    ax2.set_ylim(0.0, 3.65)
    ax2.set_yticks([0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5])
    ax2.set_ylabel("Frobenius 权重范数（均值 ± SD）" if cn else "Frobenius Weight Norm (Mean $\pm$ SD)", fontsize=9.4, color=C_DARK)
    ax2.set_title(
        "(b) 跨图谱体制收敛后的核心算子权重范数" if cn
        else "(b) Converged Operator Weight Norms Across Regimes",
        fontweight="bold", fontsize=10.8, color=C_DARK, pad=10
    )

    leg2 = ax2.legend(
        loc="upper right", bbox_to_anchor=(0.995, 0.995),
        frameon=True, fancybox=True, framealpha=0.96,
        facecolor="#FFFFFF", edgecolor="#D8DEE6", fontsize=7.0,
        borderpad=0.34, labelspacing=0.30, handlelength=1.35, handletextpad=0.5
    )
    leg2.get_frame().set_linewidth(0.75)

    if preview_png is not None:
        preview_png.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(preview_png, dpi=300, bbox_inches="tight", pad_inches=0.06)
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
    parser.add_argument("--include-pareto", action="store_true", help="Optionally generate deprecated Fig. 6 Pareto plot")
    args = parser.parse_args()

    langs = [("EN", args.out_en), ("CN", args.out_cn)] if args.lang == "BOTH" else [
        (args.lang, args.out_en if args.lang == "EN" else args.out_cn)
    ]
    for lang, out_dir in langs:
        configure_style(lang)
        plot_fig3_degradation_reversal(out_dir, lang)
        plot_fig4_ablation(out_dir, lang)
        plot_fig5_learned_scalars(out_dir, lang)
        if args.include_pareto:
            plot_fig_pareto_collab(out_dir, lang)
        print(f"[OK] Generated polished {lang} vector figures (Fig. 3–5) in: {out_dir.resolve()}")


if __name__ == "__main__":
    main()
