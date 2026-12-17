"""Finish the seven missing frozen fits. Corrected evaluation; completed fits reused."""
import json,os,sys,subprocess,time,shutil,traceback,csv,statistics
from pathlib import Path
HERE=Path(__file__).resolve().parent;ARMS=['M0','RESP_SET','RAW_SET'];METRICS=['hits50','hits10','hits20','hits100','global_pool_mrr','ce','auc','ap']
def write(p,z):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(z,indent=2));os.replace(t,p)
def completed():return [p for p in HERE.glob('results/*/seed[0-2]/result.json')]
def summarize():
 rows=[]
 for arm in ARMS:
  for seed in range(3):
   p=HERE/'results'/arm/f'seed{seed}/result.json'
   if arm=='RESP_SET' and seed==0:p=HERE/'analysis_20261022/corrected_validation_v1/RESP_SET/seed0/result.json'
   z=json.loads(p.read_text());rows.append(dict(arm=arm,seed=seed,**z['validation']['100']))
 refs=json.loads((HERE/'REFERENCE_RESULTS.json').read_text())
 for z in refs:rows.append(dict(arm=z['arm'],seed=z['seed'],**z['validation']['100']))
 means=[];contrasts=[]
 for arm in ARMS+['NCNC','BUDDY','SOC']:
  group=[z for z in rows if z['arm']==arm];assert len(group)==3
  means.append(dict(arm=arm,n=3,**{m:statistics.mean(v[m] for v in group) for m in METRICS},**{m+'_sd':statistics.stdev(v[m] for v in group) for m in METRICS}))
 for control in ['M0','RAW_SET','NCNC','BUDDY','SOC']:
  aa={v['seed']:v for v in rows if v['arm']=='RESP_SET'};bb={v['seed']:v for v in rows if v['arm']==control}
  for m in METRICS:
   d=[aa[s][m]-bb[s][m] for s in range(3)];contrasts.append(dict(candidate='RESP_SET',control=control,metric=m,mean_delta=statistics.mean(d),seed0=d[0],seed1=d[1],seed2=d[2],wins=sum(v<0 if m=='ce' else v>0 for v in d)))
 for name,rr in [('PER_SEED.csv',rows),('MEAN_SD.csv',means),('PAIRED_CONTRASTS.csv',contrasts)]:
  with (HERE/'reports'/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
 write(HERE/'reports/ALL_RESULTS_CORRECTED.json',dict(per_seed=rows,mean_sd=means,paired=contrasts,test_opened=False,RESP_SET_seed0_evaluation_corrected=True,remaining_original_invalid_scores='backed up locally before server cleanup'))
def main():
 assert json.loads((HERE/'analysis_20261022/REPLAY_AUDIT.json').read_text())['state']=='PASS'
 order=[('RAW_SET',0),('M0',1),('RESP_SET',1),('M0',2),('RAW_SET',1),('RESP_SET',2),('RAW_SET',2)]
 jobs=[(a,s) for a,s in order if not (HERE/'results'/a/f'seed{s}/result.json').exists()];active=[];last=0;max_workers=2;retry=[];attempts={}
 env=os.environ.copy();env.update(OMP_NUM_THREADS='4',MKL_NUM_THREADS='4',OPENBLAS_NUM_THREADS='4',NUMBA_NUM_THREADS='4',CUBLAS_WORKSPACE_CONFIG=':4096:8',PYTHONUNBUFFERED='1')
 while jobs or active or retry:
  for item in tuple(active):
   p,f,a,s=item
   if p.poll() is not None:
    f.close();active.remove(item)
    if p.returncode:
     key=(a,s);text=(HERE/'logs'/f'resume_{a}_seed{s}_attempt{attempts.get(key,0)}.log').read_text(errors='replace')[-6000:]
     if 'out of memory' in text.lower() and attempts.get(key,0)==0:
      attempts[key]=1;max_workers=1;retry.append(key);write(HERE/'reports'/f'OOM_RETRY_{a}_seed{s}.json',dict(state='DRAIN_THEN_RETRY',max_workers=1,architecture_batch_lr_unchanged=True,restart_from_same_seed=True,test_opened=False))
     else:raise RuntimeError(f'{a}/seed{s} failed; inspect resume log; no result silently skipped')
    else:assert (HERE/'results'/a/f'seed{s}/result.json').is_file()
  if retry and not active:
   for a,s in retry:
    p=HERE/'results'/a/f'seed{s}'
    if p.exists():p.rename(p.with_name(p.name+'_oom_'+str(int(time.time()))))
   jobs=retry+jobs;retry=[]
  if jobs and not retry and len(active)<max_workers and time.time()-last>15:
   a,s=jobs[0];free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).splitlines()[0]);need=5300 if a=='M0' else 9100
   if free>=need:
    assert shutil.disk_usage(HERE).free>5*2**30
    jobs.pop(0);f=(HERE/'logs'/f'resume_{a}_seed{s}_attempt{attempts.get((a,s),0)}.log').open('a');p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'train','--arm',a,'--seed',str(s)],cwd=str(HERE.parent),env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT);active.append((p,f,a,s));last=time.time()
  state=dict(state='RUNNING',completed=len(completed()),total=9,remaining=len(jobs)+len(retry),active=[dict(pid=p.pid,arm=a,seed=s) for p,f,a,s in active],max_workers=max_workers,epochs=100,original_completed_fits_reused=2,corrected_eval=True,test_opened=False)
  write(HERE/'STATUS.json',state);write(HERE/'RESUME_STATUS.json',state);time.sleep(5)
 assert len(completed())==9;summarize();state=dict(state='COMPLETE',completed=9,total=9,epochs=100,corrected_eval=True,test_opened=False,next_step='COLLECT_AND_RESEARCH_REVIEW');write(HERE/'STATUS.json',state);write(HERE/'RESUME_STATUS.json',state)
if __name__=='__main__':
 try:main()
 except Exception:write(HERE/'STATUS.json',dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
