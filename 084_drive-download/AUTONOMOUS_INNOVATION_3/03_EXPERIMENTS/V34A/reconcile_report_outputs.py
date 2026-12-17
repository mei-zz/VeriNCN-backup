import csv, hashlib, importlib.util, json, math, pathlib, shutil, statistics
import numpy as np

OUT=pathlib.Path("/home/ubuntu/lchr_v2/result/innovation_strengthening/V34A_RHSPE_STRUCTURAL_NECESSITY")
RUNNER=OUT/"experiment/v34a.py"
def backup(p):
    p=pathlib.Path(p)
    if not p.exists(): return
    b=p.with_name(p.stem+"_GENERATED_UNRECONCILED"+p.suffix)
    if not b.exists(): shutil.copy2(p,b)
def atomic_json(p,obj):
    tmp=p.with_suffix(p.suffix+".reconcile_tmp")
    tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False))
    tmp.replace(p)
def read_csv(p):
    with pathlib.Path(p).open(newline="") as f: return list(csv.DictReader(f))
def write_csv(p,rows,fields):
    tmp=pathlib.Path(str(p)+".reconcile_tmp")
    with tmp.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    tmp.replace(p)
def canonical(label):
    return label.replace("C1-CC","C1-C")
def exact_p(d):
    obs=abs(float(np.mean(d))); vals=[]
    for bits in range(1<<len(d)):
        signs=np.asarray([1 if bits&(1<<i) else -1 for i in range(len(d))])
        vals.append(abs(float(np.mean(d*signs))))
    return float(np.sum(np.asarray(vals)>=obs-1e-15)/len(vals))
