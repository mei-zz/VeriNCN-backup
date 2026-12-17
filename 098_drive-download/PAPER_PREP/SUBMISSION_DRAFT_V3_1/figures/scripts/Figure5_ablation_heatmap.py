import csv
from pathlib import Path
import shutil
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIG = Path(__file__).resolve().parents[1]
SOURCE = FIG / "source_data"
DATASETS = ["cora", "pubmed", "citeseer"]
DATASET_LABEL = {"cora": "Cora", "pubmed": "PubMed", "citeseer": "CiteSeer"}

def read_csv(path):
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

rrows = read_csv(SOURCE / "Figure5_RHspe_ablation_source.csv")
drows = read_csv(SOURCE / "Figure5_DSR_ablation_source.csv")
assert not any(r.get("arm_id") == "B10" or r.get("arm", "").startswith("D7") for r in drows)
r_codes = ["R0/full R-HSPE", "R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"]
rlabels = ["R0 full", "R1 zero ranks", "R2 count ablation", "R3 mean only",
           "R4 max only", "R5 count ablation (duplicate)", "R6 deduplicate",
           "R7 rank shuffle", "R8 constant input"]
dnames = []
for row in drows:
    if row["arm"] not in dnames:
        dnames.append(row["arm"])
rmat = np.zeros((len(rlabels), len(DATASETS)), dtype=float)
dmat = np.zeros((len(dnames), len(DATASETS)), dtype=float)
for i, name in enumerate(r_codes):
    for j, ds in enumerate(DATASETS):
        hit = [x for x in rrows if x["dataset"] == ds and x["arm"] == name]
        if hit:
            rmat[i, j] = float(hit[0]["paired_delta"])
for i, name in enumerate(dnames):
    for j, ds in enumerate(DATASETS):
        hit = [x for x in drows if x["dataset"] == ds and x["arm"] == name]
        if hit:
            dmat[i, j] = float(hit[0]["paired_delta"])
assert rmat.shape == (9, 3) and dmat.shape == (12, 3)
lim = max(0.01, float(np.max(np.abs(np.concatenate((rmat.ravel(), dmat.ravel()))))))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5,
                     "axes.titlesize": 10, "svg.fonttype": "none", "pdf.fonttype": 42})
fig, axes = plt.subplots(2, 1, figsize=(7.2, 9.0),
                         gridspec_kw={"height_ratios": [0.85, 1.15]})
for ax, mat, labels, title in [
    (axes[0], rmat, rlabels, "R-HSPE component ablations (reference: R0)"),
    (axes[1], dmat, dnames, "DSR routing controls (reference: D2)"),
]:
    im = ax.imshow(mat, aspect="auto", cmap="PuOr", vmin=-lim, vmax=lim,
                   interpolation="nearest")
    ax.set_xticks(range(len(DATASETS)))
    ax.set_xticklabels([DATASET_LABEL[d] for d in DATASETS])
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, fontsize=8)
    ax.set_title(title, loc="left", fontweight="bold", pad=8)
    ax.set_xticks(np.arange(-.5, len(DATASETS), 1), minor=True)
    ax.set_yticks(np.arange(-.5, len(labels), 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.0)
    ax.tick_params(which="both", length=0)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            color = "white" if abs(mat[i, j]) > lim * 0.58 else "#202020"
            ax.text(j, i, "%+.4f" % mat[i, j], ha="center", va="center",
                    fontsize=7.4, color=color)
fig.subplots_adjust(left=0.32, right=0.88, top=0.97, bottom=0.055, hspace=0.25)
cax = fig.add_axes([0.91, 0.18, 0.022, 0.64])
cb = fig.colorbar(im, cax=cax)
cb.set_label("Paired mean validation MRR difference", fontsize=8.5)
cb.ax.tick_params(labelsize=7.5)
fig.text(0.32, 0.012,
         "Validation only; 10 paired seeds per dataset. R2 and R5 are the same joint count ablation.",
         fontsize=8)
outputs = {"pdf": FIG / "pdf" / "Figure5.pdf",
           "svg": FIG / "svg" / "Figure5.svg",
           "png": FIG / "png" / "Figure5.png"}
for ext, out in outputs.items():
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(out), dpi=600 if ext == "png" else None,
                bbox_inches="tight", facecolor="white")
    shutil.copy2(str(out), str(FIG / ("Figure5." + ext)))
plt.close(fig)
print("FIGURE5_REBUILT", "R_rows=9", "DSR_rows=12", "D7_rows=0", "scale=+-%0.6f" % lim)
