#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VeriNCN Independent Held-Out Test Set & Stage-4 Ablation Figure Generator (Submission Final).
Generates publication-grade flat vector PDF + SVG figures (Nature / Okabe-Ito palette,
zero 3D/gradient/shadow/watermark, zero text overlap) aligned 100% with FINAL_TEST_EVAL_202612 CSVs.

Usage:
  python plot_verincn_test_figures.py [output_dir]
  (default output_dir: ./figures)
"""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

OUT_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("figures")
OUT_DIR.mkdir(parents=True, exist_ok=True)

C_DARK   = "#242C37"
C_NCN    = "#6B7A8C"
C_NCNC   = "#C8553D"
C_VERI   = "#1D4E89"
C_VERIH  = "#1B7A6E"
C_GOLD   = "#C68B2C"
C_LIGHT  = "#D8DEE6"
C_GRID   = "#E5E9F0"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "mathtext.fontset": "stix",
    "axes.edgecolor": C_DARK,
    "axes.linewidth": 0.8,
    "axes.labelsize": 9.5,
    "axes.titlesize": 10.5,
    "xtick.labelsize": 8.4,
    "ytick.labelsize": 8.4,
    "legend.fontsize": 8.0,
    "pdf.fonttype": 42,
    "svg.fonttype": "none",
    "savefig.facecolor": "white",
    "figure.facecolor": "white",
})

def _clean_ax(ax, grid_axis="y"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis=grid_axis, color=C_GRID, linewidth=0.6, linestyle="-", zorder=0)
    ax.set_axisbelow(True)

def plot_fig1_empirical():
    fig, axes = plt.subplots(1, 3, figsize=(11.4, 3.2), dpi=300)
    panels = [
        ("Amazon-Photo (Test H@20)", [30.12, 20.40, 32.90, 33.34], (0, 41), "-9.72 pp", "+12.94 pp"),
        ("Coauthor-CS (Test H@100)", [83.27, 80.31, 84.14, 84.58], (76, 87.3), "-2.96 pp", "+4.27 pp"),
        ("Actor (Test H@20)",        [20.96, 17.09, 20.49, 22.76], (10, 27.5), "-3.87 pp", "+5.67 pp"),
    ]
    labels = ["NCN", "NCNC", "VeriNCN", "VeriNCN-H"]
    colors = [C_NCN, C_NCNC, C_VERI, C_VERIH]
    x = np.arange(4)

    for ax, (title, vals, ylim, d_drop, d_rev) in zip(axes, panels):
        _clean_ax(ax, "y")
        ax.bar(x, vals, width=0.56, color=colors, edgecolor=C_DARK, linewidth=0.6, zorder=3)
        ax.axhline(vals[0], color=C_NCN, linestyle="--", linewidth=0.9, zorder=2)
        span = ylim[1] - ylim[0]
        for xi, v in zip(x, vals):
            ax.text(xi, v + span * 0.02, f"{v:.2f}", ha="center", va="bottom", fontsize=7.9, color=C_DARK, fontweight="bold")
        ax.annotate("", xy=(1, vals[1] + span*0.095), xytext=(0, vals[0] + span*0.095),
                    arrowprops=dict(arrowstyle="->", color=C_NCNC, lw=1.2))
        ax.text(0.5, max(vals[0], vals[1]) + span*0.13, d_drop, ha="center", va="bottom",
                fontsize=7.8, color=C_NCNC, fontweight="bold")
        ax.annotate("", xy=(3, vals[3] + span*0.095), xytext=(1, vals[1] + span*0.095),
                    arrowprops=dict(arrowstyle="->", color=C_VERIH, lw=1.2))
        ax.text(2.08, max(vals[1], vals[3]) + span*0.135, d_rev, ha="center", va="bottom",
                fontsize=7.8, color=C_VERIH, fontweight="bold")
        ax.set_title(title, fontweight="bold", pad=8)
        ax.set_xticks(x)
        ax.set_xticklabels(labels)
        ax.set_ylim(ylim)
        ax.set_ylabel("Test Score (%)")

    plt.tight_layout(w_pad=1.8)
    for ext in ("pdf", "svg"):
        fig.savefig(OUT_DIR / f"fig1_degradation_panels_test.{ext}", bbox_inches="tight")
    plt.close(fig)

def plot_fig3_degradation_reversal():
    ds_names = ["Photo", "Computers", "Coauthor-CS", "ogbl-collab", "Actor", "PubMed"]
    ncn_h20   = [30.12, 36.50, 66.94, 50.67, 20.96, 50.82]
    ncnc_h20  = [20.40, 32.86, 60.15, 48.22, 17.09, 55.09]
    veri_h20  = [32.90, 39.00, 62.62, 55.24, 20.49, 60.23]
    verih_h20 = [33.34, 39.09, 63.03, 54.13, 22.76, 58.50]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.0), dpi=300, gridspec_kw={"width_ratios": [1.55, 1.0]})

    _clean_ax(ax1, "y")
    x = np.arange(len(ds_names))
    w = 0.19
    ax1.bar(x - 1.5*w, ncn_h20,   w, label="NCN (1-hop)", color=C_NCN,   edgecolor=C_DARK, lw=0.5, zorder=3)
    ax1.bar(x - 0.5*w, ncnc_h20,  w, label="NCNC (Host)", color=C_NCNC,  edgecolor=C_DARK, lw=0.5, zorder=3)
    ax1.bar(x + 0.5*w, veri_h20,  w, label="VeriNCN",     color=C_VERI,  edgecolor=C_DARK, lw=0.5, zorder=3)
    ax1.bar(x + 1.5*w, verih_h20, w, label="VeriNCN-H",   color=C_VERIH, edgecolor=C_DARK, lw=0.5, zorder=3)

    for i in range(len(ds_names)):
        best_v = max(veri_h20[i], verih_h20[i])
        delta = best_v - ncnc_h20[i]
        ax1.text(x[i] + 1.0*w, best_v + 1.1, f"+{delta:.1f}", ha="center", va="bottom",
                 fontsize=7.6, color=C_VERI, fontweight="bold")
        if ncnc_h20[i] < ncn_h20[i]:
            ax1.text(x[i] - 0.5*w, ncnc_h20[i] + 0.8, f"{ncnc_h20[i]-ncn_h20[i]:.1f}", ha="center", va="bottom",
                     fontsize=7.1, color=C_NCNC)

    ax1.set_title("(a) Independent Test Top-Rank Hits@20 Reversal (3-Seed Mean)", fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(ds_names)
    ax1.set_ylabel("Test Hits@20 (%)")
    ax1.set_ylim(0, 77)
    ax1.legend(frameon=False, ncol=2, loc="upper left")

    _clean_ax(ax2, "y")
    fp_ds = ["Amazon-Computers", "Actor", "ogbl-collab"]
    fp_ncn   = [282.4, 75.7,  26.1]
    fp_ncnc  = [377.3, 116.0, 29.4]
    fp_veri  = [222.9, 85.3,  30.5]
    fp_verih = [210.7, 101.2, 28.1]
    x2 = np.arange(len(fp_ds))
    ax2.bar(x2 - 1.5*w, fp_ncn,   w, color=C_NCN,   edgecolor=C_DARK, lw=0.5, zorder=3)
    ax2.bar(x2 - 0.5*w, fp_ncnc,  w, color=C_NCNC,  edgecolor=C_DARK, lw=0.5, zorder=3)
    ax2.bar(x2 + 0.5*w, fp_veri,  w, color=C_VERI,  edgecolor=C_DARK, lw=0.5, zorder=3)
    ax2.bar(x2 + 1.5*w, fp_verih, w, color=C_VERIH, edgecolor=C_DARK, lw=0.5, zorder=3)

    ax2.text(0 + 1.5*w, 210.7 + 9, "-44.2%", ha="center", va="bottom", fontsize=7.8, color=C_VERIH, fontweight="bold")
    ax2.text(1 + 0.5*w, 116.0 + 9, "VeriNCN:\n-26.5%", ha="center", va="bottom", fontsize=7.3, color=C_VERI, fontweight="bold")
    ax2.set_title("(b) Top-20 FP Mean Max Degree (Lower = Less Hub Bias)", fontweight="bold")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(fp_ds)
    ax2.set_ylabel("Mean Max Endpoint Degree")
    ax2.set_ylim(0, 430)

    plt.tight_layout(w_pad=2.0)
    for ext in ("pdf", "svg"):
        fig.savefig(OUT_DIR / f"fig3_degradation_reversal_test.{ext}", bbox_inches="tight")
    plt.close(fig)

def plot_fig4_ablation():
    fig, axes = plt.subplots(1, 3, figsize=(14.4, 4.15), dpi=300, gridspec_kw={"width_ratios": [1.12, 1.08, 1.15]})

    ax = axes[0]
    _clean_ax(ax, "y")
    stages = ["S0\nNCNC+m", "S1\n+SALC", "S2\n+TVD", "S3\n+VETU", "S4\n+RAVD\n(BCE)"]
    xs = np.arange(len(stages))
    trajs = {
        "Photo":      [0.00, -0.54, -0.19, -0.06, +5.06],
        "Coauthor-CS":[0.00, -0.36, +0.59, +0.76, +3.41],
        "Computers":  [0.00, +0.37, -0.43, -0.28, +2.31],
        "Actor":      [0.00, -1.48, -1.59, -1.75, +2.39],
        "PubMed":     [0.00, -0.17, +1.30, +0.85, +2.09],
        "9-DS Mean":  [0.00, -0.24, -0.18, +0.13, +2.05],
    }
    styles = {
        "Photo":      dict(color="#1D4E89", ls="-",  marker="o", lw=1.4),
        "Coauthor-CS":dict(color="#1B7A6E", ls="-",  marker="s", lw=1.4),
        "Computers":  dict(color="#C68B2C", ls="--", marker="^", lw=1.3),
        "Actor":      dict(color="#C8553D", ls="--", marker="D", lw=1.3),
        "PubMed":     dict(color="#6B7A8C", ls=":",  marker="v", lw=1.3),
        "9-DS Mean":  dict(color="#111827", ls="-",  marker="*", lw=2.3, ms=7),
    }
    ax.axhline(0.0, color=C_DARK, lw=0.7, ls=":")
    ax.axvspan(3.0, 4.2, color="#E8F0F8", alpha=0.65, zorder=0)
    for name, ys in trajs.items():
        ax.plot(xs, ys, label=name, **styles[name], zorder=4 if name == "9-DS Mean" else 3)
    ax.text(3.55, 4.35, "RAVD\nSynergy\nJump", ha="center", va="center", fontsize=7.8,
            color=C_VERI, fontweight="bold")
    ax.set_title("(a) Suite A Accumulation Ladder ($\\Delta$ vs. S0)", fontweight="bold")
    ax.set_xticks(xs)
    ax.set_xticklabels(stages, fontsize=7.8)
    ax.set_ylabel("Test Pure Gain $\\Delta$ (pp)")
    ax.set_ylim(-2.2, 5.8)
    ax.legend(frameon=False, ncol=2, loc="upper left", fontsize=7.4)

    ax = axes[1]
    _clean_ax(ax, "y")
    tier_names = ["NCNC\nBase", "Pure-MLP\nCapacity", "S0\nMargin", "Shuffled\n7/8 $\\phi_q$", "VeriNCN\nBCE", "VeriNCN-H\nFull"]
    tier_vals  = [75.84, 75.98, 75.90, 77.80, 77.95, 77.93]
    tier_cols  = [C_NCNC, C_LIGHT, "#B8A99A", C_GOLD, C_VERI, C_VERIH]
    xt = np.arange(len(tier_names))
    ax.bar(xt, tier_vals, width=0.56, color=tier_cols, edgecolor=C_DARK, lw=0.6, zorder=3)
    for xi, v in zip(xt, tier_vals):
        delta = v - 75.84
        lbl = f"{v:.2f}%" if xi == 0 else f"{v:.2f}%\n({delta:+.2f})"
        ax.text(xi, v + 0.08, lbl, ha="center", va="bottom", fontsize=7.1,
                color=C_DARK, fontweight="bold" if xi >= 3 else "normal")
    ax.set_title("(b) Three-Tier Causal Attribution (9-Graph Mean)", fontweight="bold")
    ax.set_xticks(xt)
    ax.set_xticklabels(tier_names, fontsize=7.5)
    ax.set_ylabel("9-Graph Mean Test Pure (%)")
    ax.set_ylim(74.8, 78.75)

    ax = axes[2]
    b_ds = ["Computers", "Photo", "Coauthor-CS", "PubMed", "Actor", "Cora*"]
    b_cols = ["w/o 3-hop\n(B1)", "w/o LOO\n(B2)", "w/o Cons\n(B3)", "w/o Asym\n(B4)", "w/o LN\n(B5)"]
    mat = np.array([
        [-0.69, -0.40, -1.34, -0.96, -0.51],
        [-0.99, -0.43, -0.11, -0.22, +0.05],
        [-0.38, +0.04, -0.42, -0.25, -0.17],
        [-0.40, +0.42, -0.21, -0.03, +0.13],
        [-0.40, +0.32, +0.64, +0.51, +0.92],
        [+0.03, +0.03, +0.31, +0.03, +0.25],
    ])
    im = ax.imshow(mat, cmap="RdBu", vmin=-1.35, vmax=1.35, aspect="auto")
    ax.set_xticks(np.arange(len(b_cols)))
    ax.set_xticklabels(b_cols, fontsize=7.8)
    ax.set_yticks(np.arange(len(b_ds)))
    ax.set_yticklabels(b_ds, fontsize=8.2)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat[i, j]
            txt_c = "white" if abs(v) > 0.78 else C_DARK
            ax.text(j, i, f"{v:+.2f}", ha="center", va="center", fontsize=7.8,
                    color=txt_c, fontweight="bold" if v <= -0.35 else "normal")
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cbar.ax.tick_params(labelsize=7.5)
    cbar.set_label("$\\Delta$ vs. Full VeriNCN-H (pp)", fontsize=7.8)
    ax.set_title("(c) Same-Loss Suite B Leave-One-Out ($\\mu=0.08$)", fontweight="bold")
    ax.set_xlabel("*Cora H@100 near-sat.; H@20 drops -0.72 to -5.43 pp", fontsize=7.2, color="#4A5568", labelpad=4)

    plt.tight_layout(w_pad=1.7)
    for ext in ("pdf", "svg"):
        fig.savefig(OUT_DIR / f"fig4_ablation_causal_test.{ext}", bbox_inches="tight")
    plt.close(fig)

def plot_fig5_learned_scalars():
    ds = ["PubMed", "CiteSeer", "Chameleon", "Cora", "Coauthor-CS", "ogbl-collab", "Actor", "Photo", "Computers"]
    gamma_rel = [+0.149, +0.081, +0.059, +0.009, -0.038, -0.045, -0.062, -0.092, -0.108]
    tvd_cons  = [2.519,  2.016,  0.945,  1.228,  1.467,  0.232,  1.883,  1.631,  1.164]
    tvd_asym  = [1.343,  1.524,  0.861,  0.700,  0.857,  0.644,  2.211,  1.353,  1.272]
    ravd_gate = [0.535,  0.709,  0.312,  0.115,  0.828,  0.305,  0.687,  0.652,  0.551]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 3.8), dpi=300)

    _clean_ax(ax1, "x")
    y = np.arange(len(ds))
    cols = [C_VERI if v >= 0 else C_NCNC for v in gamma_rel]
    ax1.barh(y, gamma_rel, height=0.60, color=cols, edgecolor=C_DARK, lw=0.6, zorder=3)
    ax1.axvline(0.0, color=C_DARK, lw=0.9)
    for yi, v in zip(y, gamma_rel):
        ha = "left" if v >= 0 else "right"
        off = 0.005 if v >= 0 else -0.005
        ax1.text(v + off, yi, f"{v:+.3f}", va="center", ha=ha, fontsize=8.0, color=C_DARK, fontweight="bold")
    ax1.set_yticks(y)
    ax1.set_yticklabels(ds)
    ax1.invert_yaxis()
    ax1.set_xlim(-0.155, 0.205)
    ax1.set_xlabel("Learned LOO Calibration Scalar $\\gamma_{\\mathrm{rel}}$ (3-Seed Mean)")
    ax1.set_title("(a) Spontaneous Sign Bifurcation of LOO Debiasing", fontweight="bold")
    p_pos = mpatches.Patch(color=C_VERI, label="Positive: Sparse / High-Closure Sharpening")
    p_neg = mpatches.Patch(color=C_NCNC, label="Negative: Hub / Heterophilic Suppression")
    ax1.legend(handles=[p_pos, p_neg], frameon=False, loc="lower right", fontsize=7.6)

    _clean_ax(ax2, "y")
    x = np.arange(len(ds))
    w = 0.26
    ax2.bar(x - w, tvd_cons,  w, label="TVD Consonance $\\|W_{\\mathrm{cons}}\\|$", color=C_VERIH, edgecolor=C_DARK, lw=0.5, zorder=3)
    ax2.bar(x,     tvd_asym,  w, label="TVD Asymmetry $\\|W_{\\mathrm{asym}}\\|$",  color=C_GOLD,  edgecolor=C_DARK, lw=0.5, zorder=3)
    ax2.bar(x + w, ravd_gate, w, label="RAVD Gate $\\|W_{\\mathrm{gate}}\\|$",      color=C_VERI,  edgecolor=C_DARK, lw=0.5, zorder=3)
    ax2.set_xticks(x)
    ax2.set_xticklabels(ds, rotation=28, ha="right", fontsize=8.0)
    ax2.set_ylabel("Frobenius Weight Norm")
    ax2.set_ylim(0, 2.95)
    ax2.set_title("(b) Converged Operator Weight Norms Across Regimes", fontweight="bold")
    ax2.legend(frameon=False, loc="upper right", fontsize=7.6)

    plt.tight_layout(w_pad=1.8)
    for ext in ("pdf", "svg"):
        fig.savefig(OUT_DIR / f"fig5_learned_scalars_test.{ext}", bbox_inches="tight")
    plt.close(fig)

def plot_fig_pareto_collab():
    pts = [
        ("VeriNCN",    1707.2, 65.59, 77.92, C_VERI,  "*"),
        ("VeriNCN-H",  1717.5, 65.36, 77.93, C_VERIH, "P"),
        ("CORE (26)",  1624.4, 65.36, 77.31, "#4C72B0", "s"),
        ("IECNC (25)", 1691.2, 64.74, 77.47, "#55A868", "D"),
        ("NCNC",       1618.9, 64.21, 75.84, C_NCNC,  "o"),
        ("OCN-Clean",  1701.1, 63.31, 74.95, "#8172B3", "^"),
        ("NCN",        1605.9, 63.22, 75.03, C_NCN,   "v"),
        ("MPLP+ (24)", 5028.8, 60.36, 77.54, C_GOLD,  "X"),
        ("HL-GNN (24)",5331.3, 40.49, 65.90, "#999999", "d"),
    ]
    fig, ax = plt.subplots(figsize=(6.8, 4.0), dpi=300)
    _clean_ax(ax, "both")
    callout = {
        "VeriNCN":     (2.25, 68.0, "left"),
        "VeriNCN-H":   (2.25, 63.8, "left"),
        "CORE (26)":   (0.55, 68.0, "left"),
        "IECNC (25)":  (2.25, 59.5, "left"),
        "NCNC":        (0.55, 59.8, "left"),
        "OCN-Clean":   (2.25, 54.8, "left"),
        "NCN":         (0.55, 54.0, "left"),
        "MPLP+ (24)":  (4.45, 64.8, "center"),
        "HL-GNN (24)": (4.35, 44.5, "center"),
    }
    for name, vram, h50, m9, col, mk in pts:
        xv = vram / 1024.0
        ms = 145 if mk == "*" else (95 if name == "VeriNCN-H" else 62)
        ax.scatter(xv, h50, s=ms, color=col, marker=mk, edgecolor=C_DARK, lw=0.7, zorder=4)
        tx, ty, ha = callout[name]
        ax.annotate(
            f"{name} (9-DS: {m9:.2f}%)",
            xy=(xv, h50), xytext=(tx, ty), ha=ha, va="center",
            fontsize=7.3, color=C_DARK,
            fontweight="bold" if "VeriNCN" in name else "normal",
            arrowprops=dict(arrowstyle="-", color="#9AA5B1", lw=0.7, shrinkA=2, shrinkB=4),
            zorder=5,
        )
    ax.set_xlabel("Peak GPU Memory on ogbl-collab (GiB)")
    ax.set_ylabel("ogbl-collab Test Hits@50 (%)")
    ax.set_title("Accuracy-Memory Trade-Off on Large-Scale ogbl-collab (235K Nodes)", fontweight="bold")
    ax.set_xlim(0.45, 5.75)
    ax.set_ylim(37, 71)
    plt.tight_layout()
    for ext in ("pdf", "svg"):
        fig.savefig(OUT_DIR / f"fig_external_pareto_test.{ext}", bbox_inches="tight")
    plt.close(fig)

if __name__ == "__main__":
    plot_fig1_empirical()
    plot_fig3_degradation_reversal()
    plot_fig4_ablation()
    plot_fig5_learned_scalars()
    plot_fig_pareto_collab()
    print("[OK] Generated all polished vector figures in:", OUT_DIR.resolve())
