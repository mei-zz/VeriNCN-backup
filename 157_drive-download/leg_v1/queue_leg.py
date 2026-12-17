"""Fixed two-epoch leg-refinement matrix on existing paired B0 splits."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import json
import os
import subprocess
import sys
import time


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--workers",type=int,choices=(1,2),default=2)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    arms={"anchored":("leg_graph",False), "shuffled":("leg_shuffle",False),
          "independent":("leg_independent",False), "no_feedback":("leg_graph",True)}
    cases=[(ds,seed,arm) for arm in arms for ds,seed in (("Cora",1),("Pubmed",0))]
    def record(status,name,**kw):
        event=dict(at=time.strftime("%Y-%m-%dT%H:%M:%S%z"),run_id=name,status=status,**kw)
        with (a.out/"registry.jsonl").open("a",encoding="utf8") as file:
            file.write(json.dumps(event)+"\n")
        print(status,name,flush=True)
    def name(case):
        ds,seed,arm=case
        return f"{ds}_{arm}_s{seed}"
    for case in cases:
        if not (a.out/name(case)/"summary.json").exists():
            record("queued",name(case))
    def fit(case):
        ds,seed,arm=case
        tag=name(case)
        run=a.out/tag
        if (run/"summary.json").exists():
            return
        variant,no_feedback=arms[arm]
        cmd=[sys.executable,"-u","run_v3.py","--dataset",ds,"--seed",str(seed),"--variant",variant,
             "--mode","joint","--epochs","2","--aux","0.05","--run",str(run)]
        if no_feedback:
            cmd.append("--no-route")
        if run.exists():
            if not (run/"last.ckpt").exists():
                record("failed",tag,reason="no checkpoint; preserve artifacts for inspection")
                return
            cmd.append("--resume")
        record("running",tag,argv=cmd)
        with (a.out/(tag+".stdout.log")).open("ab") as f:
            status=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,
                                  env=dict(os.environ,OMP_NUM_THREADS="2",MKL_NUM_THREADS="2")).returncode
        if status==0 and (run/"summary.json").exists():
            record("complete",tag)
        else:
            record("failed",tag,exit_code=status)
    with ThreadPoolExecutor(max_workers=a.workers) as executor:
        list(executor.map(fit,cases))
    print("queue ended",flush=True)


if __name__=="__main__":
    main()

