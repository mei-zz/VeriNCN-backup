from __future__ import print_function
import os,csv
P=r"E:\我的资料库\Documents\Downloads\DCDLP-main"
O=os.path.join(P,"PAPER_PREP","SUBMISSION_DRAFT_V3")
D=os.path.join(O,"tables")
def rd(name):
    with open(os.path.join(D,name),"r",newline="",encoding="utf-8-sig") as f:return list(csv.DictReader(f))
def num(v,n=4):
    try:return ("{:."+str(n)+"f}").format(float(v))
    except:return str(v)
def dn(v):
    return {"cora":"Cora","pubmed":"PubMed","citeseer":"CiteSeer"}.get(v.lower(),v)
def md(head,rows):
    s=["| "+" | ".join(head)+" |","| "+" | ".join(["---"]*len(head))+" |"]
    for r in rows:s.append("| "+" | ".join(str(x).replace("|","/").replace("\n"," ") for x in r)+" |")
    return "\n".join(s)
def by_dataset(rows,fn):
    out=[]
    for ds in ["cora","pubmed","citeseer"]:
        rr=[x for x in rows if x["dataset"]==ds]
        if rr:out.append("#### "+dn(ds)+"\n\n"+fn(rr))
    return "\n\n".join(out)
t1=rd("table1_dataset_protocol.csv");t2=rd("table2_external_baselines.csv");t3=rd("table3_main_results.csv")
t4=rd("table4_rhspe_ablation.csv");t5=rd("table5_dsr_ablation.csv")
t6a=rd("table6a_host_generalization.csv");t6b=rd("table6b_split_robustness.csv")
t7=rd("table7_efficiency.csv")
docs=[]
docs.append("# Table 1. Dataset and common-protocol statistics\n\nFrozen undirected splits. Each evaluation query has 20 fixed negatives; the main test protocol uses paired seeds 0–9, five epochs, and the final checkpoint.\n\n"+md(["Dataset","Nodes","Train positives","Validation / test queries","Evaluation / training protocol"],
[[dn(r["dataset"]),r["nodes"],r["train_edges"],r["validation_queries"]+" / "+r["test_queries"],"20 negatives; seeds 0–9; 5 epochs"] for r in t1]))
docs.append("# Table 2. External baseline comparability\n\nNR means no protocol-compatible final test score is available. The source CSV also retains internal CN/AA/RA and NCN validation-only anchors; those are not compared to Table 3 test scores.\n\n"+md(["Method","Comparable test result","Status"],
[[n,"NR","Not run under the common protocol"] for n in ["SEAL","BUDDY","Neo-GNN","LPFormer"]]))
panelA=md(["Dataset","Method","MRR mean ± SD","Median","Δ vs M0","Wins"],
[[dn(r["dataset"]),r["method"],num(r["MRR_mean"])+" ± "+num(r["MRR_SD"]),num(r["MRR_median"]),num(r["MRR_paired_delta_vs_M0"]),str(r["paired_wins_vs_M0"])+"/10"] for r in t3])
panelB=by_dataset(t3,lambda rr:md(["Method","CE","Hits@10","Hits@20","ROC-AUC","AP"],
[[r["method"],num(r["CE_mean"]),num(r["HITS10_mean"]),num(r["HITS20_mean"]),num(r["AUC_mean"]),num(r["AP_mean"])] for r in rr]))
docs.append("# Table 3. Final M0–M3 test results\n\nTen paired seeds; mean and sample SD. Full per-seed values for every metric are in table3_main_results.csv.\n\n### Panel A. Primary metric: MRR\n\n"+panelA+"\n\n### Panel B. Secondary metrics\n\n"+panelB)
rdef={"R0/full R-HSPE":"R0 full","R1":"R1 zero ranks","R2":"R2 count ablation","R3":"R3 mean-only","R4":"R4 max-only","R5":"R5 count ablation (duplicate)","R6":"R6 deduplicate tokens","R7":"R7 rank shuffle","R8":"R8 constant input"}
rpanel=by_dataset(t4,lambda rr:md(["Arm","MRR mean ± SD","Δ vs R0","Wins","CE / AUC"],
[[rdef.get(x["component"],x["component"]),num(x["validation_MRR_mean"])+" ± "+num(x["validation_MRR_SD"]),num(x["delta_vs_R0"]),str(x["paired_wins_vs_R0"])+"/10",num(x["validation_CE_mean"])+" / "+num(x["validation_AUC_mean"])] for x in rr]))
docs.append("# Table 4. R-HSPE component ablations\n\nValidation-only, 10 seeds per dataset. Paired deltas and wins are versus R0/full R-HSPE. R2 and R5 are code-equivalent count-ablation transforms with identical per-seed outcomes; they are one control, not independent replications. The source CSV preserves every recorded arm and per-seed value.\n\n"+rpanel)
dsr_panel=by_dataset(t5,lambda rr:md(["Arm","MRR mean ± SD","Δ vs D2","Wins","CE / AUC"],
[[x["component"],num(x["validation_MRR_mean"])+" ± "+num(x["validation_MRR_SD"]),num(x["delta_vs_D2"]),str(x["paired_wins_vs_D2"])+"/10",num(x["validation_CE_mean"])+" / "+num(x["validation_AUC_mean"])] for x in rr]))
docs.append("# Table 5. DSR routing and mechanism controls\n\nValidation-only, 10 seeds per dataset. D2 is full DSR; all recorded equal/global routing, expert removals, shuffled/constant context, duplicate-source, and router-state controls are included. Paired deltas and wins use D2. Matching declared counts does not imply equal effective capacity. See the source CSV for per-seed MRR, CE, and AUC.\n\n"+dsr_panel)
docs.append("# Table 6. Robustness and transfer\n\nAll results are validation-only.\n\n### Panel A. NCN host generalization (10 seeds)\n\n"+md(["Dataset","Method","MRR mean ± SD"],
[[dn(r["dataset"]),r["method"],num(r["validation_MRR_mean"])+" ± "+num(r["validation_MRR_SD"])] for r in t6a])+
"\n\n### Panel B. Train-derived inner-validation splits (3 seeds per split)\n\nEach split and method is reported separately; split seed is not an optimization seed.\n\n"+by_dataset([r for r in t6b if r["split_seed"]!="ALL"],lambda rr:md(["Split","Method","MRR mean ± within-split SD","n"],
[[r["split_seed"],r["method"],num(r["split_mean_MRR"])+" ± "+num(r["within_split_SD"]),r["n_train_seeds"]] for r in rr])))
cache_rows=[]
for ds in ["cora","pubmed","citeseer"]:
    r=next(x for x in t7 if x["dataset"]==ds)
    cache_rows.append([dn(ds),num(float(r["R_feature_cache_bytes"])/1048576,2),num(float(r["GRAPH_PATH_feature_cache_bytes"])/1048576,2),num(float(r["router_context_cache_bytes"])/1048576,2),num(float(r["validation_process_RSS_peak_bytes_seed0"])/1073741824,2)])
