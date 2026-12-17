# Rebuild submission figures and tables only from frozen result files.
from __future__ import print_function
import os, csv, shutil, hashlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PROJECT = r"E:\我的资料库\Documents\Downloads\DCDLP-main"
OUT = os.path.join(PROJECT, "PAPER_PREP", "SUBMISSION_DRAFT_V3")
RES = os.path.join(PROJECT, "result", "PAPER_FINAL_EXPERIMENTS")
T = os.path.join(RES, "11_TABLES")
F = os.path.join(RES, "10_FIGURES")
FIG = os.path.join(OUT, "figures")
TAB = os.path.join(OUT, "tables")
SRC = os.path.join(FIG, "source_data")
for p in (FIG, TAB, SRC):
    if not os.path.isdir(p):
        os.makedirs(p)

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "axes.titlesize": 11, "axes.labelsize": 9,
    "svg.fonttype": "none", "pdf.fonttype": 42,
    "savefig.bbox": "tight", "savefig.facecolor": "white",
})
COLORS = {"cora":"#3B6FB6", "pubmed":"#E08B32", "citeseer":"#478A68"}
DATASETS = ["cora", "pubmed", "citeseer"]
DATASET_LABEL = {"cora":"Cora", "pubmed":"PubMed", "citeseer":"CiteSeer"}

