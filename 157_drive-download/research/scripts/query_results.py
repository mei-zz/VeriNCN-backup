"""Inspect validation results and provenance for completed JSC v3 fits."""
import argparse
import csv
import json
from pathlib import Path
from statistics import mean, stdev


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def read_lines(path):
    return [json.loads(line) for line in path.read_text(encoding="utf8").splitlines()]


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,default=Path("research/runs"))
    p.add_argument("--v2",type=Path,default=Path("/home/collaborator/jsc_ncn_v2/runs/formal_40_v1"))
    p.add_argument("--dataset")
    p.add_argument("--seed",type=int)
    p.add_argument("--run-id")
    p.add_argument("--compare",nargs="+")
    p.add_argument("--metric",default="Hits@100")
    p.add_argument("--group")
    p.add_argument("--show-improved-and-regressed",action="store_true")
    p.add_argument("--show-marginal-calibration",action="store_true")
    p.add_argument("--show-dependency-vs-shuffle",action="store_true")
    p.add_argument("--show-schedule",action="store_true")
    a=p.parse_args()
    name=a.metric.lower().replace("@","")
    base={}
    for path in sorted(a.v2.glob("*/summary.json")):
        ds,variant,seed=path.parent.name.split("_")
        if variant in {"B0","B6","B4","B8","B2"}:
            base[ds,variant,int(seed[1:])]=load(path)
    paths=sorted(a.root.glob("*/*/config_resolved.yaml"))
    groups={}
    for cfg_path in paths:
        run=cfg_path.parent
        cfg=load(cfg_path)
        ds,seed=cfg["dataset"],cfg["seed"]
        variant=run.name[len(ds)+1:run.name.rfind("_s")]
        if a.dataset and a.dataset.lower()!=ds.lower():continue
        if a.seed is not None and a.seed!=seed:continue
        if a.run_id and a.run_id not in (run.name,str(run)):continue
        if a.compare and variant not in a.compare:continue
        if not (run/"summary.json").exists():
            events=[e for e in read_lines(run.parent/"registry.jsonl") if e["run_id"]==run.name]
            print(run,events[-1]["status"] if events else "incomplete")
            continue
        summary=load(run/"summary.json")
        b0=base.get((ds,"B0",seed),{"val":cfg["baseline_val"]})
        val=summary["val"][name]
        delta=val-b0["val"][name]
        last=read_lines(run/"val.jsonl")[-1][name]
        groups.setdefault((run.parent.name,ds,variant),[]).append(delta)
        print(f"{run.parent.name}/{run.name} {name} {100*val:.4f}% ΔB0 {100*delta:+.4f}pp "
              f"last {100*last:.4f}% best {summary['best_epoch']}/{summary['last_epoch']} "
              f"train {summary['train_seconds']:.2f}s peak {summary['peak_allocated_mib']:.1f}MiB "
              f"validation throughput {summary['val_edges_per_second']:.0f} edges/s")
        for flag,file in ((a.show_marginal_calibration,"calibration.json"),(a.show_schedule,"train_schedule_events.jsonl"),
                          (a.show_dependency_vs_shuffle,"heldout_pair_nll.jsonl")):
            if flag and (run/file).exists():
                print((run/file).read_text(encoding="utf8"))
        if a.group and (run/"group_metrics.csv").exists():
            for row in csv.DictReader((run/"group_metrics.csv").open()):
                if row["group"]==a.group:print(row)
        if a.show_improved_and_regressed:
            import pyarrow.parquet as pq
            edges=pq.read_table(run/"per_edge_val.parquet").to_pylist()
            cn0=a.group=="cn0"
            cnpos=a.group=="cn_pos"
            rows=[r for r in edges if r["label"] and (not cn0 or r["cn"]==0)
                  and (not cnpos or r["cn"]>0) and r["hit"]!=r["base_hit"]]
            for label,sign in (("improved",True),("regressed",False)):
                subset=[r for r in rows if r["hit"]==sign]
                print(label,len(subset),[(r["u"],r["v"],round(r["base_logit"],4),round(r["logit"],4)) for r in subset[:10]])
    if a.compare:
        for (ds,key,seed),d in base.items():
            if key not in a.compare or (a.dataset and a.dataset.lower()!=ds.lower()) or (a.seed is not None and seed!=a.seed):
                continue
            print(f"V2/{ds}_{key}_s{seed} {name} {100*d['val'][name]:.4f}% "
                  f"best epoch {d['best_epoch']} train {d['train_seconds']:.2f}s")
    for (batch,ds,variant),diffs in groups.items():
        if len(diffs)>1:
            print(f"{batch}/{ds}/{variant} paired n={len(diffs)} mean Δ={100*mean(diffs):+.4f}pp "
                  f"SD={100*stdev(diffs):.4f}pp")


if __name__=="__main__":
    main()

