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
ARMS=('NO_R','NO_G','NO_P','NO_ADDITIVE_L3')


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
    assert shutil.disk_usage(HERE).free>2*2**30+170*2**20,'INSUFFICIENT_POST_CACHE_SPACE; preserve2GiB; no old files deleted'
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
            write(HERE/'STATUS.json',dict(state='RUNNING',completed=sum(done(d,s,a) for d in DS for s in range(3) for a in ARMS),total=36,pending=len(jobs),
                active=[dict(pid=p.pid,dataset=d,seed=s,arm=a) for p,d,s,a,_ in active],test_opened=False))
            if active or jobs:time.sleep(4)
    except Exception:
        for p,_,_,_,_ in active:p.terminate()
        for p,_,_,_,log in active:
            p.wait(timeout=30);log.close()
        raise
    summary()
    write(HERE/'STATUS.json',dict(state='COMPLETE',completed=36,total=36,test_opened=False,next_step='REVIEW_END_TO_END_RESULTS'))


def summary():
    rows=[];contrasts=[];records={}
    for ds in DS:
        records[ds]={}
        for seed in range(3):
            arm_records={arm:json.loads(result_path(ds,seed,arm).read_text()) for arm in ARMS}
            full_path=ROOT/'L2_JOINT_OPTIMIZATION_20261019/results'/ds/('seed_'+str(seed))/'CONTRAST_JOINT/result.json'
            arm_records['FULL_L2']=json.loads(full_path.read_text())
            records[ds][seed]=arm_records
            for arm,record in arm_records.items():
                for epoch,field in [(5,'validation_epoch5'),(20,'validation')]:
                    rows.append(dict(dataset=ds,seed=seed,arm=arm,epoch=epoch,**record[field]))
        for epoch,field in [(5,'validation_epoch5'),(20,'validation')]:
            for arm in ARMS:
                delta={metric:[records[ds][seed]['FULL_L2'][field][metric]-records[ds][seed][arm][field][metric] for seed in range(3)] for metric in ['mrr','ce','hits10','hits20','auc','ap']}
                contrasts.append(dict(dataset=ds,epoch=epoch,ablation=arm,mean={m:float(np.mean(v)) for m,v in delta.items()},mrr_per_seed=delta['mrr'],mrr_wins=int((np.array(delta['mrr'])>0).sum()),n=3))
    with (HERE/'reports/ALL_PER_SEED.csv').open('w',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=['dataset','seed','arm','epoch','mrr','ce','hits10','hits20','auc','ap'],extrasaction='ignore');writer.writeheader();writer.writerows(rows)
    write(HERE/'reports/RESULTS.json',dict(state='COMPLETE',records=records,contrasts=contrasts,test_opened=False,primary_epoch=20))
    lines=['# Focused component ablations of retained L2','',
      'Full reference reused from experiment17 seeds0-2, all ablations trained20epochs from matched common initialization. No fresh split, no test. Removal changes capacity intentionally; no padding or parameter-sweep gate.','',
      '|Dataset|Epoch|FULL minus ablation|MRR delta|Wins|','|---|---:|---|---:|---:|']
    for x in contrasts:lines.append('|%s|%d|%s|%+.6f|%d/3|'%(x['dataset'],x['epoch'],x['ablation'],x['mean']['mrr'],x['mrr_wins']))
    lines+=['','Ablations test learned residual-channel and additive-head roles; source statistics remain router inputs. Negative deltas are retained. Useful gains in any relevant metric can support a scoped component claim; all-dataset/significance gates are not imposed. No automatic next experiment or test.']
    (HERE/'reports/FINAL_REPORT.md').write_text('\n'.join(lines),encoding='utf8')


if __name__=='__main__':
    try:main()
    except Exception as exc:
        write(HERE/'STATUS.json',dict(state='FAILED',error=str(exc),test_opened=False));raise
