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

HERE=Path(__file__).resolve().parent
DS=('cora','pubmed','citeseer')


def write(path,obj):
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(obj,indent=2),encoding='utf8');os.replace(tmp,path)


def result_path(ds,seed):return HERE/'results'/ds/('seed_'+str(seed))/'ELPH/result.json'
def done(ds,seed):return result_path(ds,seed).is_file()


def main():
    for name in ('logs','reports','results'):(HERE/name).mkdir(exist_ok=True)
    write(HERE/'STATUS.json',dict(state='MODEL_AND_MASKING_PREFLIGHT',test_opened=False))
    with (HERE/'logs/sanity.log').open('a') as log:
        subprocess.run([sys.executable,'-u',str(HERE/'runner.py'),'sanity'],stdout=log,stderr=subprocess.STDOUT,check=True)
    sanity=json.loads((HERE/'reports/SANITY.json').read_text())
    free=shutil.disk_usage(HERE).free
    assert free>2*2**30+sanity['raw_weight_storage_upper_estimate']+10*2**20,'Insufficient disk for all fixed checkpoint pairs'
    peak=max(x['peak_allocated_mib'] for x in sanity['profiles'].values())
    workers=max(1,min(3,int(13000/max(peak*1.3,1))))
    admission=max(4096,int(peak*1.3))
    write(HERE/'reports/RESOURCE_PLAN.json',dict(workers=workers,per_worker_profile_peak_mib=peak,minimum_free_gpu_mib=admission,
        raw_weight_upper_estimate=sanity['raw_weight_storage_upper_estimate'],free_bytes=free,reserve_bytes=2*2**30))
    queue=[(ds,seed) for seed in range(3) for ds in DS if not done(ds,seed)]
    active=[]
    try:
        while queue or active:
            while queue and len(active)<workers:
                gpu=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip().splitlines()[0])
                if gpu<admission:
                    if not active:raise RuntimeError('Insufficient free GPU for profiled model')
                    break
                assert shutil.disk_usage(HERE).free>2*2**30+50*2**20,'Disk reserve: backup before further admission'
                ds,seed=queue.pop(0);log=open(HERE/'logs'/('%s_%d.log'%(ds,seed)),'a')
                p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'run','--dataset',ds,'--seed',str(seed)],stdout=log,stderr=subprocess.STDOUT)
                active.append((p,ds,seed,log))
            for item in tuple(active):
                p,ds,seed,log=item;code=p.poll()
                if code is not None:
                    log.close();active.remove(item)
                    if code or not done(ds,seed):raise RuntimeError('ELPH_WORKER_FAILED %s/%d exit%d'%(ds,seed,code))
            write(HERE/'STATUS.json',dict(state='RUNNING',total=9,epochs=100,completed=sum(done(d,s) for d in DS for s in range(3)),pending=len(queue),
                active=[dict(pid=p.pid,dataset=d,seed=s) for p,d,s,_ in active],test_opened=False))
            if active or queue:time.sleep(5)
    except Exception:
        for p,_,_,_ in active:p.terminate()
        for p,_,_,log in active:p.wait(timeout=30);log.close()
        raise
    summary()
    write(HERE/'STATUS.json',dict(state='COMPLETE',completed=9,epochs=100,test_opened=False,next_step='EXTERNAL_COMPARISON_REVIEW_AND_FIXED_TEST_PLAN'))


def summary():
    records=[];rows=[];means=[]
    for ds in DS:
        for seed in range(3):
            r=json.loads(result_path(ds,seed).read_text());assert r['state']=='COMPLETE';records.append(r)
            for ep in (5,20,100):rows.append(dict(dataset=ds,seed=seed,epoch=ep,**r['curve'][str(ep)]['validation']))
        for ep in (5,20,100):
            row=dict(dataset=ds,epoch=ep,n=3)
            for metric in ('mrr','ce','hits10','hits20','auc','ap'):
                values=[r[metric] for r in rows if r['dataset']==ds and r['epoch']==ep]
                row[metric+'_mean']=float(np.mean(values));row[metric+'_sd']=float(np.std(values,ddof=1))
            means.append(row)
    with (HERE/'reports/ALL_PER_SEED_VALIDATION.csv').open('w',newline='') as handle:
        w=csv.DictWriter(handle,fieldnames=['dataset','seed','epoch','mrr','ce','hits10','hits20','auc','ap']);w.writeheader();w.writerows(rows)
    write(HERE/'reports/RESULTS.json',dict(state='COMPLETE',records=records,means=means,test_opened=False))
    lines=['# Author ELPH — shared-protocol validation comparison','',
        'Official model/source and citation configurations; existing project split/candidates, batch-target deletion, fixed20/100checkpoints. Not a reproduction of original published-split scores. All three seeds/datasets retained. No test.','',
        '|Dataset|Epoch|MRR mean|SD|','|---|---:|---:|---:|']
    for r in means:lines.append('|%s|%d|%.6f|%.6f|'%(r['dataset'],r['epoch'],r['mrr_mean'],r['mrr_sd']))
    lines+=['','Report20as primary matched-epoch comparison and100as longer official-default-budget reference; both were declared before training. Same epochs are not equal compute. ELPH n3 cannot be presented as a paired n10comparison without corresponding subset; do not mix validation and test tables. All saved checkpoint pairs require separate bounded authorization before any future test scoring.']
    (HERE/'reports/FINAL_REPORT.md').write_text('\n'.join(lines),encoding='utf8')


if __name__=='__main__':
    try:main()
    except Exception as exc:
        write(HERE/'STATUS.json',dict(state='FAILED',error=str(exc),test_opened=False));raise
