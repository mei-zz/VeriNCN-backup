"""Run the citation screen matrix with bounded concurrency; validation only."""
import json, os, subprocess, time, traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;PY='/home/ubuntu2/anaconda3/bin/python'
ENV=dict(os.environ,OMP_NUM_THREADS='3',MKL_NUM_THREADS='3',OPENBLAS_NUM_THREADS='3',NUMBA_NUM_THREADS='4',PYTHONUNBUFFERED='1',PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True')
DS=('citeseer','cora');SEEDS=(0,1,2);ARMS=('M0','RAW_SET','RESP_SET','MIX_SET','MIX_RAND','RG_SET','RG_RAND');EPOCHS=100;NEG=20
def write(p,d):p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(d,indent=2));os.replace(t,p)
def res(ds,arm,seed):return HERE/'results'/ds/arm/('seed%d_n%d_e%d'%(seed,NEG,EPOCHS))/'result.json'
def run(cmd,name):
    log=(HERE/'logs'/(name+'.log')).open('ab',buffering=0);p=subprocess.Popen([PY,'-u','runner.py']+cmd,cwd=str(HERE),env=ENV,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT);return p,log
def main():
    (HERE/'logs').mkdir(exist_ok=True)
    prep=[(ds,s) for ds in DS for s in SEEDS]
    for ds,s in prep:
        cache=HERE/'cache'/ds/('seed%d_n%d'%(s,NEG))
        if (cache/'events.npz').exists() and (cache/'norms.json').exists():continue
        p,log=run(['prepare','--dataset',ds,'--seed',str(s),'--train-negs',str(NEG)],'prep_%s_%d'%(ds,s))
        while p.poll() is None:time.sleep(5)
        log.close();assert p.returncode==0,'prepare failed %s %d'%(ds,s)
    tasks=[(ds,arm,s) for ds in DS for s in SEEDS for arm in ARMS if not res(ds,arm,s).is_file()]
    active=[];failed=[]
    while tasks or active:
        for j in tuple(active):
            if j['p'].poll() is not None:
                j['log'].close();active.remove(j)
                if res(j['ds'],j['arm'],j['seed']).is_file():print('DONE',j['ds'],j['arm'],j['seed'],flush=True)
                else:failed.append((j['ds'],j['arm'],j['seed']));print('FAILED',j['ds'],j['arm'],j['seed'],flush=True)
        while tasks and len(active)<2:
            ds,arm,s=tasks.pop(0);p,log=run(['train','--dataset',ds,'--arm',arm,'--seed',str(s),'--epochs',str(EPOCHS),'--train-negs',str(NEG)],'train_%s_%s_%d'%(ds,arm,s));active.append(dict(p=p,log=log,ds=ds,arm=arm,seed=s));print('START',ds,arm,s,flush=True)
        done=sum(res(ds,a,s).is_file() for ds in DS for s in SEEDS for a in ARMS)
        write(HERE/'STATUS.json',dict(state='RUNNING',done=done,total=len(DS)*len(SEEDS)*len(ARMS),active=[dict(ds=j['ds'],arm=j['arm'],seed=j['seed'],pid=j['p'].pid) for j in active],pending=len(tasks),failed=failed,test_opened=False))
        time.sleep(10)
    write(HERE/'STATUS.json',dict(state='COMPLETE',done=sum(res(ds,a,s).is_file() for ds in DS for s in SEEDS for a in ARMS),total=len(DS)*len(SEEDS)*len(ARMS),failed=failed,test_opened=False))
if __name__=='__main__':
    try:main()
    except Exception:write(HERE/'STATUS.json',dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
