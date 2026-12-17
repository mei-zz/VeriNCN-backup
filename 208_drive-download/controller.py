import json,csv,statistics,subprocess,os,sys,time,traceback,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;ARMS=['M0','RG','RAW_G','RESP_SET'];M=['mrr','ap','auc','ce','hits10','hits20']
def write(p,z):
 t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(z,indent=2));os.replace(t,p)
def run(command,arm=None):
 name=command+('_'+arm if arm else '');env=os.environ.copy();env['NUMBA_NUM_THREADS']='20' if command=='prepare' else '4';args=[sys.executable,'-u',str(HERE/('sanity.py' if command=='exactness' else 'runner.py'))]+([] if command=='exactness' else [command])+(['--arm',arm] if arm else [])
 with (HERE/'logs'/(name+'.log')).open('a') as z:p=subprocess.Popen(args,cwd=str(ROOT),env=env,stdout=z,stderr=subprocess.STDOUT);write(HERE/'STATUS.json',dict(state=name,pid=p.pid,test_opened=False));assert p.wait()==0,name+' FAILED'
def queue():
 profile=json.loads((HERE/'reports/PREFLIGHT_COMPLETE.json').read_text());jobs=[(arm,s) for s in range(3) for arm in ARMS if not (HERE/'results'/arm/('seed%d'%s)/'result.json').exists()];active=[];last=0;maxw=profile['admitted_workers'];retry=[];attempt={}
 while jobs or active or retry:
  for item in tuple(active):
   p,z,arm,s=item
   if p.poll() is not None:
    z.close();active.remove(item)
    if p.returncode:
     key=(arm,s);text=(HERE/'logs'/('%s_seed%d.log'%key)).read_text(errors='replace')[-8000:]
     if 'out of memory' in text.lower() and attempt.get(key,0)<1:attempt[key]=1;retry.append(key);maxw=2;write(HERE/'reports'/('OOM_%s_%d.json'%key),dict(retry_from_paired_initialization=True,new_concurrency=2,architecture_chunk_optimizer_unchanged=True))
     else:
      for q,zz,*_ in active:q.terminate()
      for q,zz,*_ in active:q.wait();zz.close()
      raise RuntimeError('WORKER FAILED '+repr(key)+' '+text[-2000:])
  if retry and not active:
   for arm,s in retry:
    q=HERE/'results'/arm/('seed%d'%s)
    if q.exists():q.rename(q.with_name(q.name+'_oom_'+str(int(time.time()))))
   jobs=retry+jobs;retry=[]
  free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).splitlines()[0])
  if jobs and not retry and len(active)<maxw and free>4000 and time.time()-last>7:
   assert shutil.disk_usage(HERE).free>2*2**30;arm,s=jobs.pop(0);z=(HERE/'logs'/('%s_seed%d.log'%(arm,s))).open('a');p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'train','--arm',arm,'--seed',str(s)],cwd=str(ROOT),stdout=z,stderr=subprocess.STDOUT);active.append((p,z,arm,s));last=time.time()
  write(HERE/'STATUS.json',dict(state='RUNNING',completed=len(list((HERE/'results').glob('*/seed[0-2]/result.json'))),total=12,pending=len(jobs)+len(retry),active=[dict(pid=p.pid,arm=arm,seed=s) for p,z,arm,s in active],max_workers=maxw,epochs=100,test_opened=False));time.sleep(3)
def summary():
 rr=[json.loads(p.read_text()) for p in (HERE/'results').glob('*/seed[0-2]/result.json')];assert len(rr)==12;refs=[]
 for name,folder in [('NCNC','SOC_EXTERNAL_LONG100_20261020'),('BUDDY','SOC_EXTERNAL_LONG100_20261020'),('NO_SOC','SOC_ATTRIBUTION100_20261020')]:
  for s in range(3):refs.append(json.loads((ROOT/folder/'results/citeseer'/name/('seed%d'%s)/'result.json').read_text()))
 rows=[dict(arm=z['arm'],seed=z['seed'],**z['validation']['100']) for z in rr+refs];means=[];paired=[]
 for arm in ARMS+['NCNC','BUDDY','NO_SOC']:
  z=[z for z in rows if z['arm']==arm];means.append(dict(arm=arm,**{m:statistics.mean(x[m] for x in z) for m in M},**{m+'_sd':statistics.stdev(x[m] for x in z) for m in M}))
 aa={z['seed']:z for z in rr if z['arm']=='RG'}
 for ctrl in ['M0','RAW_G','RESP_SET','NCNC','BUDDY','NO_SOC']:
  bb={z['seed']:z for z in rr+refs if z['arm']==ctrl}
  for m in M:
   dd=[aa[s]['validation']['100'][m]-bb[s]['validation']['100'][m] for s in range(3)];tail=[statistics.mean(aa[s]['validation'][str(e)][m]-bb[s]['validation'][str(e)][m] for e in range(50,101,10)) for s in range(3)];paired.append(dict(control=ctrl,metric=m,delta=statistics.mean(dd),wins=sum(x<0 if m=='ce' else x>0 for x in dd),seed0=dd[0],seed1=dd[1],seed2=dd[2],tail_delta=statistics.mean(tail),tail_wins=sum(x<0 if m=='ce' else x>0 for x in tail)))
 for name,data in [('ALL_PER_SEED.csv',rows),('ALL_MEAN_SD.csv',means),('RG_PAIRED_CONTRASTS.csv',paired)]:
  with (HERE/'reports'/name).open('w',newline='') as z:w=csv.DictWriter(z,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
 write(HERE/'reports/ALL_RESULTS.json',dict(results=rr,references=refs,test_opened=False));(HERE/'reports/FINAL_REPORT.md').write_text('# ResponseGraph first-stage complete\n\nAll12 CiteSeer100 fits complete. Read ALL_MEAN_SD.csv and RG_PAIRED_CONTRASTS.csv for six metrics/final100/tail. OriginalL3 is reference, not hard promotion gate. External competitiveness may retain the system; same-host M0/RAW/SET scope response/relations contribution. Novelty unresolved. No automatic collab training or new test.\n')
def main():
 for p in ['reports','cache','logs','results','smoke']:(HERE/p).mkdir(exist_ok=True)
 run('exactness');run('prepare')
 for arm in ARMS:run('smoke',arm)
 smokes={arm:json.loads((HERE/'smoke'/arm/'seed0/SMOKE.json').read_text()) for arm in ARMS};largest=max(z['peak_gpu_mib'] for z in smokes.values());assert largest<2800,'PROFILE_REQUIRES_RESOURCE_REVISION';workers=max(1,min(6,int(12000/(largest+512))));write(HERE/'reports/PREFLIGHT_COMPLETE.json',dict(state='PASS',all_dense_feature_checks=True,all_real_gradient_and_validation_smokes=True,profile=smokes,admitted_workers=workers,admission_policy='workers=min(6,floor(12000/(peakMiB+512)));free4000MiB;7secstagger',test_opened=False));queue();summary();write(HERE/'STATUS.json',dict(state='COMPLETE',completed=12,total=12,epochs=100,test_opened=False,next_step='RESEARCH_REVIEW_NO_AUTO_COLLAB'))
if __name__=='__main__':
 try:main()
 except Exception:write(HERE/'STATUS.json',dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
