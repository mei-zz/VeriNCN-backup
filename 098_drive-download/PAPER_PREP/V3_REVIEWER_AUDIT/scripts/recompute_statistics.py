import csv, hashlib, itertools, json, math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "PAPER_PREP" / "V3_REVIEWER_AUDIT" / "STATISTICAL_REVIEW.json"
TASK = ROOT / "result" / "PAPER_FINAL_EXPERIMENTS"
V3 = ROOT / "PAPER_PREP" / "SUBMISSION_DRAFT_V3"
DATASETS = ("cora", "pubmed", "citeseer")
METHODS = ("M0", "M1", "M2", "M3")
CONTRASTS = (("M1","M0"), ("M2","M0"), ("M3","M0"), ("M3","M2"))
METRICS = ("mrr", "ce", "hits10", "hits20", "auc", "ap")
LOWER_IS_BETTER = {"ce"}

def rows(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def fval(x):
    return float(x)

def mean_sd(x):
    a = np.asarray(x, dtype=np.float64)
    return float(a.mean()), float(a.std(ddof=1))

def signflip(diffs):
    d = np.asarray(diffs, dtype=np.float64)
    observed = abs(float(d.mean()))
    signs = np.asarray(list(itertools.product((-1.0, 1.0), repeat=len(d))), dtype=np.float64)
    permuted = np.abs((signs * d[None, :]).mean(axis=1))
    return float(np.mean(permuted >= observed - 1e-15))

def bootstrap(diffs, rng, reps=10000):
    d = np.asarray(diffs, dtype=np.float64)
    vals = np.empty(reps, dtype=np.float64)
    for i in range(reps):
        vals[i] = rng.choice(d, size=len(d), replace=True).mean()
    return float(np.quantile(vals, .025)), float(np.quantile(vals, .975))

def holm(pvals):
    order = np.argsort(pvals)
    out = np.ones(len(pvals), dtype=np.float64)
    running = 0.0
    for rank, ix in enumerate(order):
        running = max(running, min(1.0, (len(pvals)-rank)*float(pvals[ix])))
        out[ix] = running
    return out.tolist()

raw = rows(TASK / "03_MAIN_RESULTS" / "MAIN_TEST_PER_SEED.csv")
assert len(raw) == 120, f"expected 120 frozen rows, got {len(raw)}"
by = {}
for r in raw:
    key = (r["dataset"].lower(), r["method"], int(r["seed"]))
    assert key not in by, f"duplicate source row {key}"
    assert r["test_opened"].lower() == "true"
    assert r["test_used_for_model_selection"].lower() == "false"
    by[key] = r
assert all((ds,m,s) in by for ds in DATASETS for m in METHODS for s in range(10))

table3 = { (r["dataset"].lower(), r["method"]): r
    for r in rows(TASK / "11_TABLES" / "TABLE_3_MAIN_RESULTS.csv") }
assert len(table3) == 12
summary = {}
table3_checks = []
for ds in DATASETS:
    summary[ds] = {}
    for method in METHODS:
        vals = {metric:[fval(by[(ds,method,s)][metric]) for s in range(10)] for metric in METRICS}
        rec = {"n_seeds":10, "metrics":{}}
        for metric, x in vals.items():
            mn, sd = mean_sd(x)
            rec["metrics"][metric] = {"mean":mn, "sample_sd":sd}
            field = {"mrr":"MRR", "ce":"CE", "hits10":"HITS10", "hits20":"HITS20", "auc":"AUC", "ap":"AP"}[metric]
            src = table3[(ds,method)]
            table3_checks.append({
                "dataset":ds, "method":method, "metric":metric,
                "mean_abs_error":abs(mn-fval(src[field+"_mean"] if metric!="mrr" else src["MRR_mean"])),
                "sd_abs_error":abs(sd-fval(src["MRR_SD"] if metric=="mrr" else src[field+"_SD"]))
            })
        mrr = vals["mrr"]
        base = [fval(by[(ds,"M0",s)]["mrr"]) for s in range(10)]
        paired = [mrr[s]-base[s] for s in range(10)]
        rec["MRR_vs_M0"] = {"mean_delta":float(np.mean(paired)), "wins":int(sum(d>0 for d in paired)),
                              "per_seed_delta":paired}
        summary[ds][method] = rec

# Locked contrast family and exact reproduction of the predeclared RNG stream.
rng = np.random.default_rng(20261007)
contrast_source = {(r["dataset"].lower(),r["contrast"]):r
                   for r in rows(TASK / "03_MAIN_RESULTS" / "CONFIRMATORY_MRR_CONTRASTS.csv")}
assert len(contrast_source) == 12
pending, inferential, descriptive = [], [], []
for ds in DATASETS:
    for left,right in CONTRASTS:
        arrays = {}
        for metric in METRICS:
            a = [fval(by[(ds,left,s)][metric]) for s in range(10)]
            b = [fval(by[(ds,right,s)][metric]) for s in range(10)]
            d = [x-y for x,y in zip(a,b)]
            favored_wins = sum((v<0 if metric in LOWER_IS_BETTER else v>0) for v in d)
            arrays[metric] = {"mean_delta":float(np.mean(d)),
                              "sample_sd_delta":float(np.std(d,ddof=1)),
                              "median_delta":float(np.median(d)),
                              "wins_favoring_left":int(favored_wins),
                              "raw_per_seed_delta":d}
        descriptive.append({"dataset":ds,"contrast":f"{left}-{right}","metrics":arrays})
        d = arrays["mrr"]["raw_per_seed_delta"]
        p = signflip(d)
        ci = bootstrap(d,rng,10000)
        src = contrast_source[(ds,f"{left}-{right}")]
        inferential.append({"dataset":ds,"contrast":f"{left}-{right}","metric":"MRR",
                            "mean_delta":float(np.mean(d)),"sample_sd_delta":float(np.std(d,ddof=1)),
                            "median_delta":float(np.median(d)),"wins":int(sum(v>0 for v in d)),
                            "n_seeds":10,"exact_two_sided_signflip_p":p,
                            "bootstrap95_percentile_ci":[ci[0],ci[1]],
                            "per_seed_delta":d,
                            "source_agreement":{
                                "mean_delta":abs(float(np.mean(d))-fval(src["mean_delta"]))<1e-12,
                                "sample_sd_delta":abs(float(np.std(d,ddof=1))-fval(src["sd_delta"]))<1e-12,
                                "wins":int(sum(v>0 for v in d))==int(src["wins"]),
                                "exact_p":abs(p-fval(src["exact_signflip_p"]))<1e-15,
                                "bootstrap_ci":[abs(ci[i]-fval(src[f"bootstrap95_{'low' if i==0 else 'high'}"]))<1e-12 for i in range(2)]
                            }})
        pending.append(p)
adj = holm(pending)
for rec,q in zip(inferential,adj):
    rec["holm_adjusted_p_12_contrasts"] = q
    src = contrast_source[(rec["dataset"],rec["contrast"])]
    rec["source_agreement"]["holm_adjusted_p"] = abs(q-fval(src["holm_p_12_contrasts"]))<1e-15

# Compare all 12 compact manuscript table rows to the full-precision frozen source table.
v3_table = { (r["dataset"].lower(),r["method"]):r
             for r in rows(V3/"tables"/"table3_main_results.csv") }
assert len(v3_table)==12
v3_table_checks=[]
for key, src in table3.items():
    v3=v3_table[key]
    fields=("MRR_mean","MRR_SD","MRR_median","MRR_paired_delta_vs_M0","CE_mean","HITS10_mean","HITS20_mean","AUC_mean","AP_mean")
    errors={}
    for field in fields:
        errors[field]=abs(fval(src[field])-fval(v3[field]))
    # Per-seed source arrays are intentionally rounded to 8 decimals in V3.
    errors["MRR_per_seed_rounded_match"] = all(
        x == y for x,y in zip(src["MRR_per_seed"].split(";"),v3["MRR_per_seed"].split(";")))
    v3_table_checks.append({"dataset":key[0],"method":key[1],"numeric_abs_errors":errors})

# Validate every table-source hash recorded by V3 provenance.
prov_path=V3/"tables"/"PROVENANCE.md"
prov=[]
for line in prov_path.read_text(encoding="utf-8").splitlines():
    if not line.startswith("| ") or "SHA-256" in line or "---" in line: continue
    cells=[x.strip() for x in line.strip().strip("|").split("|")]
    if len(cells)<3: continue
    output, source, expected = cells[:3]
    if not output.endswith(".csv"): continue
    actual_path=ROOT/source
    actual=hashlib.sha256(actual_path.read_bytes()).hexdigest() if actual_path.is_file() else None
    local=V3/"tables"/output
    local_hash=hashlib.sha256(local.read_bytes()).hexdigest() if local.is_file() else None
    prov.append({"output":output,"frozen_source":source,"expected_source_sha256":expected,
                 "actual_source_sha256":actual,"source_hash_matches":actual==expected,
                 "v3_table_exists":local.is_file(),"v3_matches_source_bytes":local_hash==actual})

numeric_ok = (
    all(max(v["mean_abs_error"],v["sd_abs_error"])<1e-10 for v in table3_checks)
    and all(all(v["numeric_abs_errors"][f]<1e-12 for f in (
        "MRR_mean","MRR_SD","MRR_median","MRR_paired_delta_vs_M0","CE_mean","HITS10_mean","HITS20_mean","AUC_mean","AP_mean"))
        and v["numeric_abs_errors"]["MRR_per_seed_rounded_match"] for v in v3_table_checks)
    and all(all(v["source_agreement"].values()) for v in inferential)
    and all(v["source_hash_matches"] and v["v3_matches_source_bytes"] for v in prov)
)

result = {
 "audit_type":"read-only recomputation from already-stored final test metric CSVs; no model forward pass or test reevaluation",
 "workspace":"DCDLP-main",
 "source_files":[
   "result/PAPER_FINAL_EXPERIMENTS/03_MAIN_RESULTS/MAIN_TEST_PER_SEED.csv",
   "result/PAPER_FINAL_EXPERIMENTS/03_MAIN_RESULTS/CONFIRMATORY_MRR_CONTRASTS.csv",
   "result/PAPER_FINAL_EXPERIMENTS/11_TABLES/TABLE_3_MAIN_RESULTS.csv",
   "PAPER_PREP/SUBMISSION_DRAFT_V3/tables/PROVENANCE.md"
 ],
 "protocol":{
   "locked_family":"4 contrasts x 3 datasets = 12 MRR tests",
   "contrasts":[f"{a}-{b}" for a,b in CONTRASTS],
   "datasets":list(DATASETS),"paired_units":"seed 0..9 within dataset",
   "test":"exact two-sided sign-flip permutation; all 2^10 assignments",
   "holm_family_size":12,"bootstrap_replicates":10000,"bootstrap_rng_seed":20261007,
   "secondary_metrics":"CE, Hits@10, Hits@20, AUC, AP descriptive only"
 },
 "main_method_summaries":summary,
 "paired_contrasts_all_metrics":descriptive,
 "confirmatory_mrr":inferential,
 "checks":{
   "stored_rows":len(raw),"paired_vectors_complete":True,
   "final_test_rows_marked_opened":True,"test_used_for_model_selection":False,
   "table3_means_sd_match_source":all(max(v["mean_abs_error"],v["sd_abs_error"])<1e-10 for v in table3_checks),
   "v3_table3_matches_frozen_table3":all(
     all(v["numeric_abs_errors"][f]<1e-12 for f in ("MRR_mean","MRR_SD","MRR_median","MRR_paired_delta_vs_M0","CE_mean","HITS10_mean","HITS20_mean","AUC_mean","AP_mean"))
     and v["numeric_abs_errors"]["MRR_per_seed_rounded_match"] for v in v3_table_checks),
   "confirmatory_contrasts_match_frozen_report":all(all(v["source_agreement"].values()) for v in inferential),
   "v3_table_source_hashes_match_provenance":all(v["source_hash_matches"] and v["v3_matches_source_bytes"] for v in prov),
   "maximum_table3_mean_or_sd_abs_error":max(max(v["mean_abs_error"],v["sd_abs_error"]) for v in table3_checks),
   "maximum_v3_table3_numeric_abs_error":max(
      v["numeric_abs_errors"][f] for v in v3_table_checks for f in
      ("MRR_mean","MRR_SD","MRR_median","MRR_paired_delta_vs_M0","CE_mean","HITS10_mean","HITS20_mean","AUC_mean","AP_mean")),
   "status":"PASS" if numeric_ok else "ISSUES"
 },
 "v3_provenance_checks":prov,
 "table3_source_checks":table3_checks,
 "v3_table3_checks":v3_table_checks
}
OUT.write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
print(json.dumps(result["checks"],ensure_ascii=False))
