import json,csv,statistics,subprocess,os,sys,time,traceback,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;DS=['cora','pubmed','citeseer'];ARMS=['ROLE_ADD_ONLY','ROLE_SIZE_ONLY'];METRICS=['mrr','hits10','hits20','ce','auc','ap']
def write(p,d):
 t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(d,indent=2));os.replace(t,p)
def run(cmd,ds,arm=None):
 args=[sys.executable,'-u',str(HERE/'runner.py'),cmd,'--dataset',ds]+(['--arm',arm] if arm else []);env=os.environ.copy();env['NUMBA_NUM_THREADS']='20' if cmd in ['prepare','cost'] else '4';name=cmd+'_'+ds+('_'+arm if arm else '')
 with (HERE/'logs'/(name+'.log')).open('a') as z:
  p=subprocess.Popen(args,cwd=str(ROOT),env=env,stdout=z,stderr=subprocess.STDOUT);write(HERE/'STATUS.json',dict(state=name,pid=p.pid,new_runs=18,test_opened=False));assert p.wait()==0,name+' FAILED'
def queue():
 jobs=[(ds,arm,s) for s in range(3) for ds in DS for arm in ARMS if not (HERE/'results'/ds/arm/('seed%d'%s)/'result.json').exists()];active=[];last=0;limit=5;retry=[];attempt={}
 while jobs or active or retry:
  for item in tuple(active):
   p,z,ds,arm,s=item
   if p.poll() is not None:
    z.close();active.remove(item)
    if p.returncode:
     key=(ds,arm,s);text=(HERE/'logs'/('%s_%s_seed%d.log'%key)).read_text(errors='replace')[-8000:]
     if 'out of memory' in text.lower() and attempt.get(key,0)<1:attempt[key]=1;retry.append(key);limit=3;write(HERE/'reports'/('OOM_%s_%s_%d.json'%key),dict(retry_once_from_initialization=True,concurrency=3,model_batch_lr_unchanged=True))
     else:
      for q,zz,*_ in active:q.terminate()
      for q,zz,*_ in active:q.wait();zz.close()
      raise RuntimeError('FAILED '+repr(key)+' '+text[-1800:])
  if retry and not active:
   for ds,arm,s in retry:
    q=HERE/'results'/ds/arm/('seed%d'%s)
    if q.exists():q.rename(q.with_name(q.name+'_oom_'+str(int(time.time()))))
   jobs=retry+jobs;retry=[]
  free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).splitlines()[0])
  if jobs and not retry and len(active)<limit and free>4500 and time.time()-last>7:
   assert shutil.disk_usage(HERE).free>2*2**30,'DISK_RESERVE';ds,arm,s=jobs.pop(0);z=(HERE/'logs'/('%s_%s_seed%d.log'%(ds,arm,s))).open('a');p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'train','--dataset',ds,'--arm',arm,'--seed',str(s)],cwd=str(ROOT),stdout=z,stderr=subprocess.STDOUT);active.append((p,z,ds,arm,s));last=time.time()
  write(HERE/'STATUS.json',dict(state='RUNNING',completed=len(list((HERE/'results').glob('*/*/seed[0-2]/result.json'))),total=18,pending=len(jobs)+len(retry),active=[dict(pid=p.pid,dataset=ds,arm=arm,seed=s) for p,z,ds,arm,s in active],max_workers=limit,epochs=100,test_opened=False));time.sleep(3)
