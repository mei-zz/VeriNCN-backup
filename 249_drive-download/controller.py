import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','2')
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
import numpy as np
from runner import require_auth,verify

HERE=Path(__file__).resolve().parent


def write(path,obj):
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(obj,indent=2),encoding='utf8');os.replace(tmp,path)


def dest(j):return HERE/'results'/j['dataset']/j['id']/'result.json'


def main():
    verify();require_auth()
    jobs=json.loads((HERE/'CHECKPOINT_MANIFEST.json').read_text())['jobs'];assert len(jobs)==48
    for ds in ('cora','pubmed','citeseer'):
        write(HERE/'STATUS.json',dict(state='PREPARING_FROZEN_TEST_FEATURES',dataset=ds,planned=48,test_opened=True))
        with (HERE/'logs'/('prepare_'+ds+'.log')).open('a') as log:
            subprocess.run([sys.executable,'-u',str(HERE/'runner.py'),'prepare','--dataset',ds],stdout=log,stderr=subprocess.STDOUT,check=True)
    queue=[j for j in jobs if not dest(j).exists()];active=[]
    try:
        while queue or active:
            while queue and len(active)<4:
                free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip().splitlines()[0])
                if free<3200:
                    if not active:raise RuntimeError('Insufficient GPU memory')
                    break
                assert shutil.disk_usage(HERE).free>2*2**30+5*2**20,'Disk reserve'
                j=queue.pop(0);log=open(HERE/'logs'/(j['id']+'.log'),'a')
                p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'score','--mode','test','--job',j['id']],stdout=log,stderr=subprocess.STDOUT)
                active.append((p,j,log))
            for item in tuple(active):
                p,j,log=item;code=p.poll()
                if code is not None:
                    log.close();active.remove(item)
                    if code or not dest(j).exists():raise RuntimeError('Scoring failed '+j['id'])
            write(HERE/'STATUS.json',dict(state='SCORING',planned=48,completed=sum(dest(j).exists() for j in jobs),
                active=[dict(pid=p.pid,job=j['id']) for p,j,_ in active],test_opened=True,no_tuning=True))
            if active or queue:time.sleep(3)
    except Exception:
        for p,_,_ in active:p.terminate()
        for p,_,log in active:p.wait(timeout=30);log.close()
        raise
    records=[json.loads(dest(j).read_text()) for j in jobs]
    with (HERE/'reports/ALL_PER_SEED_TEST.csv').open('w',newline='') as handle:
        names=['method','dataset','seed','epoch','mrr','ce','hits10','hits20','auc','ap','checkpoint_sha256']
        w=csv.DictWriter(handle,fieldnames=names)
        w.writeheader()
        for r in records:w.writerow({**{k:r[k] for k in ['method','dataset','seed','epoch','checkpoint_sha256']},**r['metrics']})
    summary=[]
    for ds in ('cora','pubmed','citeseer'):
        for method,epoch,n in [('MAIN',20,10),('ELPH',20,3),('ELPH',100,3)]:
            subset=[r for r in records if r['dataset']==ds and r['method']==method and r['epoch']==epoch];assert len(subset)==n
            summary.append(dict(dataset=ds,method=method,epoch=epoch,n=n,metrics={m:dict(mean=float(np.mean([r['metrics'][m] for r in subset])),sd=float(np.std([r['metrics'][m] for r in subset],ddof=1))) for m in ['mrr','ce','hits10','hits20','auc','ap']}))
    paired=[]
    for ds in ('cora','pubmed','citeseer'):
        for epoch in (20,100):
            delta=[]
            for seed in range(3):
                a=next(r for r in records if r['method']=='MAIN' and r['dataset']==ds and r['seed']==seed)
                b=next(r for r in records if r['method']=='ELPH' and r['dataset']==ds and r['seed']==seed and r['epoch']==epoch)
                delta.append(a['metrics']['mrr']-b['metrics']['mrr'])
            paired.append(dict(dataset=ds,main_epoch=20,elph_epoch=epoch,n=3,mean_mrr_delta=float(np.mean(delta)),per_seed=delta,wins=sum(d>0 for d in delta)))
    write(HERE/'reports/RESULTS.json',dict(state='COMPLETE',records=records,summary=summary,paired=paired,test_reuse=True,test_used_for_tuning=False))
    write(HERE/'STATUS.json',dict(state='COMPLETE',planned=48,completed=48,test_opened=True,next_step='RESULTS_TABLES_AND_FIGURES'))


if __name__=='__main__':
    try:main()
    except Exception as exc:
        # This file itself never grants authorization.
        write(HERE/'STATUS.json',dict(state='FAILED',error=str(exc),test_opened=(HERE/'AUTHORIZATION.json').exists()));raise
