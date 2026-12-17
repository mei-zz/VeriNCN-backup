from __future__ import print_function
import os, csv

PROJECT=r"E:\我的资料库\Documents\Downloads\DCDLP-main"
OUT=os.path.join(PROJECT,"PAPER_PREP","SUBMISSION_DRAFT_V3")
TAB=os.path.join(OUT,"tables")

def read(name):
    with open(os.path.join(TAB,name),"r",newline="",encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def f(v,n=4):
    try:return ("{:."+str(n)+"f}").format(float(v))
    except:return str(v)

def table(headers,rows):
    lines=["| "+" | ".join(headers)+" |","| "+" | ".join(["---"]*len(headers))+" |"]
    for row in rows:
        lines.append("| "+" | ".join(str(x).replace("|","/").replace("\n"," ") for x in row)+" |")
    return "\n".join(lines)

t1=read("table1_dataset_protocol.csv")
t2=read("table2_external_baselines.csv")
t3=read("table3_main_results.csv")
t4=read("table4_rhspe_ablation.csv")
t5=read("table5_dsr_ablation.csv")
t6a=read("table6a_host_generalization.csv")
t6b=read("table6b_split_robustness.csv")
t7=read("table7_efficiency.csv")

blocks=[]
blocks.append(("Table 1. Dataset and common-protocol statistics",
"Frozen undirected split sizes and evaluation populations. Main results use seeds 0–9, five epochs, and the final checkpoint.",
table(["Dataset","Nodes","Train positives","Validation queries","Test queries","Negatives/query","Main seeds / schedule"],
[[r["dataset"],r["nodes"],r["train_edges"],r["validation_queries"],r["test_queries"],"20","0–9; 5 epochs"] for r in t1])))
extnames=["SEAL","BUDDY","Neo-GNN","LPFormer"]
extrows=[[n,"NR","No protocol-compatible reimplementation in the final experiment bundle"] for n in extnames]
blocks.append(("Table 2. External baseline comparability",
"NR indicates that no comparable final-test score is available. Internal CN/AA/RA and NCN validation anchors are retained in the accompanying source CSV, but are not test comparisons.",
table(["Method","Final-protocol test MRR","Status"],extrows)))
blocks.append(("Table 3. Final M0–M3 test results",
"Panel A reports primary MRR. Means and sample SDs are over 10 paired seeds; wins are paired wins against M0. Panel B reports secondary metrics. Full per-seed values are in table3_main_results.csv.",
"### Panel A. Primary metric\n\n"+table(["Dataset","Method","MRR mean ± SD","Median","Δ vs M0","Wins vs M0"],
[[r["dataset"],r["method"],f(r["MRR_mean"])+" ± "+f(r["MRR_SD"]),f(r["MRR_median"]),f(r["MRR_paired_delta_vs_M0"]),str(r["paired_wins_vs_M0"])+"/10"] for r in t3])+
"\n\n### Panel B. Secondary metrics\n\n"+table(["Dataset","Method","CE","Hits@10","Hits@20","ROC-AUC","AP"],
[[r["dataset"],r["method"],f(r["CE_mean"]),f(r["HITS10_mean"]),f(r["HITS20_mean"]),f(r["AUC_mean"]),f(r["AP_mean"])] for r in t3])))
rdef={"R0/full R-HSPE":"full R-HSPE","R1":"zero size-rank inputs","R2":"count ablation A","R3":"mean-only pooling","R4":"max-only pooling","R5":"count ablation B; identical to R2","R6":"deduplicate repeated tokens","R7":"rank-context shuffle","R8":"constant input"}
blocks.append(("Table 4. R-HSPE component ablations",
"Validation-only, 10 seeds; all rows are shown. Paired differences and wins use R0/full R-HSPE. R2 and R5 are code-equivalent transformations with identical per-seed outcomes, so they constitute one control rather than independent evidence.",
table(["Dataset","Arm / intervention","MRR mean ± SD","Δ vs R0","Wins","CE / AUC"],
[[r["dataset"],rdef.get(r["component"],r["component"]),f(r["validation_MRR_mean"])+" ± "+f(r["validation_MRR_SD"]),f(r["delta_vs_R0"]),str(r["paired_wins_vs_R0"])+"/10",f(r["validation_CE_mean"])+" / "+f(r["validation_AUC_mean"])] for r in t4])))
blocks.append(("Table 5. DSR routing and mechanism controls",
"Validation-only, 10 seeds; all recorded control arms are included. Paired differences and wins use D2/full DSR. Matching declared parameter counts does not guarantee equal effective capacity.",
table(["Dataset","Arm","MRR mean ± SD","Δ vs D2","Wins","CE / AUC"],
[[r["dataset"],r["component"],f(r["validation_MRR_mean"])+" ± "+f(r["validation_MRR_SD"]),f(r["delta_vs_D2"]),str(r["paired_wins_vs_D2"])+"/10",f(r["validation_CE_mean"])+" / "+f(r["validation_AUC_mean"])] for r in t5])))
split_rows=[r for r in t6b if r["split_seed"]!="ALL"]
blocks.append(("Table 6. Robustness and transfer",
"All results are validation-only. Panel A compares the NCN host and its R-HSPE integration across datasets (10 seeds). Panel B reports every train-derived inner split and method separately (3 seeds per split).",
"### Panel A. Host generalization\n\n"+table(["Dataset","Method","Validation MRR mean ± SD"],
[[r["dataset"],r["method"],f(r["validation_MRR_mean"])+" ± "+f(r["validation_MRR_SD"])] for r in t6a])+
"\n\n### Panel B. Train-derived inner-validation splits\n\n"+table(["Dataset","Split","Method","MRR mean ± within-split SD","Seeds"],
[[r["dataset"],r["split_seed"],r["method"],f(r["split_mean_MRR"])+" ± "+f(r["within_split_SD"]),r["n_train_seeds"]] for r in split_rows])))
blocks.append(("Table 7. Efficiency and model size",
"Frozen-run averages over 10 seeds unless noted. Validation inference is median of five measured seed-0 passes after five warmups. NR fields were not persisted by the runner.",
table(["Dataset","Method","Parameters","Added","Train wall time (s), mean ± SD","Peak GPU (MB)","Val inference (s)"],
[[r["dataset"],r["method"],r["parameters_total"],r["added_parameters_vs_M0"],f(r["train_wall_seconds_mean"],3)+" ± "+f(r["train_wall_seconds_SD"],3),f(r["peak_GPU_VRAM_MB_mean"],1),f(r["validation_inference_seconds_median_seed0"])] for r in t7])))

# Store the paper-formatted tables separately from full per-seed CSVs.
for i,(title,note,content) in enumerate(blocks,1):
    with open(os.path.join(TAB,"table%d.md"%i),"w",encoding="utf-8") as fobj:
        fobj.write("# "+title+"\n\n"+note+"\n\n"+content+"\n")
# Replace the outdated single-table companions for Table 6 with its two evidence sources.
with open(os.path.join(TAB,"table6a_host_generalization.md"),"w",encoding="utf-8") as fobj:
    fobj.write("# Table 6A. Host generalization\n\n"+blocks[5][2].split("### Panel B.")[0].replace("### Panel A. Host generalization\n\n","")+"\n")
with open(os.path.join(TAB,"table6b_split_robustness.md"),"w",encoding="utf-8") as fobj:
    fobj.write("# Table 6B. Train-derived split robustness\n\n"+blocks[5][2].split("### Panel B. Train-derived inner-validation splits\n\n",1)[1]+"\n")

doc=os.path.join(OUT,"manuscript.md")
with open(doc,"r",encoding="utf-8") as fobj: text=fobj.read()
text=text.replace("## 4.1 Candidate-specific hyperedge-pair context\n","## 4.1 Candidate-specific hyperedge-pair context\n",1)
anchor="Consequently, R-HSPE preserves selected descriptor multiplicities, not a lossless encoding of the full hypergraph.\n"
fig1="""

![Schematic candidate-local incidence motif.](figures/Figure1.png)

**Figure 1. Candidate-local hyperedge-pair context.** One shared support contributes once to the support count but contributes all cross-products of qualifying endpoint-role hyperedges. The drawing is schematic, not a measured graph instance. The candidate edge is absent. The frozen multiset permits the same effective hyperedge in both roles and retains repeated descriptors.
"""
text=text.replace(anchor,anchor+fig1,1)
anchor2="The three experts add 225 declared parameters and the router 83, or 308 declared added parameters. Zero initialization of the expert heads and router output makes the initial residual zero and initial routing uniform.\n"
fig2="""

![Overall R-HSPE and DSR architecture.](figures/Figure2.png)

**Figure 2. R-HSPE and DSR architecture.** Candidate-masked, training-visible structure supplies the R-HSPE, GRAPH, and PBD branches. The symmetric six-value state drives the learned soft router. The weighted residual is added to the NCNC host score, which is not itself routed. All boxes labeled by declared parameter count use the frozen implementation; nominal equality does not imply equal effective capacity.
"""
text=text.replace(anchor2,anchor2+fig2,1)
text=text.replace("Per-seed paired MRR differences for M1−M0 and M3−M2, plotted from the stored ten-seed test records. Horizontal zero indicates no difference; points are the actual paired seed differences. Small sample size and the fixed split limit generalization inference.","Boxplots summarize the stored ten-seed paired MRR differences for M1−M0 and M3−M2; green triangles mark the means. Horizontal zero indicates no difference. Small sample size and the fixed split limit generalization inference.")
text=text.replace("Table 7 reports frozen-run training wall time and mean peak GPU allocation for the main methods. Parameters counts are the model totals from the same runner.","Table 7 reports frozen-run training wall time and mean peak GPU allocation for the main methods. Parameter counts are the model totals from the same runner.")
text=text.replace("The strong host is NCNC. M0 denotes NCNC, M1 NCNC+R-HSPE, M2 the equal-weight R/G/P fusion, and M3 candidate-adaptive DSR(R/G/P).","The strong host is NCNC with a 256-dimensional one-layer pure-GCN encoder and a three-layer predictor. Dataset learning rates for the graph encoder/predictor are 0.0043/0.0024 on Cora, 0.0097/0.0020 on PubMed, and 0.0085/0.0078 on CiteSeer; batch sizes are 1152, 2048, and 384, respectively. Adam uses the frozen host defaults with zero weight decay, and the official training-graph negative sampler is retained. M0 denotes NCNC, M1 NCNC+R-HSPE, M2 the equal-weight R/G/P fusion, and M3 candidate-adaptive DSR(R/G/P).")
text=text.replace("where $P_3$ and $P_4$ are exact target-masked simple path counts of lengths three and four on the training-visible graph; $d_u,d_v$ are endpoint degrees in that graph.","For $\ell\\in\\{3,4\\}$, define $P_\\ell(u,v)=|\\{(x_0,\\ldots,x_\\ell):x_0=u,x_\\ell=v,(x_{j-1},x_j)\\in A_{\\mathrm{tr}}^{-(u,v)},\\text{ and }x_0,\\ldots,x_\\ell\\text{ are pairwise distinct}\\}|$. Thus $P_3$ and $P_4$ count exact target-masked simple paths of lengths three and four; $d_u,d_v$ are endpoint degrees in that graph.")
needle="# References\n\nSee references.bib for the verified bibliographic records and citation metadata."
tables_md="\n\n# Tables\n\n"
for title,note,content in blocks:
    tables_md+="## "+title+"\n\n"+note+"\n\n"+content+"\n\n"
replacement=tables_md+"# References"
if needle not in text: raise RuntimeError("References anchor not found in manuscript")
text=text.replace(needle,replacement,1)
with open(doc,"w",encoding="utf-8") as fobj:fobj.write(text)
print("Assembled manuscript figures, protocol details, equations, and Tables 1–7.")

