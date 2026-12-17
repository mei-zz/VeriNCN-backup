import sys,os,json,csv,time,statistics,subprocess,traceback,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;M=['mrr','ap','auc','ce','hits10','hits20']
def write(p,z):
 t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(z,indent=2));os.replace(t,p)
def summarize():
 new=[json.loads((HERE/'results/RAW_SET'/('seed%d'%s)/'result.json').read_text()) for s in range(3)];old=json.loads((ROOT/'L3_RESPONSE_GRAPH100_20261021/reports/ALL_RESULTS.json').read_text());rr=new+old['results']+old['references'];idx={(z['arm'],z['seed']):z for z in rr};rows=[dict(arm=z['arm'],seed=z['seed'],**z['validation']['100']) for z in rr];means=[];paired=[];interaction=[]
 for arm in ['M0','RG','RAW_G','RESP_SET','RAW_SET','NCNC','BUDDY','NO_SOC']:
  z=[z for z in rows if z['arm']==arm];assert len(z)==3;means.append(dict(arm=arm,**{m:statistics.mean(x[m] for x in z) for m in M},**{m+'_sd':statistics.stdev(x[m] for x in z) for m in M}))
 for name in ['RESP_SET','RAW_SET']:
  for ctrl in ['M0','RG','RAW_G','RAW_SET','RESP_SET','NCNC','BUDDY','NO_SOC']:
   if ctrl==name:continue
   for m in M:
    dd=[idx[(name,s)]['validation']['100'][m]-idx[(ctrl,s)]['validation']['100'][m] for s in range(3)];tt=[statistics.mean(idx[(name,s)]['validation'][str(e)][m]-idx[(ctrl,s)]['validation'][str(e)][m] for e in range(50,101,10)) for s in range(3)];paired.append(dict(candidate=name,control=ctrl,metric=m,delta=statistics.mean(dd),wins=sum(x<0 if m=='ce' else x>0 for x in dd),seed0=dd[0],seed1=dd[1],seed2=dd[2],tail_delta=statistics.mean(tt),tail_wins=sum(x<0 if m=='ce' else x>0 for x in tt)))
 for m in M:
  dd=[(idx[('RESP_SET',s)]['validation']['100'][m]-idx[('RAW_SET',s)]['validation']['100'][m])-(idx[('RG',s)]['validation']['100'][m]-idx[('RAW_G',s)]['validation']['100'][m]) for s in range(3)];interaction.append(dict(metric=m,definition='(RESP_SET-RAW_SET)-(RG-RAW_G)',delta=statistics.mean(dd),seed0=dd[0],seed1=dd[1],seed2=dd[2]))
 for name,z in [('ALL_PER_SEED.csv',rows),('ALL_MEAN_SD.csv',means),('SET_PAIRED_CONTRASTS.csv',paired),('FACTORIAL_INTERACTION.csv',interaction)]:
  with (HERE/'reports'/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(z[0]));w.writeheader();w.writerows(z)
 write(HERE/'reports/ALL_RESULTS.json',dict(new_results=new,reused_results=old['results'],references=old['references'],test_opened=False));(HERE/'reports/FINAL_REPORT.md').write_text('# RAW_SET factorial completion\n\nAll3 RAW_SET fixed100 fits complete. Twelve previous fits and9references reused. Read ALL_MEAN_SD,SET_PAIRED_CONTRASTS and FACTORIAL_INTERACTION. No new test or automatic follow-on. OriginalL3 is reference, not hard promotion gate. All sixmetrics and tail retained.\n')
def main():
 for x in ['logs','reports','results','smoke']:(HERE/x).mkdir(exist_ok=True)
 assert (HERE/'cache/READY.json').exists()
 with (HERE/'logs/smoke.log').open('a') as z:
  p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'smoke'],stdout=z,stderr=subprocess.STDOUT,cwd=str(ROOT));write(HERE/'STATUS.json',dict(state='SMOKE',pid=p.pid,test_opened=False));assert p.wait()==0,'SMOKE_FAILED'
 smoke=json.loads((HERE/'smoke/RAW_SET/seed0/SMOKE.json').read_text());assert smoke['state']=='PASS' and smoke['new_parameters']==1169;write(HERE/'reports/PREFLIGHT_COMPLETE.json',dict(state='PASS',same_raw_cache_and_set_mode=True,parameters=1169,profile=smoke,test_opened=False));jobs=[s for s in range(3) if not (HERE/'results/RAW_SET'/('seed%d'%s)/'result.json').exists()];active=[];last=0;retry=[];tried=set();limit=3
 while jobs or active or retry:
  for item in tuple(active):
   p,z,s=item
   if p.poll() is not None:
    z.close();active.remove(item)
    if p.returncode:
     text=(HERE/'logs'/('seed%d.log'%s)).read_text(errors='replace')[-8000:]
     if 'out of memory' in text.lower() and s not in tried:tried.add(s);retry.append(s);limit=1;write(HERE/'reports'/('OOM_seed%d.json'%s),dict(retry_from_initialization=True,max_workers=1,model_batch_lr_unchanged=True))
     else:
      for q,zz,_ in active:q.terminate()
      for q,zz,_ in active:q.wait();zz.close()
      raise RuntimeError('FAILED seed%d '%s+text[-1500:])
  if retry and not active:
   for s in retry:
    q=HERE/'results/RAW_SET'/('seed%d'%s)
    if q.exists():q.rename(q.with_name(q.name+'_oom_'+str(int(time.time()))))
   jobs=retry+jobs;retry=[]
  free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).splitlines()[0])
  if jobs and not retry and len(active)<limit and free>3500 and time.time()-last>3:
   assert shutil.disk_usage(HERE).free>2*2**30;s=jobs.pop(0);z=(HERE/'logs'/('seed%d.log'%s)).open('a');p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'train','--seed',str(s)],stdout=z,stderr=subprocess.STDOUT,cwd=str(ROOT));active.append((p,z,s));last=time.time()
  write(HERE/'STATUS.json',dict(state='RUNNING',completed=len(list((HERE/'results/RAW_SET').glob('seed[0-2]/result.json'))),total=3,pending=len(jobs)+len(retry),active=[dict(pid=p.pid,seed=s) for p,z,s in active],epochs=100,max_workers=limit,test_opened=False));time.sleep(2)
 summarize();write(HERE/'STATUS.json',dict(state='COMPLETE',completed=3,total=3,epochs=100,test_opened=False,next_step='FACTORIAL_RESEARCH_REVIEW_NO_AUTO_COLLAB'))
if __name__=='__main__':
 try:main()
 except Exception:write(HERE/'STATUS.json',dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
