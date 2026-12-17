import os,json,subprocess,sys,time,traceback,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
def write(p,d):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(d,indent=2));os.replace(t,p)
def run(args,logname):
 env=os.environ.copy();env.update(OMP_NUM_THREADS='4',MKL_NUM_THREADS='4',OPENBLAS_NUM_THREADS='4',NUMBA_NUM_THREADS='32',PYTHONUNBUFFERED='1',CUBLAS_WORKSPACE_CONFIG=':4096:8')
 with (HERE/'logs'/logname).open('a') as log:
  p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py')]+args,cwd=str(HERE.parent),env=env,stdout=log,stderr=subprocess.STDOUT)
  write(HERE/'ACTIVE.json',dict(state='RUNNING_STAGE',pid=p.pid,command=args,log=logname,test_opened=False))
  code=p.wait()
 if code: raise RuntimeError(f'{args} exit={code}; inspect {logname}')
def main():
 for q in ['reports','logs','smoke','results']:(HERE/q).mkdir(exist_ok=True)
 run(['exactness'],'exactness.log')
 run(['prepare'],'prepare.log')
 run(['smoke','--arm','M0'],'smoke_M0.log')
 run(['smoke','--arm','RESP_SET'],'smoke_RESP_SET.log')
 run(['smoke','--arm','RAW_SET'],'smoke_RAW_SET.log')
 sm={q:json.loads((HERE/'smoke'/(q+'_SMOKE.json')).read_text()) for q in ['M0','RESP_SET','RAW_SET']}
 assert all(v['state']=='PASS' and v['gradient_l2']>0 for v in sm.values())
 assert sm['RESP_SET']['parameters']==sm['RAW_SET']['parameters'] and sm['RESP_SET']['response_parameters']==1169
 assert len({v['initial_fusion_sha256'] for v in sm.values()})==1
 assert sm['RESP_SET']['initial_response_sha256']==sm['RAW_SET']['initial_response_sha256']
 assert max(v['peak_gpu_mib'] for v in sm.values())<10500,sm
 write(HERE/'reports/PREFLIGHT_COMPLETE.json',dict(state='PASS',smokes=sm,max_peak_mib=max(v['peak_gpu_mib'] for v in sm.values()),admitted_workers=1,disk_free=shutil.disk_usage(HERE).free,shm_free=shutil.disk_usage('/dev/shm').free,reason='single V100 worker keeps the 3.8GB exact event bank resident and avoids duplicate full-graph allocations',test_opened=False))
 jobs=[(a,s) for s in range(3) for a in ['M0','RAW_SET','RESP_SET']];done=[];last=0
 for arm,seed in jobs:
  dest=HERE/'results'/arm/f'seed{seed}';dest.mkdir(parents=True,exist_ok=True)
  assert not (dest/'result.json').exists();assert shutil.disk_usage(HERE).free>2*2**30
  run(['train','--arm',arm,'--seed',str(seed)],f'{arm}_seed{seed}.log')
  done.append((arm,seed));write(HERE/'STATUS.json',dict(state='RUNNING',completed=len(done),total=len(jobs),last_completed=dict(arm=arm,seed=seed),epochs=100,protocol='official collab validation only',test_opened=False))
 write(HERE/'STATUS.json',dict(state='COMPLETE',completed=len(done),total=len(jobs),epochs=100,test_opened=False,next_step='collect validation results and compare to frozen NCNC/BUDDY/SOC100 references'))
if __name__=='__main__':
 try:main()
 except Exception:
  write(HERE/'STATUS.json',dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
