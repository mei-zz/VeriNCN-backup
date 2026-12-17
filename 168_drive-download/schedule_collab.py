"""Resource-aware collab validation scheduler; validation only, never opens test."""
import json, os, subprocess, sys, time, traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
PY='/home/ubuntu2/anaconda3/bin/python'
BASE_ENV=dict(os.environ,OMP_NUM_THREADS='4',MKL_NUM_THREADS='4',OPENBLAS_NUM_THREADS='4',NUMBA_NUM_THREADS='8',PYTHONUNBUFFERED='1',PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True',CUBLAS_WORKSPACE_CONFIG=':4096:8')
JOBS=[('RESP_SET',0),('M0',0),('M0',1),('RG_SET',0),('RAW_SET',0),('RESP_SET',1),('M0',2),('RG_RAND',0),('RAW_SET',1),('RESP_SET',2),('RAW_SET',2),('MIX_SET',0),('MIX_RAND',0)]
SMOKE_ARMS=['M0','RESP_SET','RAW_SET','MIX_SET','RG_SET','RG_RAND']
RUNNER={'M0':'runner.py','RESP_SET':'runner.py','RAW_SET':'runner.py','MIX_SET':'runner_mix.py','MIX_RAND':'runner_mix.py','RG_SET':'runner_mix.py','RG_RAND':'runner_mix.py'}
def write(p,d):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(d,indent=2,allow_nan=False));os.replace(t,p)
def free_mib():
    s=subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip().splitlines()[0]
    return int(s)
def result(arm,seed):return HERE/'results'/arm/('seed%d'%seed)/'result.json'
def run_smoke(arm):
    path=HERE/'smoke'/(arm+'_SMOKE.json')
    if path.is_file():return json.loads(path.read_text())
    log=(HERE/'logs'/(arm+'_smoke.log')).open('ab',buffering=0)
    p=subprocess.Popen([PY,'-u',str(HERE/RUNNER[arm]),'smoke','--arm',arm],cwd=str(HERE),env=BASE_ENV,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
    while p.poll() is None:time.sleep(2)
    log.close()
    if p.returncode!=0 or not path.is_file():raise RuntimeError('smoke failed '+arm)
    return json.loads(path.read_text())
def start(arm,seed):
    log=(HERE/'logs'/('sched_%s_seed%d.log'%(arm,seed))).open('ab',buffering=0)
    p=subprocess.Popen([PY,'-u',str(HERE/RUNNER[arm]),'train','--arm',arm,'--seed',str(seed)],cwd=str(HERE),env=BASE_ENV,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
    return dict(arm=arm,seed=seed,p=p,log=log,started=time.time())
def main():
    for q in ['logs','reports','smoke','results']:(HERE/q).mkdir(exist_ok=True)
    peaks={a:run_smoke(a) for a in SMOKE_ARMS}
    bank_peak=max(peaks[a]['peak_gpu_mib'] for a in ['RESP_SET','RAW_SET','MIX_SET','RG_SET','RG_RAND']);m0_peak=peaks['M0']['peak_gpu_mib']
    write(HERE/'reports/SMOKE_PEAKS.json',dict(peaks={a:{k:v for k,v in peaks[a].items() if k in ('peak_gpu_mib','parameters','response_parameters','gradient_l2','state')} for a in peaks},bank_peak=bank_peak,m0_peak=m0_peak,test_opened=False))
    queue=[(a,s) for a,s in JOBS if not result(a,s).is_file()];active=[];retry=[];failed=[]
    while queue or active:
        for job in tuple(active):
            if job['p'].poll() is not None:
                job['log'].close();active.remove(job);arm,seed=job['arm'],job['seed']
                if result(arm,seed).is_file():print('DONE',arm,seed,flush=True)
                else:
                    logtxt=(HERE/'logs'/('sched_%s_seed%d.log'%(arm,seed))).read_text(errors='ignore')[-8000:] if (HERE/'logs'/('sched_%s_seed%d.log'%(arm,seed))).exists() else ''
                    if 'out of memory' in logtxt.lower() and (arm,seed) not in retry:retry.append((arm,seed));print('OOM_RETRY',arm,seed,flush=True)
                    else:failed.append((arm,seed));print('FAILED',arm,seed,flush=True)
        if not active and retry:
            queue=retry+queue;retry=[]
        free=free_mib();bank_active=sum(j['arm']!='M0' for j in active);m0_active=sum(j['arm']=='M0' for j in active)
        started=False
        for arm,seed in list(queue):
            need=(m0_peak+1500) if arm=='M0' else (bank_peak+1800)
            allowed=(m0_active<2 and arm=='M0') or (bank_active<1 and arm!='M0')
            if allowed and free>need:
                queue.remove((arm,seed));j=start(arm,seed);active.append(j);started=True
                if arm=='M0':m0_active+=1
                else:bank_active+=1
                free-=need
                print('START',arm,seed,'free',free,flush=True)
                break
        write(HERE/'STATUS.json',dict(state='RUNNING',completed=sum(result(a,s).is_file() for a,s in JOBS),total=len(JOBS),active=[dict(arm=j['arm'],seed=j['seed'],pid=j['p'].pid,elapsed=time.time()-j['started']) for j in active],pending=[dict(arm=a,seed=s) for a,s in queue],retry=retry,failed=failed,bank_peak=bank_peak,m0_peak=m0_peak,free_mib=free,test_opened=False))
        time.sleep(10)
    write(HERE/'STATUS.json',dict(state='COMPLETE',completed=sum(result(a,s).is_file() for a,s in JOBS),total=len(JOBS),failed=failed,test_opened=False))
if __name__=='__main__':
    try:main()
    except Exception:
        write(HERE/'STATUS.json',dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
