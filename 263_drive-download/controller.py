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
ARMS=('RICH_JOINT','CONTRAST_JOINT','SUM_JOINT','SHUFFLE_JOINT')


def write(path,obj):
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(obj,indent=2),encoding='utf8');os.replace(tmp,path)


def result_path(ds,seed,arm):
    base=ROOT/'L2_JOINT_OPTIMIZATION_20261019' if seed<3 else HERE
    return base/'results'/ds/('seed_'+str(seed))/arm/'result.json'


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
    assert shutil.disk_usage(HERE).free>2*2**30+370*2**20,'INSUFFICIENT_POST_CACHE_SPACE; preserve2GiB; no old files deleted'
    jobs=[(ds,seed,arm) for seed in range(3,10) for arm in ARMS for ds in DS if not done(ds,seed,arm)]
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
            write(HERE/'STATUS.json',dict(state='RUNNING',completed=sum(done(d,s,a) for d in DS for s in range(3,10) for a in ARMS),total=84,pending=len(jobs),
                active=[dict(pid=p.pid,dataset=d,seed=s,arm=a) for p,d,s,a,_ in active],test_opened=False))
            if active or jobs:time.sleep(4)
    except Exception:
        for p,_,_,_,_ in active:p.terminate()
        for p,_,_,_,log in active:
            p.wait(timeout=30);log.close()
        raise
    summary()
    write(HERE/'STATUS.json',dict(state='COMPLETE',completed=84,total=84,test_opened=False,next_step='REVIEW_END_TO_END_RESULTS'))


def summary():
    rows=[];records={}
    for ds in DS:
        records[ds]={}
        for seed in range(10):
            rr={arm:json.loads(result_path(ds,seed,arm).read_text()) for arm in ARMS}
            hashes={r['parameter_audit']['initial_full_state_sha256'] for r in rr.values()}
            trace_equal=all(rr[arm]['trace']==rr['RICH_JOINT']['trace'] for arm in ARMS)
            assert len(hashes)==1,'UNPAIRED_INITIALIZATION'
            assert trace_equal,'UNPAIRED_RNG_OR_CANDIDATE_TRACE'
            ref=json.loads((ROOT/'BUDGET20_20261017/training'/ds/('seed_'+str(seed))/'D_CONTEXT/result.json').read_text())
            rr['ORIGINAL_FULL']=ref
            records[ds][seed]=rr
            for arm,r in rr.items():
                for epoch,field in [(5,'validation_epoch5'),(20,'validation')]:
                    rows.append(dict(dataset=ds,seed=seed,arm=arm,epoch=epoch,**r[field]))
    names=['dataset','seed','arm','epoch','mrr','ce','hits10','hits20','auc','ap']
    with (HERE/'reports/ALL_PER_SEED.csv').open('w',newline='') as handle:
        w=csv.DictWriter(handle,fieldnames=names,extrasaction='ignore');w.writeheader();w.writerows(rows)
    contrasts=[]
    for epoch,field in [(5,'validation_epoch5'),(20,'validation')]:
        group=[]
        for ds in DS:
            for control in ('ORIGINAL_FULL','RICH_JOINT','SUM_JOINT','SHUFFLE_JOINT'):
                diff=np.array([records[ds][seed]['CONTRAST_JOINT'][field]['mrr']-records[ds][seed][control][field]['mrr'] for seed in range(10)])
                signs=np.array(list(itertools.product((-1,1),repeat=10)))
                p=float((np.abs((signs*diff).mean(1))>=abs(diff.mean())-1e-14).mean())
                group.append(dict(dataset=ds,epoch=epoch,control=control,mean=float(diff.mean()),wins=int((diff>0).sum()),n=10,per_seed=diff.tolist(),exact_p=p))
        previous=0.
        for rank,i in enumerate(sorted(range(len(group)),key=lambda j:group[j]['exact_p'])):
            previous=max(previous,min(1.,(len(group)-rank)*group[i]['exact_p']));group[i]['holm12']=previous
        contrasts.extend(group)
    output=dict(state='COMPLETE',primary_epoch=20,secondary_epoch=5,paired_initialization_and_all20_rng_traces=True,contrasts=contrasts,records=records,test_opened=False)
    new_only=[]
    for epoch,field in [(5,'validation_epoch5'),(20,'validation')]:
        for ds in DS:
            for control in ('ORIGINAL_FULL','RICH_JOINT','SUM_JOINT','SHUFFLE_JOINT'):
                diff=np.array([records[ds][seed]['CONTRAST_JOINT'][field]['mrr']-records[ds][seed][control][field]['mrr'] for seed in range(3,10)])
                new_only.append(dict(dataset=ds,epoch=epoch,control=control,mean=float(diff.mean()),wins=int((diff>0).sum()),n=7,per_seed=diff.tolist()))
    output['new_seeds3_9_descriptive']=new_only
    write(HERE/'reports/RESULTS_NEW_SEEDS_3_9.json',dict(contrasts=new_only,test_opened=False,new_split=False))
    write(HERE/'reports/RESULTS.json',output)
    lines=['# L2 joint metric optimization — validation results','',
        'All84 new-seed end-to-end20epoch fits completed; all120 including original36 reported. Initial weights and candidate/RNG traces paired. No test. Primary final epoch20, epoch5 secondary. Ten optimizer seeds on the same graph/split; not independent graph replication.','',
        '|Dataset|Epoch|CONTRAST minus control|MRR delta|Wins|','|---|---:|---|---:|---:|']
    for row in contrasts:lines.append('|%s|%d|%s|%+.6f|%d/10|'%(row['dataset'],row['epoch'],row['control'],row['mean'],row['wins']))
    lines+=['','Retain useful conditional performance signals; all adverse results remain. Strong L2 mechanism needs matched-rich/sum/shuffle controls, not only historical original. No automatic new variant, further seed expansion, external baseline or test. Original3seeds were used for continuation selection; all10 conclusions disclose that history.']
    (HERE/'reports/FINAL_REPORT.md').write_text('\n'.join(lines),encoding='utf8')


if __name__=='__main__':
    try:main()
    except Exception as exc:
        write(HERE/'STATUS.json',dict(state='FAILED',error=str(exc),test_opened=False));raise
