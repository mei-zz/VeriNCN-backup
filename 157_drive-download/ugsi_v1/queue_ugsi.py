"""Run the bounded UGSI validation matrix after the old validation queue drains."""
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
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--workers",type=int,choices=(1,2),default=2)
    a=p.parse_args()
    old=Path("/home/collaborator/jsc_ncn_v2/runs/formal_40_v1")
    assert (old/"COMPLETE").is_file() and len(list(old.glob("*/summary.json")))==60
    assert not (old/"test_lock.json").exists() and not list(old.glob("*/test_once.json"))
    a.out.mkdir(parents=True,exist_ok=True)
    base=[("Cora",1),("Pubmed",0)]
    arms=("lite","rel","ncnc","mlp","b2","b3","concat","no_u","shuffle","drop_lh",
          "p_rank","rel_no_u","rel_shuffle")
    env=dict(os.environ,OMP_NUM_THREADS="2",MKL_NUM_THREADS="2")
    def record(status,name,**extra):
        row=dict(at=time.strftime("%Y-%m-%dT%H:%M:%S%z"),run_id=name,status=status,**extra)
        with (a.out/"registry.jsonl").open("a",encoding="utf8") as f:f.write(json.dumps(row)+"\n")
        print(status,name,flush=True)
    def launch(args,log):
        with log.open("ab") as f:
            return subprocess.run([sys.executable,"-u","run_ugsi.py",*args],stdout=f,
                                  stderr=subprocess.STDOUT,env=env).returncode
    def prepare(item):
        ds,seed=item
        name=f"{ds}_s{seed}"
        cache=a.out/(name+".pt")
        if not cache.exists():
            record("preparing",name)
            code=launch(["prepare","--dataset",ds,"--seed",str(seed),"--cache",str(cache),
                         "--k","12","--epochs","2"],a.out/(name+".prepare.log"))
            if code or not cache.exists():
                record("prepare_failed",name,exit_code=code)
                return None
        record("prepared",name)
        return cache
    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        caches=dict(zip(base,pool.map(prepare,base)))
    cases=[(ds,seed,arm) for arm in arms for ds,seed in base if caches[ds,seed] is not None]
    for ds,seed,arm in cases:
        run=a.out/f"{ds}_{arm}_s{seed}"
        if not (run/"summary.json").exists():record("queued",run.name)
    def fit(case):
        ds,seed,arm=case
        run=a.out/f"{ds}_{arm}_s{seed}"
        if (run/"summary.json").exists():return
        cmd=["fit","--cache",str(caches[ds,seed]),"--run",str(run),"--arm",arm]
        if run.exists():
            if not (run/"last.ckpt").exists():
                record("failed",run.name,reason="no last checkpoint")
                return
            cmd.append("--resume")
        record("running",run.name,argv=cmd)
        code=launch(cmd,a.out/(run.name+".stdout.log"))
        record("complete" if code==0 and (run/"summary.json").exists() else "failed",run.name,exit_code=code)
    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        list(pool.map(fit,cases))
    print("queue ended",flush=True)


if __name__=="__main__":
    main()