docs.append("# Table 7. Efficiency and model size\n\nFrozen-run training time and peak GPU memory are summarized over 10 seeds. Validation inference is the median of five measured seed-0 passes after five warmups. NR means the frozen runner did not persist that measurement. Training-process CPU peak memory and isolated preprocessing/test-inference time remain NR.\n\n### Panel A. Model size and measured runtime\n\n"+by_dataset(t7,lambda rr:md(["Method","Parameters","Added","Train s mean ± SD","GPU peak MB","Val. inference s"],
[[r["method"],r["parameters_total"],r["added_parameters_vs_M0"],num(r["train_wall_seconds_mean"],3)+"±"+num(r["train_wall_seconds_SD"],3),num(r["peak_GPU_VRAM_MB_mean"],1),num(r["validation_inference_seconds_median_seed0"])] for r in rr]))+"\n\n### Panel B. Feature caches and validation-process memory\n\nCache sizes are shared preprocessing artifacts per dataset. RSS is the peak validation-process resident set for seed 0; it is not the training CPU-memory peak.\n\n"+md(["Dataset","R-HSPE cache (MiB)","GRAPH/PBD cache (MiB)","Router-state cache (MiB)","Validation RSS (GiB)"],cache_rows)+"\n\nPer-seed runtimes, individual timing trials, and all original fields: table7_efficiency.csv.")
for i,doc in enumerate(docs,1):
    with open(os.path.join(D,"table%d.md"%i),"w",encoding="utf-8") as f:f.write(doc+"\n")
# Preserve individual Table 6 panel reader files.
with open(os.path.join(D,"table6a_host_generalization.md"),"w",encoding="utf-8") as f:
    f.write("# Table 6A. Host generalization\n\n"+md(["Dataset","Method","MRR mean ± SD"],[[dn(r["dataset"]),r["method"],num(r["validation_MRR_mean"])+" ± "+num(r["validation_MRR_SD"])] for r in t6a])+"\n")
with open(os.path.join(D,"table6b_split_robustness.md"),"w",encoding="utf-8") as f:
    f.write("# Table 6B. Inner validation by train-derived split\n\n"+docs[5].split("### Panel B. Train-derived inner-validation splits (3 seeds per split)\n\n",1)[1]+"\n")
# Append compact paper-formatted tables after Conclusion and before citation bibliography heading.
path=os.path.join(O,"manuscript.md")
with open(path,"r",encoding="utf-8") as f:text=f.read()
start=text.index("# Tables\n")
end=text.index("# References",start)
tbl="\n\n# Tables\n\n"
for doc in docs:
    lines=doc.splitlines()
    title=lines[0].replace("# ","",1)
    body="\n".join(lines[2:])
    tbl+="## "+title+"\n\n"+body+"\n\n"
with open(path,"w",encoding="utf-8") as f:f.write(text[:start]+tbl+text[end:])
print("Rebuilt compact publication tables and embedded them in manuscript.")
