"""Resumable validation-only matrix. Already completed fits are reused."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def main():
    p=argparse.ArgumentParser()
    p.add_argument("stage", choices=("pilot","formal","lr","screen"))
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--dataset",choices=("Cora","Pubmed"))
    p.add_argument("--workers",type=int,choices=(1,2),default=1)
    p.add_argument("--selected-formal",nargs="+")
    a=p.parse_args()
    if a.stage=="formal" and not a.selected_formal:
        print("Formal training is deferred until quick-screen evidence selects arms.",flush=True)
        return
    a.out.mkdir(parents=True,exist_ok=True)
    variants={
        "v3": ("graph","joint",.05,"bridge",False),
        "frozen": ("graph","frozen",.05,"bridge",False),
        "staged": ("graph","staged",.05,"bridge",False),
        "mlp": ("mlp","joint",0.,"bridge",False),
        "independent": ("independent","joint",0.,"bridge",False),
        "nodep": ("nodep","joint",0.,"bridge",False),
        "shuffle": ("shuffle","joint",.05,"bridge",False),
        "noaux": ("graph","joint",0.,"bridge",False),
        "raw": ("graph","joint",.05,"raw",False),
        "noroute": ("graph","joint",.05,"bridge",True),
        "rank2": ("rank2","joint",.05,"bridge",False),
        "NCNC_continue": ("off","joint",0.,"raw",False),
        "LR25": ("off","lr25",0.,"raw",False),
    }
    if a.stage=="pilot":
        cases=[("Cora",0,key,2) for key in variants if key!="LR25"]
        cases=[cases[0],("Pubmed",0,"v3",2),*cases[1:]]
    elif a.stage=="screen":
        keys=("NCNC_continue","frozen","v3","noaux","nodep","independent","mlp",
              "shuffle","rank2","raw","noroute","staged")
        cases=[("Pubmed",0,key,2) for key in keys]
        cases += [("Pubmed",1,key,2) for key in ("NCNC_continue","v3","noaux","nodep","independent","mlp")]
        cases += [("Cora",1,key,2) for key in ("NCNC_continue","v3","nodep","independent")]
    elif a.stage=="formal":
        invalid=set(a.selected_formal)-set(variants)
        if invalid:
            p.error(f"Unknown selected arms: {sorted(invalid)}")
        cases=[(ds,seed,key,4) for seed in (0,1,2) for ds in ("Cora","Pubmed")
               for key in a.selected_formal]
    else:
        cases=[(ds,0,"LR25",40) for ds in ("Cora","Pubmed")]
    if a.dataset:
        cases=[c for c in cases if c[0]==a.dataset]
    env=dict(os.environ,OMP_NUM_THREADS="2",MKL_NUM_THREADS="2",PYTHONDONTWRITEBYTECODE="1")
    def event(status, run, **kw):
        row=dict(at=time.strftime('%Y-%m-%dT%H:%M:%S%z'),status=status,run_id=run.name,**kw)
        with (a.out/"registry.jsonl").open("a",encoding="utf8") as f:
            f.write(json.dumps(row)+"\n")
        print(status,run.name,flush=True)
    for ds,seed,key,epochs in cases:
        run=a.out/f"{ds}_{key}_s{seed}"
        if not (run/"summary.json").exists():
            event("queued",run)
    def execute(case):
        ds,seed,key,epochs=case
        run=a.out/f"{ds}_{key}_s{seed}"
        if (run/"summary.json").exists():
            return
        v,m,aux,retr,off=variants[key]
        cmd=[sys.executable,"-u","run_v3.py","--dataset",ds,"--seed",str(seed),"--run",str(run),
             "--variant",v,"--mode",m,"--epochs",str(epochs),"--aux",str(aux),"--retrieval",retr]
        if off:
            cmd.append("--no-route")
        if run.exists():
            if not (run/"last.ckpt").exists():
                event("failed",run,reason="no committed checkpoint; preserve run and inspect")
                return
            cmd.append("--resume")
        event("running",run,argv=cmd)
        with (a.out/(run.name+".stdout.log")).open("ab") as log:
            child=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,env=env)
        if child.returncode!=0 or not (run/"summary.json").is_file():
            event("failed",run,code=child.returncode)
            return
        event("complete",run)
    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        list(pool.map(execute,cases))
    print("Queue ended. Consult registry for failed or completed fits.",flush=True)


if __name__=="__main__":
    main()