def rows(path):
    with open(path, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def write_csv(path, fields, records):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(records)

def fmt(x, n=4):
    try:
        return ("{:."+str(n)+"f}").format(float(x))
    except Exception:
        return str(x)

def savefig(fig, name):
    for ext in ("png", "pdf", "svg"):
        fig.savefig(os.path.join(FIG, name + "." + ext), dpi=300 if ext=="png" else None)
    plt.close(fig)

def md_table(headers, data):
    out = ["| " + " | ".join(headers) + " |",
           "| " + " | ".join(["---"]*len(headers)) + " |"]
    for row in data:
        out.append("| " + " | ".join(str(x).replace("|", "\\|").replace("\n", " ") for x in row) + " |")
    return "\n".join(out)

# Copy exact final source tables under manuscript table names.
source_map = [
    ("table1_dataset_protocol.csv", "TABLE_1_DATASETS.csv"),
    ("table2_external_baselines.csv", "TABLE_2_EXTERNAL_BASELINES.csv"),
    ("table3_main_results.csv", "TABLE_3_MAIN_RESULTS.csv"),
    ("table4_rhspe_ablation.csv", "TABLE_5_RHSPE_ABLATION.csv"),
    ("table5_dsr_ablation.csv", "TABLE_6_DSR_ABLATION.csv"),
    ("table6a_host_generalization.csv", "TABLE_7_HOST_GENERALIZATION.csv"),
    ("table6b_split_robustness.csv", "TABLE_9_SPLIT_ROBUSTNESS.csv"),
    ("table7_efficiency.csv", "TABLE_8_EFFICIENCY.csv"),
]
source_manifest = []
for dest, src in source_map:
    sp = os.path.join(T, src)
    dp = os.path.join(TAB, dest)
    shutil.copyfile(sp, dp)
    with open(sp, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    source_manifest.append((dest, os.path.relpath(sp, PROJECT).replace("\\","/"), digest))

# Figures 3–4: plot canonical dataset names and all paired seeds.
main_rows=rows(os.path.join(T,"TABLE_3_MAIN_RESULTS.csv"))
method_colors={"M0":"#555555","M1":"#2878B5","M2":"#479A62","M3":"#D84A4F"}
fig,axs=plt.subplots(1,3,figsize=(10.4,3.6),sharey=True)
rng=np.random.RandomState(20261007)
for ax,ds in zip(axs,DATASETS):
    rr=[x for x in main_rows if x["dataset"]==ds]
    for i,m in enumerate(["M0","M1","M2","M3"]):
        r=[x for x in rr if x["method"]==m][0]
        vals=np.array([float(z) for z in r["MRR_per_seed"].split(";")])
        ax.scatter(i+rng.uniform(-0.055,0.055,size=len(vals)),vals,s=15,
                   color=method_colors[m],alpha=.48,edgecolor="white",linewidth=.25,zorder=2)
        ax.errorbar(i,float(r["MRR_mean"]),yerr=float(r["MRR_SD"]),fmt="o",
                    color=method_colors[m],markersize=6,capsize=2,elinewidth=1.0,zorder=3)
    ax.set_xticks(range(4)); ax.set_xticklabels(["M0","M1","M2","M3"])
    ax.set_title(DATASET_LABEL[ds],loc="left",fontweight="bold")
    ax.grid(axis="y",alpha=.2); ax.set_ylim(.62,.92)
axs[0].set_ylabel("Final test MRR")
fig.suptitle("Final test results: mean ± SD and paired seeds",fontsize=10,y=1.02)
fig.tight_layout()
savefig(fig,"Figure3")
paired=rows(os.path.join(F,"source_data","FIGURE_C_INNOVATION_GAINS.csv"))
shutil.copyfile(os.path.join(F,"source_data","FIGURE_C_INNOVATION_GAINS.csv"),
                os.path.join(SRC,"Figure4_paired_deltas.csv"))
fig,axs=plt.subplots(1,3,figsize=(10.4,3.7),sharey=True)
contrasts=["M1-M0","M3-M2"]; contrast_colors=["#7A5AA6","#D47A32"]
for ax,ds in zip(axs,DATASETS):
    dsrows=[x for x in paired if x["dataset"]==ds]
    for j,c in enumerate(contrasts):
        vals=np.array([float(x["delta_MRR"]) for x in dsrows if x["contrast"]==c])
        ax.boxplot([vals],positions=[j],widths=.46,showfliers=False,patch_artist=True,
                   boxprops={"facecolor":contrast_colors[j],"alpha":.18,"color":contrast_colors[j]},
                   medianprops={"color":contrast_colors[j],"linewidth":1.3},
                   whiskerprops={"color":contrast_colors[j],"linewidth":1.0},
                   capprops={"color":contrast_colors[j],"linewidth":1.0})
        ax.scatter(j+rng.uniform(-.055,.055,size=len(vals)),vals,s=25,
                   color=contrast_colors[j],alpha=.78,edgecolor="white",linewidth=.45,zorder=3)
        ax.scatter(j,float(vals.mean()),marker="^",s=54,color=contrast_colors[j],
                   edgecolor="white",linewidth=.45,zorder=4)
    ax.axhline(0,color="#444444",linewidth=.8)
    ax.set_xticks([0,1]); ax.set_xticklabels(["M1−M0","M3−M2"])
    ax.set_title(DATASET_LABEL[ds],loc="left",fontweight="bold")
    ax.grid(axis="y",alpha=.2); ax.set_ylim(-.055,.07)
axs[0].set_ylabel("Paired test MRR difference")
fig.suptitle("Paired-seed improvements (points = seeds; triangles = means)",fontsize=10,y=1.02)
fig.tight_layout()
savefig(fig,"Figure4")

# Figure 5: every recorded R-HSPE component and DSR validation control.
rrows = rows(os.path.join(T, "TABLE_5_RHSPE_ABLATION.csv"))
drows = rows(os.path.join(T, "TABLE_6_DSR_ABLATION.csv"))
rnames = ["R0 full"] + ["R%d" % i for i in range(1,9)]
dnames = []
for r in drows:
    if r["component"] not in dnames:
        dnames.append(r["component"])
# Use source labels verbatim to keep every control visible.
rlabels = [
    "R0 full", "R1 zero ranks", "R2 count ablation",
    "R3 mean only", "R4 max only", "R5 count ablation (duplicate)",
    "R6 deduplicate", "R7 rank shuffle", "R8 constant input"
]
rmat = np.zeros((len(rnames), 3))
dmat = np.zeros((len(dnames), 3))
for i, name in enumerate(rnames):
    for j, ds in enumerate(DATASETS):
        hit = [x for x in rrows if x["dataset"]==ds and x["component"].startswith(name)]
        if hit: rmat[i,j] = float(hit[0]["delta_vs_R0"])
for i, name in enumerate(dnames):
    for j, ds in enumerate(DATASETS):
        hit = [x for x in drows if x["dataset"]==ds and x["component"]==name]
        if hit: dmat[i,j] = float(hit[0]["delta_vs_D2"])
rdata = []
for r in rrows:
    rdata.append({"dataset":r["dataset"],"arm":r["component"],"reference":"R0/full R-HSPE",
                  "validation_MRR_mean":r["validation_MRR_mean"],"validation_MRR_SD":r["validation_MRR_SD"],
                  "paired_delta":r["delta_vs_R0"],"paired_wins":r["paired_wins_vs_R0"],
                  "per_seed_MRR":r["per_seed_MRR"]})
ddata = []
for r in drows:
    ddata.append({"dataset":r["dataset"],"arm":r["component"],"arm_id":r["arm"],"reference":"D2/full DSR",
                  "validation_MRR_mean":r["validation_MRR_mean"],"validation_MRR_SD":r["validation_MRR_SD"],
                  "paired_delta":r["delta_vs_D2"],"paired_wins":r["paired_wins_vs_D2"],
                  "per_seed_MRR":r["per_seed_MRR"]})
write_csv(os.path.join(SRC,"Figure5_RHspe_ablation_source.csv"), list(rdata[0].keys()), rdata)
write_csv(os.path.join(SRC,"Figure5_DSR_ablation_source.csv"), list(ddata[0].keys()), ddata)

fig, axes = plt.subplots(2, 1, figsize=(8.6, 10.4), gridspec_kw={"height_ratios":[0.9,1.25]})
lim = max(0.01, float(np.max(np.abs(np.concatenate((rmat.flatten(), dmat.flatten()))))))
for ax, mat, labels, title in [
    (axes[0], rmat, rlabels, "R-HSPE component ablations (reference: R0)"),
    (axes[1], dmat, dnames, "DSR controls (reference: D2)"),
]:
    im = ax.imshow(mat, aspect="auto", cmap="RdBu_r", vmin=-lim, vmax=lim)
    ax.set_xticks(range(3)); ax.set_xticklabels(["Cora","PubMed","CiteSeer"])
    ax.set_yticks(range(len(labels))); ax.set_yticklabels(labels, fontsize=7.5)
    ax.set_title(title, loc="left", fontweight="bold", pad=8)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            color = "white" if abs(mat[i,j]) > lim*0.55 else "#202020"
            ax.text(j, i, "%+.4f" % mat[i,j], ha="center", va="center", fontsize=7, color=color)
    ax.tick_params(axis="y", length=0)
fig.subplots_adjust(left=0.32, right=0.90, top=0.95, bottom=0.05, hspace=0.28)
cax=fig.add_axes([0.925,0.16,0.018,0.70])
cb=fig.colorbar(im,cax=cax); cb.set_label("paired validation MRR difference")
fig.text(0.32,0.012,"Validation only; descriptive, 10 seeds. R2 and R5 are duplicate implementations of one control.",fontsize=8)
savefig(fig,"Figure5")

# Figure 6: full candidate weight distributions and context-conditioned means.
alpha_path = os.path.join(F,"source_data","FIGURE_D_ROUTER_ALPHA_SAMPLE.csv")
ctx_path = os.path.join(F,"source_data","FIGURE_E_ROUTER_BY_CONTEXT.csv")
alpha = rows(alpha_path)
ctx = rows(ctx_path)
alpha_fields = ["alpha_R","alpha_G","alpha_P"]
# Use deterministic bounded samples only for drawing; box summaries use every recorded row.
box_stats = []
positions, labels, facecolors = [], [], []
pos = 1
for ds in DATASETS:
    for fld, short, color in zip(alpha_fields, ["R","G","P"], ["#D66A4A","#4878A8","#4A9465"]):
        vals = np.array([float(x[fld]) for x in alpha if x["dataset"]==ds], dtype=float)
        if not len(vals): continue
        box_stats.append({"label":short,"whislo":float(np.percentile(vals,5)),
                          "q1":float(np.percentile(vals,25)),"med":float(np.percentile(vals,50)),
                          "q3":float(np.percentile(vals,75)),"whishi":float(np.percentile(vals,95)),
                          "fliers":[]})
        positions.append(pos); labels.append(short); facecolors.append(color); pos+=1
    pos+=0.8
fig=plt.figure(figsize=(13.0,4.7))
gs=fig.add_gridspec(1,4,width_ratios=[1.05,0.72,0.72,0.72],wspace=0.34)
ax1=fig.add_subplot(gs[0,0])
artists=ax1.bxp(box_stats, positions=positions, widths=0.62, showfliers=False, patch_artist=True,
                medianprops={"color":"#222222","linewidth":1.2},
                whiskerprops={"color":"#555555","linewidth":0.8},
                capprops={"color":"#555555","linewidth":0.8})
for patch,color in zip(artists["boxes"],facecolors):
    patch.set_facecolor(color); patch.set_alpha(0.58); patch.set_edgecolor("#333333")
centers=[]
for k,ds in enumerate(DATASETS):
    start=1+k*3.8
    centers.append(start+1)
ax1.set_xticks(centers); ax1.set_xticklabels(["Cora","PubMed","CiteSeer"])
ax1.set_ylabel("Router weight")
ax1.set_title("Candidate-level weight distributions",loc="left",fontweight="bold")
ax1.set_ylim(0,1); ax1.grid(axis="y",alpha=.2)
from matplotlib.patches import Patch
ax1.legend(handles=[Patch(facecolor=c,alpha=.58,label=l) for c,l in zip(["#D66A4A","#4878A8","#4A9465"],["R-HSPE","GRAPH","PBD"])],
           frameon=False,ncol=1,loc="upper left",fontsize=8)
bins=["absent","low","medium","high"]
axes=[]
for k,ds in enumerate(DATASETS):
    ax=fig.add_subplot(gs[0,k+1])
    axes.append(ax)
    rr=[x for x in ctx if x["dataset"]==ds]
    rr=sorted(rr,key=lambda x:bins.index(x["R_context_bin"]) if x["R_context_bin"] in bins else 99)
    xvals=[bins.index(x["R_context_bin"]) for x in rr]
    for fld,lab,col,mark in [
        ("mean_alpha_R","R-HSPE", "#D66A4A","o"),
        ("mean_alpha_G","GRAPH", "#4878A8","s"),
        ("mean_alpha_P","PBD", "#4A9465","^")]:
        if rr:
            ax.plot(xvals,[float(x[fld]) for x in rr],marker=mark,color=col,
                    linestyle="-",alpha=.9,linewidth=1.4,markersize=4,label=lab)
    ax.set_xticks(range(4)); ax.set_xticklabels(["Absent","Low","Med.","High"],rotation=25,ha="right",fontsize=7)
    ax.set_ylim(0,1); ax.set_title(DATASET_LABEL[ds],loc="left",fontweight="bold",fontsize=9)
    ax.grid(alpha=.2)
    if k==0: ax.set_ylabel("Mean router weight")
    if k==2: ax.legend(frameon=False,fontsize=7,loc="upper right")
ax1.set_title("Candidate-level distributions",loc="left",fontweight="bold",fontsize=10)
fig.suptitle("Router diagnostics (validation only; descriptive, not causal)",fontsize=10,y=.99)
fig.subplots_adjust(left=.06,right=.99,top=.84,bottom=.22)
savefig(fig,"Figure6")
shutil.copyfile(alpha_path,os.path.join(SRC,"Figure6_router_alpha_sample.csv"))
shutil.copyfile(ctx_path,os.path.join(SRC,"Figure6_router_by_context.csv"))

# Figure 7: exact frozen test MRR and training-time means with seed SD error bars.
main_rows=rows(os.path.join(T,"TABLE_3_MAIN_RESULTS.csv"))
eff_rows=rows(os.path.join(T,"TABLE_8_EFFICIENCY.csv"))
fig,axs=plt.subplots(1,3,figsize=(11.5,4.1),sharey=True)
method_colors={"M0":"#555555","M1":"#2878B5","M2":"#479A62","M3":"#D84A4F"}
method_offsets={
 "cora":{"M0":(-14,-16),"M1":(-3,14),"M2":(-14,20),"M3":(10,-19)},
 "pubmed":{"M0":(-8,-24),"M1":(-4,14),"M2":(-18,18),"M3":(10,-18)},
 "citeseer":{"M0":(-12,16),"M1":(-14,-21),"M2":(-20,17),"M3":(11,-16)}
}
for ax,ds in zip(axs,DATASETS):
    mr=[x for x in main_rows if x["dataset"]==ds]
    er={x["method"]:x for x in eff_rows if x["dataset"]==ds}
    for r in mr:
        e=er[r["method"]]
        x=float(e["train_wall_seconds_mean"]); xs=float(e["train_wall_seconds_SD"])
        y=float(r["MRR_mean"]); ys=float(r["MRR_SD"])
        ax.errorbar(x,y,xerr=xs,yerr=ys,fmt="o",color=method_colors[r["method"]],
                    markersize=6,capsize=2,elinewidth=.8,zorder=3)
        count=int(e["parameters_total"])
        short="%s (%s k)"%(r["method"],format(count/1000.0,".0f"))
        ax.annotate(short,(x,y),xytext=method_offsets[ds][r["method"]],
                    textcoords="offset points",fontsize=7.5,color="#222222",
                    arrowprops={"arrowstyle":"-","color":"#777777","lw":.45})
    ax.set_title(DATASET_LABEL[ds],loc="left",fontweight="bold")
    ax.set_xlabel("Mean training wall time (s)")
    ax.grid(alpha=.2)
axs[0].set_ylabel("Final test MRR (mean ± SD)")
fig.suptitle("Predictive performance and measured training cost",fontsize=11,y=1.02)
fig.tight_layout()
savefig(fig,"Figure7")
shutil.copyfile(os.path.join(T,"TABLE_3_MAIN_RESULTS.csv"),os.path.join(SRC,"Figure7_main_test_results.csv"))
shutil.copyfile(os.path.join(T,"TABLE_8_EFFICIENCY.csv"),os.path.join(SRC,"Figure7_efficiency.csv"))

# Compact human-readable table companions. Complete frozen source rows remain in CSV.
table1=rows(os.path.join(T,"TABLE_1_DATASETS.csv"))
table3=rows(os.path.join(T,"TABLE_3_MAIN_RESULTS.csv"))
table2=rows(os.path.join(T,"TABLE_2_EXTERNAL_BASELINES.csv"))
table4=rrows; table5=drows
table6a=rows(os.path.join(T,"TABLE_7_HOST_GENERALIZATION.csv"))
table6b=rows(os.path.join(T,"TABLE_9_SPLIT_ROBUSTNESS.csv"))
table7=rows(os.path.join(T,"TABLE_8_EFFICIENCY.csv"))
docs=[]
docs.append("# Table 1. Dataset and protocol statistics\n\nFrozen undirected split; evaluation has 20 negatives per positive query. Main test protocol: seeds 0–9, five epochs, final checkpoint.\n\n"+md_table(["Dataset","Nodes","Train positives","Validation queries","Test queries","Negatives/query","Seeds","Epochs"],[[r["dataset"],r["nodes"],r["train_edges"],r["validation_queries"],r["test_queries"],"20","0–9","5, final"] for r in table1])+"\n\nSource: "+source_map[0][1]+".")
docs.append("# Table 2. External baseline comparability\n\nNo external published method was reimplemented under the exact frozen data, candidate, seed, and five-epoch protocol. NR means no comparable final test result; it is not a zero score. Internal heuristic and host validation anchors are retained in the source CSV and must not be compared with Table 3 test scores.\n\n"+md_table(["Baseline / class","Final protocol test result","Reason"],[
["SEAL","NR","Not reimplemented under frozen protocol"],
["BUDDY","NR","Not reimplemented under frozen protocol"],
["Neo-GNN","NR","Not reimplemented under frozen protocol"],
["LPFormer","NR","Not reimplemented under frozen protocol"],
["CN / AA / RA","NR","Training-graph validation only; not test-comparable"],
["NCN host","NR","Validation-only host-parity results; distinct protocol"]
])+"\n\nSource and detailed validation-only rows: "+source_map[1][1]+".")
docs.append("# Table 3. Final M0–M3 test results\n\nMeans over 10 paired seeds; MRR is mean ± sample SD. All other metrics are means. Per-seed values are in the companion CSV.\n\n"+md_table(["Dataset","Method","MRR mean ± SD","Median","Δ vs M0","Wins","CE","Hits@10","Hits@20","AUC","AP"],[[r["dataset"],r["method"],fmt(r["MRR_mean"],4)+" ± "+fmt(r["MRR_SD"],4),fmt(r["MRR_median"],4),fmt(r["MRR_paired_delta_vs_M0"],4),str(r["paired_wins_vs_M0"])+"/10",fmt(r["CE_mean"],4),fmt(r["HITS10_mean"],4),fmt(r["HITS20_mean"],4),fmt(r["AUC_mean"],4),fmt(r["AP_mean"],4)] for r in table3])+"\n\nSource: "+source_map[2][1]+".")
rhspe_def = {"R0/full R-HSPE":"Full R-HSPE","R1":"Zero rank inputs","R2":"Count-ablation transform","R3":"Mean-only pooling","R4":"Max-only pooling","R5":"Duplicate of R2 count ablation","R6":"Deduplicate repeated tokens","R7":"Rank-context shuffle","R8":"Constant-input control"}
docs.append("# Table 4. R-HSPE component ablations\n\nValidation-only, 10 seeds. Paired delta and wins are versus R0/full R-HSPE. R2 and R5 implement the same count-ablation transform and yield identical per-seed results; they are one effective control.\n\n"+md_table(["Dataset","Arm","Definition","MRR mean ± SD","Δ vs R0","Wins","CE","AUC"],[[r["dataset"],r["component"],rhspe_def.get(r["component"],r["component"]),fmt(r["validation_MRR_mean"],4)+" ± "+fmt(r["validation_MRR_SD"],4),fmt(r["delta_vs_R0"],4),str(r["paired_wins_vs_R0"])+"/10",fmt(r["validation_CE_mean"],4),fmt(r["validation_AUC_mean"],4)] for r in table4])+"\n\nPer-seed MRR and complete source fields: "+source_map[3][0]+".")
docs.append("# Table 5. DSR routing and control ablations\n\nValidation-only, 10 seeds. Paired delta and wins are versus D2/full DSR. Nominal parameter matching does not guarantee equal effective capacity; all control arms are retained.\n\n"+md_table(["Dataset","Arm","MRR mean ± SD","Δ vs D2","Wins","CE","AUC"],[[r["dataset"],r["component"],fmt(r["validation_MRR_mean"],4)+" ± "+fmt(r["validation_MRR_SD"],4),fmt(r["delta_vs_D2"],4),str(r["paired_wins_vs_D2"])+"/10",fmt(r["validation_CE_mean"],4),fmt(r["validation_AUC_mean"],4)] for r in table5])+"\n\nPer-seed MRR and complete source fields: "+source_map[4][0]+".")
split_rows=[r for r in table6b if r.get("split_seed")!="ALL"]
docs.append("# Table 6. Robustness and transfer\n\n## 6A. NCN host generalization (validation-only)\n\n"+md_table(["Dataset","Method","MRR mean ± SD","Role"],[[r["dataset"],r["method"],fmt(r["validation_MRR_mean"],4)+" ± "+fmt(r["validation_MRR_SD"],4),r["data_role"]] for r in table6a])+"\n\n## 6B. Train-derived split robustness (validation-only)\n\nEach inner-validation split is reported separately; 3 optimization seeds are used per split. Rows are not pooled as if split seeds were independent datasets.\n\n"+md_table(["Dataset","Split","Method","MRR mean ± within-split SD","Seeds"],[[r["dataset"],r["split_seed"],r["method"],fmt(r["split_mean_MRR"],4)+" ± "+fmt(r["within_split_SD"],4),r["n_train_seeds"]] for r in split_rows])+"\n\nComplete source CSVs: "+source_map[5][0]+" and "+source_map[6][0]+".")
docs.append("# Table 7. Efficiency\n\nFrozen-run mean ± SD wall time over 10 seeds; peak GPU allocation mean; inference timing is five validation trials after five warmups for seed 0. NR fields were not persisted by the runner.\n\n"+md_table(["Dataset","Method","Parameters","Added","Train wall s mean ± SD","Peak GPU MB","Val inference s, seed 0"],[[r["dataset"],r["method"],r["parameters_total"],r["added_parameters_vs_M0"],fmt(r["train_wall_seconds_mean"],3)+" ± "+fmt(r["train_wall_seconds_SD"],3),fmt(r["peak_GPU_VRAM_MB_mean"],1),fmt(r["validation_inference_seconds_median_seed0"],4)] for r in table7])+"\n\nCache sizes and all timing trials: "+source_map[7][0]+". Preprocessing seconds, test-inference time, and training CPU peak RAM are NR.")
for i,doc in enumerate(docs,1):
    with open(os.path.join(TAB,"table%d.md"%i),"w",encoding="utf-8") as f: f.write(doc+"\n")
# Table 6 has two source CSVs; copy a numbered reader file.
with open(os.path.join(TAB,"table6.md"),"w",encoding="utf-8") as f: f.write(docs[5]+"\n")

manifest_lines=["# Source manifest","",
"All figures and tables are derived from frozen experiment outputs; no model evaluation was performed during manuscript generation.","",
"| Manuscript output | Frozen source | SHA-256 |","|---|---|---|"]
for dest,src,digest in source_manifest:
    manifest_lines.append("| "+dest+" | "+src+" | "+digest+" |")
manifest_lines += ["","Figures 1–2 were copied from the preserved V2 editable draw.io exports and their existing PDF/SVG/PNG renderings. Figures 3–4 and 7 were generated from the frozen final per-seed result CSVs. Figures 5–6 were generated from the frozen ablation and router-diagnostic CSVs. No model evaluation was performed during figure generation."]
with open(os.path.join(TAB,"PROVENANCE.md"),"w",encoding="utf-8") as f: f.write("\n".join(manifest_lines)+"\n")
print("Generated Figure5, Figure6, table CSV/Markdown companions, source manifest.")
