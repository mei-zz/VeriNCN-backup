import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','2')
os.environ.setdefault('OMP_NUM_THREADS','2')
import csv
import itertools
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
DS=('cora','pubmed','citeseer')
ARMS=('COUNT_NEW_FUSION',)


def write(path,obj):
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(obj,indent=2),encoding='utf8');os.replace(tmp,path)


def result_path(ds,seed,arm):return HERE/'results'/ds/('seed_'+str(seed))/arm/'result.json'


def done(ds,seed,arm):
    p=result_path(ds,seed,arm)
    return p.is_file() and json.loads(p.read_text()).get('state')=='COMPLETE'


def main():
    for p in ('logs','reports','cache','results'):(HERE/p).mkdir(exist_ok=True)
    prep=[]
    for ds in DS:
        log=open(HERE/'logs'/('prepare_'+ds+'.log'),'a')
        p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'prepare','--dataset',ds],stdout=log,stderr=subprocess.STDOUT)
        prep.append((p,ds,log))
    write(HERE/'STATUS.json',dict(state='PREPARING_TRAIN_FEATURES',active=[dict(dataset=ds,pid=p.pid) for p,ds,_ in prep],test_opened=False))
    try:
        for p,ds,log in prep:
            code=p.wait();log.close()
            if code:raise RuntimeError('PREPARE_FAILED '+ds+'; see its log')
    except Exception:
        for p,ds,log in prep:
            if p.poll() is None:p.terminate()
        raise
    feature_bytes=sum(p.stat().st_size for p in (HERE/'cache').glob('*/*.npz'))
    write(HERE/'reports/CACHE_BUDGET.json',dict(cache_bytes=feature_bytes,free_bytes=shutil.disk_usage(HERE).free,reserve_bytes=2*2**30))
    assert shutil.disk_usage(HERE).free>2*2**30+60*2**20,'INSUFFICIENT_POST_CACHE_SPACE; preserve2GiB; no old files deleted'
    jobs=[(ds,seed,arm) for seed in range(3) for arm in ARMS for ds in DS if not done(ds,seed,arm)]
    active=[]
    try:
        while jobs or active:
            while jobs and len(active)<4:
                gpu=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip().splitlines()[0])
                if gpu<4096:
                    if not active:raise RuntimeError('GPU_MEMORY_ADMISSION_FAILED')
                    break
                if shutil.disk_usage(HERE).free<2*2**30+50*2**20:
                    raise RuntimeError('DISK_RESERVE: stop admission; backup current experiment before continuation')
                ds,seed,arm=jobs.pop(0)
                log=open(HERE/'logs'/('%s_%d_%s.log'%(ds,seed,arm)),'a')
                p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'run','--dataset',ds,'--seed',str(seed),'--arm',arm],stdout=log,stderr=subprocess.STDOUT)
                active.append((p,ds,seed,arm,log))
            for item in tuple(active):
                p,ds,seed,arm,log=item
                code=p.poll()
                if code is not None:
                    log.close();active.remove(item)
                    if code or not done(ds,seed,arm):raise RuntimeError('WORKER_FAILED %s/%d/%s exit%d'%(ds,seed,arm,code))
            write(HERE/'STATUS.json',dict(state='RUNNING',completed=sum(done(d,s,a) for d in DS for s in range(3) for a in ARMS),total=9,pending=len(jobs),
                active=[dict(pid=p.pid,dataset=d,seed=s,arm=a) for p,d,s,a,_ in active],test_opened=False))
            if active or jobs:time.sleep(4)
    except Exception:
        for p,_,_,_,_ in active:p.terminate()
        for p,_,_,_,log in active:
            p.wait(timeout=30);log.close()
        raise
    summary()
    write(HERE/'STATUS.json',dict(state='COMPLETE',completed=9,total=9,test_opened=False,next_step='REVIEW_END_TO_END_RESULTS'))


def summary():
    rows=[];comparisons=[];records={}
    for ds in DS:
        records[ds]={}
        for seed in range(3):
            rr={'COUNT_NEW_FUSION':json.loads(result_path(ds,seed,'COUNT_NEW_FUSION').read_text())}
            for arm,folder,oldarm in [('FULL_L1','L2_JOINT_OPTIMIZATION_20261019','CONTRAST_JOINT'),('NO_R','L2_COMPONENT_ABLATION_20261019','NO_R')]:
                rr[arm]=json.loads((ROOT/folder/'results'/ds/('seed_'+str(seed))/oldarm/'result.json').read_text())
            records[ds][seed]=rr
            for arm,record in rr.items():
                for epoch,field in [(5,'validation_epoch5'),(20,'validation')]:
                    rows.append(dict(dataset=ds,seed=seed,arm=arm,epoch=epoch,**record[field]))
        for epoch,field in [(5,'validation_epoch5'),(20,'validation')]:
            for a,b in [('FULL_L1','COUNT_NEW_FUSION'),('COUNT_NEW_FUSION','NO_R'),('FULL_L1','NO_R')]:
                delta={m:[records[ds][seed][a][field][m]-records[ds][seed][b][field][m] for seed in range(3)] for m in ['mrr','ce','hits10','hits20','auc','ap']}
                comparisons.append(dict(dataset=ds,epoch=epoch,A=a,B=b,mean={m:float(np.mean(v)) for m,v in delta.items()},mrr_per_seed=delta['mrr'],mrr_wins=int((np.array(delta['mrr'])>0).sum()),n=3))
    with (HERE/'reports/ALL_PER_SEED.csv').open('w',newline='') as handle:
        w=csv.DictWriter(handle,fieldnames=['dataset','seed','arm','epoch','mrr','ce','hits10','hits20','auc','ap'],extrasaction='ignore');w.writeheader();w.writerows(rows)
    write(HERE/'reports/RESULTS.json',dict(state='COMPLETE',records=records,comparisons=comparisons,test_opened=False))
    lines=['# Existing count replacement in retained L2+L3 host','',
      'Only9new20epoch COUNT fits. Full and NO_R references reused. Same split, no test, no new architecture family.','',
      '|Dataset|Epoch|A|B|MRR A-B|Wins|','|---|---:|---|---|---:|---:|']
    for x in comparisons:lines.append('|%s|%d|%s|%s|%+.6f|%d/3|'%(x['dataset'],x['epoch'],x['A'],x['B'],x['mean']['mrr'],x['mrr_wins']))
    lines+=['','Retain any useful dataset/metric-specific token gain. If count matches or wins, retain R as a representation/component and stop token-rescue variants. No automatic extra training, test or manuscript rewrite.']
    (HERE/'reports/FINAL_REPORT.md').write_text('\n'.join(lines),encoding='utf8')


if __name__=='__main__':
    try:main()
    except Exception as exc:
        write(HERE/'STATUS.json',dict(state='FAILED',error=str(exc),test_opened=False));raise