def main():
    phaseb=OUT/"05_CONFIRMATION/CONFIRMATION_STATISTICS.json"
    phaseb_csv=OUT/"05_CONFIRMATION/PHASE_B_PAIRED_CONTRASTS.csv"
    phaseb_runs=OUT/"05_CONFIRMATION/PHASE_B_RESULTS.csv"
    budgetc=OUT/"06_ROBUSTNESS/TRAINING_BUDGET_CONTRASTS.csv"
    budgetr=OUT/"06_ROBUSTNESS/TRAINING_BUDGET_RESULTS.csv"
    for p in [phaseb,phaseb_csv,budgetc,OUT/"C2C_HANDOFF.md",OUT/"FINAL_REPORT.md",OUT/"RESULTS_SUMMARY.json",OUT/"RESULTS_SUMMARY_ZH.md"]:
        backup(p)
    raw_b=read_csv(phaseb_runs)
    assert len(raw_b)==90 and len({(r["dataset"],int(r["seed"]),r["arm"]) for r in raw_b})==90
    run={(r["dataset"],int(r["seed"]),r["arm"]):r for r in raw_b}
    stats=json.loads(phaseb.read_text())
    assert stats["state"]=="COMPLETE" and len(stats["contrasts"])==15
    for e in stats["contrasts"]:
        e["contrast"]=canonical(e["contrast"])
        control=e["contrast"].split("-")[1]
        seeds=stats["seeds"]
        d=np.asarray([float(run[(e["dataset"],s,"C1")]["mrr"])-float(run[(e["dataset"],s,control)]["mrr"]) for s in seeds],float)
        assert np.max(np.abs(d-np.asarray(e["deltas_by_seed"],float)))<1e-12, (e["dataset"],e["contrast"],"MRR delta mismatch")
        e["deltas_by_seed"]=d.tolist();e["mean"]=float(d.mean());e["sample_sd"]=float(d.std(ddof=1));e["median"]=float(np.median(d));e["wins"]=int(np.sum(d>0));e["exact_sign_flip_p_two_sided"]=exact_p(d)
        rng=np.random.default_rng(345999);draws=rng.integers(0,len(d),size=(10000,len(d)));boot=d[draws].mean(axis=1)
        e["paired_bootstrap_95pct"]=[float(np.quantile(boot,.025)),float(np.quantile(boot,.975))]
        for field,metric in [("delta_ce","ce"),("delta_hits10","hits10"),("delta_hits20","hits20"),("delta_roc_auc","roc_auc"),("delta_average_precision","average_precision")]:
            actual=np.asarray([float(run[(e["dataset"],s,"C1")][metric])-float(run[(e["dataset"],s,control)][metric]) for s in seeds])
            stored=e[field]["per_seed"]
            assert np.max(np.abs(actual-np.asarray(stored,float)))<1e-12,(e["dataset"],e["contrast"],metric)
            e[field]={"mean":float(actual.mean()),"sample_sd":float(actual.std(ddof=1)),"per_seed":actual.tolist()}
    order=sorted(range(len(stats["contrasts"])),key=lambda i:stats["contrasts"][i]["exact_sign_flip_p_two_sided"])
    adj=[None]*len(order);running=0.
    for rank,i in enumerate(order):
        running=max(running,min(1.,(len(order)-rank)*stats["contrasts"][i]["exact_sign_flip_p_two_sided"]));adj[i]=running
    for i,e in enumerate(stats["contrasts"]):
        e["holm_adjusted_p"]=adj[i];e["holm_significant_0_05"]=adj[i]<=.05
    stats["comparison_family_size"]=15;stats["correction"]="Holm step-down over predeclared 15 paired contrasts"
    backup(phaseb);atomic_json(phaseb,stats)
    rows=read_csv(phaseb_csv)
    for r in rows:r["contrast"]=canonical(r["contrast"])
    write_csv(phaseb_csv,rows,list(rows[0]))
    arows=read_csv(OUT/"04_DISCOVERY/PHASE_A_RESULTS.csv")
    rrows=read_csv(budgetr)
    assert len(arows)==81 and len(rrows)==45
    amap={(x["dataset"],int(x["seed"]),x["arm"]):x for x in arows}
    rmap={(x["dataset"],int(x["seed"]),x["arm"]):x for x in rrows}
    old=read_csv(budgetc);oldmap={(x["dataset"],int(x["seed"]),canonical(x["contrast"])):x for x in old}
    out=[]
    for ds in ("cora","pubmed","citeseer"):
      for c in ("C2","C4","C7","C0"):
       for seed in range(3):
        a1=float(amap[(ds,seed,"C1")]["mrr"]);ac=float(amap[(ds,seed,c)]["mrr"])
        r1=float(rmap[(ds,seed,"C1")]["mrr"]);rc=float(rmap[(ds,seed,c)]["mrr"])
        row={"dataset":ds,"seed":seed,"contrast":"C1-"+c,"five_epoch_delta_mrr":a1-ac,"twenty_epoch_delta_mrr":r1-rc,"five_epoch_C1_mrr":a1,"twenty_epoch_C1_mrr":r1}
        o=oldmap[(ds,seed,"C1-"+c)]
        for k in ("five_epoch_delta_mrr","twenty_epoch_delta_mrr"):
            assert abs(float(o[k])-row[k])<1e-12,(ds,seed,c,k)
        out.append(row)
    backup(budgetc);write_csv(budgetc,out,list(out[0]))
    note={"state":"INPUTS_RECONCILED_REPORTS_PENDING","cause":"contrast-label formatter duplicated C prefix (C1-CC2); the raw run metrics were complete and correct","phase_a_runs":81,"phase_b_runs":90,"robustness_runs":45,"phase_b_rows_validated_against_arm_metrics":15,"robustness_contrasts_validated_against_per_arm_metrics":36,"label_changes_only":True,"models_retrained":False,"test_accessed":False,"runner_sha256":hashlib.sha256(RUNNER.read_bytes()).hexdigest()}
    atomic_json(OUT/"10_AUDIT/POSTPROCESS_RECONCILIATION.json",note)
    spec=importlib.util.spec_from_file_location("v34a_frozen_runner",str(RUNNER));mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    mod.final_reports()
    status=json.loads((OUT/"status.json").read_text())
    assert status["state"]=="COMPLETE" and status["completed_runs"]==216,status
    note["state"]="COMPLETE";note["reports_regenerated_from_reconciled_metrics"]=True;note["final_status"]=status
    atomic_json(OUT/"10_AUDIT/POSTPROCESS_RECONCILIATION.json",note)
    print(json.dumps({"status":status,"phase_b_contrasts":len(stats["contrasts"]),"phase_a_runs":81,"phase_b_runs":90,"robustness_runs":45,"reconciliation":note},indent=2))
if __name__=="__main__": main()