def summarize():
 new=[json.loads(p.read_text()) for p in (HERE/'results').glob('*/*/seed[0-2]/result.json')];assert len(new)==18
 old=json.loads((ROOT/'L3_LOO_TEN100_20261021/reports/ALL_RESULTS_AND_REFERENCES.json').read_text());reused=[z for z in old['results']+old['references'] if z['arm'] in ['ROLE_COALITION','ROLE_RANDOM','LOO_DUP','RESPONSE_GENERIC','DEGREE_COHERENCE','GEOMETRY_GENERIC','RAW_FOUR','LOO_INFLUENCE','NO_SOC','CAPACITY']];external=[]
 for ds in DS:
  for name in ['NCNC','BUDDY']:
   for s in range(3):external.append(json.loads((ROOT/'SOC_EXTERNAL_LONG100_20261020/results'/ds/name/('seed%d'%s)/'result.json').read_text()))
 allr=new+reused+external;rows=[];means=[];paired=[]
 for z in allr:rows.append(dict(dataset=z['dataset'],arm=z['arm'],seed=z['seed'],**z['validation']['100']))
 for ds in DS:
  for arm in sorted(set(z['arm'] for z in allr)):
   zz=[z for z in rows if z['dataset']==ds and z['arm']==arm];assert len(zz)==3;means.append(dict(dataset=ds,arm=arm,**{m:statistics.mean(z[m] for z in zz) for m in METRICS},**{m+'_sd':statistics.stdev(z[m] for z in zz) for m in METRICS}))
  full={z['seed']:z for z in allr if z['dataset']==ds and z['arm']=='ROLE_COALITION'}
  for ctrl in sorted(set(z['arm'] for z in allr)-{'ROLE_COALITION'}):
   cc={z['seed']:z for z in allr if z['dataset']==ds and z['arm']==ctrl}
   for m in METRICS:
    dd=[full[s]['validation']['100'][m]-cc[s]['validation']['100'][m] for s in range(3)];tail=[statistics.mean(full[s]['validation'][str(e)][m]-cc[s]['validation'][str(e)][m] for e in range(50,101,10)) for s in range(3)];paired.append(dict(dataset=ds,control=ctrl,metric=m,delta=statistics.mean(dd),wins=sum(x<0 if m=='ce' else x>0 for x in dd),seed0=dd[0],seed1=dd[1],seed2=dd[2],tail_delta=statistics.mean(tail),tail_wins=sum(x<0 if m=='ce' else x>0 for x in tail)))
 def csvout(name,data):
  with (HERE/'reports'/name).open('w',newline='') as z:w=csv.DictWriter(z,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
 csvout('ALL_PER_SEED.csv',rows);csvout('ALL_MEAN_SD.csv',means);csvout('FULL_ROLE_PAIRED_CONTRASTS.csv',paired);write(HERE/'reports/ALL_RESULTS.json',dict(new_results=new,reused_results=reused,external_references=external,test_opened=False));cost={ds:json.loads((HERE/'reports'/('COST_'+ds+'.json')).read_text()) for ds in DS};write(HERE/'reports/COST_ALL.json',cost)
 text=['# Focused role nonadditivity ablation','', '18 missing control fits complete; historical FULL/random/capacity/generic and external100 records reused. No repeat FULL training. Final100 and fixed50–100 tail paired differences in FULL_ROLE_PAIRED_CONTRASTS.csv. Allsix metrics reported, no new test.','', '|Dataset|Control|AP FULL-minus-control|Wins|AP tail difference|','|---|---|---:|---:|---:|']
 for ds in DS:
  for ctrl in ARMS+['LOO_INFLUENCE','ROLE_RANDOM','NCNC','BUDDY']:
   z=next(z for z in paired if z['dataset']==ds and z['control']==ctrl and z['metric']=='ap');text.append('|%s|%s|%+.6f|%d/3|%+.6f|'%(ds,ctrl,z['delta'],z['wins'],z['tail_delta']))
 text+=['','If ROLE_ADD_ONLY or ROLE_SIZE_ONLY reproduces a gain, retain useful system signal but narrow nonadditivity necessity claim. Fixed validation repeated-selection evidence, not new blind test. No follow-on experiment auto-starts.'];(HERE/'reports/FINAL_REPORT.md').write_text('\n'.join(text))
def main():
 for q in ['logs','cache','reports','results','smoke']:(HERE/q).mkdir(exist_ok=True)
 for ds in DS:run('prepare',ds);run('cost',ds)
 for arm in ARMS:run('smoke','cora',arm)
 run('smoke','pubmed',ARMS[0]);write(HERE/'reports/PREFLIGHT_COMPLETE.json',dict(state='PASS',real_all_candidate_full_role_exactness=True,head_params=33,three_gradient_smokes=True,new_fits=18,reused_full_not_retrained=True,test_opened=False));queue();summarize();write(HERE/'STATUS.json',dict(state='COMPLETE',completed=18,total=18,epochs=100,test_opened=False,next_step='ROLE_NONADDITIVITY_RESEARCH_DECISION'))
if __name__=='__main__':
 try:main()
 except Exception:write(HERE/'STATUS.json',dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
