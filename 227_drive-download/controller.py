"""Bounded GPU queue. All candidates run before unified exploratory review."""
import csv,json,os,shutil,statistics,subprocess,sys,time,traceback
from pathlib import Path
import numpy as np
import loo_features as f
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;DS=['cora','pubmed','citeseer'];METRICS=['mrr','hits10','hits20','ce','auc','ap']
def write(p,d):
 t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(d,indent=2));os.replace(t,p)
def run(args,name,prep=False):
 env=os.environ.copy()
 if prep:env['NUMBA_NUM_THREADS']='20'
 with (HERE/'logs'/(name+'.log')).open('a') as z:
  q=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py')]+args,stdout=z,stderr=subprocess.STDOUT,cwd=str(ROOT),env=env);write(HERE/'STATUS.json',dict(state=name,pid=q.pid,test_opened=False));assert q.wait()==0,name+' FAILED'
def queue():
 jobs=[(ds,arm,s) for s in range(3) for ds in DS for arm in f.ARMS if not (HERE/'results'/ds/arm/('seed%d'%s)/'result.json').is_file()];active=[];last=0;limit=5;retry=[];attempt={}
 while jobs or active or retry:
  for item in tuple(active):
   q,z,ds,arm,s=item
   if q.poll() is not None:
    z.close();active.remove(item)
    if q.returncode:
     logfile=HERE/'logs'/('%s_%s_seed%d.log'%(ds,arm,s));text=logfile.read_text(errors='replace')[-8000:];key=(ds,arm,s)
     if ('out of memory' in text.lower() or 'cuda error: memory allocation' in text.lower()) and attempt.get(key,0)<1:
      attempt[key]=1;retry.append(key);limit=3;write(HERE/'reports'/('OOM_%s_%s_%s.json'%key),dict(arm=arm,dataset=ds,seed=s,retry_from_initialization=True,concurrency_after=3,model_optimizer_and_batch_unchanged=True,test_opened=False))
     else:
      for other,zz,*_ in active:other.terminate()
      for other,zz,*_ in active:other.wait();zz.close()
      raise RuntimeError('WORKER_FAILED '+repr(key)+' '+text[-1800:])
  # After OOM drain workers, then retry only failed work from paired initialization.
  if retry and not active:
   for ds,arm,s in retry:
    source=HERE/'results'/ds/arm/('seed%d'%s)
    if source.exists():source.rename(source.with_name(source.name+'_oom_attempt_'+str(int(time.time()))))
   jobs=retry+jobs;retry=[]
  free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).splitlines()[0])
  if jobs and not retry and len(active)<limit and free>4500 and time.time()-last>7:
   assert shutil.disk_usage(HERE).free>2*2**30,'DISK_RESERVE';ds,arm,s=jobs.pop(0);z=(HERE/'logs'/('%s_%s_seed%d.log'%(ds,arm,s))).open('a');q=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'train','--dataset',ds,'--arm',arm,'--seed',str(s)],stdout=z,stderr=subprocess.STDOUT,cwd=str(ROOT));active.append((q,z,ds,arm,s));last=time.time()
  done=len(list((HERE/'results').glob('*/*/seed[0-2]/result.json')));write(HERE/'STATUS.json',dict(state='RUNNING',completed=done,total=243,pending=len(jobs)+len(retry),active=[dict(pid=q.pid,dataset=ds,arm=arm,seed=s) for q,z,ds,arm,s in active],max_workers=limit,epochs=100,test_opened=False));time.sleep(3)
def summarize():
 records=[json.loads(p.read_text()) for p in (HERE/'results').glob('*/*/seed[0-2]/result.json')];assert len(records)==243;refs=[]
 for ds in DS:
  for arm,folder in [('LOO_INFLUENCE','L3_TEN_CANDIDATES100_20261021'),('NO_SOC','SOC_ATTRIBUTION100_20261020'),('CAPACITY','SOC_ATTRIBUTION100_20261020')]:
   for seed in range(3):refs.append(json.loads((ROOT/folder/'results'/ds/arm/('seed%d'%seed)/'result.json').read_text()))
 rows=[];means=[];contrasts=[];classes=[];tail=[];leads=[]
 for r in records+refs:rows.append(dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'],**r['validation']['100']))
 for r in records:
  with np.load(HERE/'results'/r['dataset']/r['arm']/('seed%d'%r['seed'])/'validation_epoch100.npz') as z:ps=z['positive'].astype(np.float64);ns=z['negative'].astype(np.float64)
  classes.append(dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'],positive_ce=float(np.logaddexp(0.,-ps).mean()),negative_ce=float(np.logaddexp(0.,ns).mean())))
 def controls(name):return ['LOO_INFLUENCE','LOO_DUP','RESPONSE_GENERIC',f.CONTROLS[name]]+(['GEOMETRY_GENERIC'] if name=='DIRECTIONAL_LEVERAGE' else ['TAYLOR_LINEAR'] if name=='TAYLOR_REMAINDER' else ['RAW_FOUR'] if name=='CROSS_SELF_CANCELLATION' else ['OLD_EGO'] if name=='EGO_INFLUENCE' else ['DEGREE_COHERENCE'] if name=='PROVENANCE_INFLUENCE' else [])
 for ds in DS:
  for arm in f.ARMS+['LOO_INFLUENCE','NO_SOC','CAPACITY']:
   rr=[r for r in rows if r['dataset']==ds and r['arm']==arm];means.append(dict(dataset=ds,arm=arm,**{m:statistics.mean(r[m] for r in rr) for m in METRICS},**{m+'_sd':statistics.stdev(r[m] for r in rr) for m in METRICS}))
  for name in f.NAMES:
   aa={r['seed']:r for r in rows if r['dataset']==ds and r['arm']==name};scoped=[]
   for ctrl in controls(name)+['NO_SOC','CAPACITY']:
    bb={r['seed']:r for r in rows if r['dataset']==ds and r['arm']==ctrl}
    for m in METRICS:
     dd=[aa[s][m]-bb[s][m] for s in range(3)];contrasts.append(dict(dataset=ds,candidate=name,control=ctrl,metric=m,delta=statistics.mean(dd),wins=sum(x<0 if m=='ce' else x>0 for x in dd),seed0=dd[0],seed1=dd[1],seed2=dd[2]))
     a=[r for r in records if r['dataset']==ds and r['arm']==name];b=[r for r in records+refs if r['dataset']==ds and r['arm']==ctrl];am={r['seed']:statistics.mean(r['validation'][str(e)][m] for e in range(50,101,10)) for r in a};bm={r['seed']:statistics.mean(r['validation'][str(e)][m] for e in range(50,101,10)) for r in b};td=[am[s]-bm[s] for s in range(3)];tail.append(dict(dataset=ds,candidate=name,control=ctrl,metric=m,delta=statistics.mean(td),wins=sum(x<0 if m=='ce' else x>0 for x in td),seed0=td[0],seed1=td[1],seed2=td[2]))
   for m in METRICS:
    cc={z['control']:z for z in contrasts if z['dataset']==ds and z['candidate']==name and z['metric']==m};good=lambda z:(z['delta']<0 if m=='ce' else z['delta']>0) and z['wins']>=2
    if good(cc['LOO_INFLUENCE']):scoped.append(dict(metric=m,versus_loo=cc['LOO_INFLUENCE'],all_matched_controls_positive=all(good(cc[z]) for z in controls(name))))
   leads.append(dict(dataset=ds,candidate=name,scoped_leads=scoped,mechanism='UNRESOLVED_UNTIL_COVERAGE_AND_CONTROLS_REVIEW',novelty='NOT_CONFIRMED',selection_bias='10 candidates on reused validation; not independent confirmation'))
 def csvout(name,data):
  with (HERE/'reports'/name).open('w',newline='') as z:w=csv.DictWriter(z,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
 for name,data in [('ALL_PER_SEED.csv',rows),('ALL_MEAN_SD.csv',means),('PAIRED_CONTRASTS.csv',contrasts),('TAIL50_100_PAIRED.csv',tail),('CLASS_CE.csv',classes)]:csvout(name,data)
 write(HERE/'reports/ALL_RESULTS_AND_REFERENCES.json',dict(results=records,references=refs,test_opened=False));write(HERE/'reports/UNIFIED_CANDIDATE_REVIEW.json',dict(candidates=leads,test_opened=False,no_automatic_novelty_claim=True))
 (HERE/'reports/FINAL_REPORT.md').write_text('# LOO ten-candidate fixed100 screen\n\nAll243 new fits complete. All10 candidates and17 controls are reported across3 datasets and3 seeds;27 historical references reused. Primary checkpoint100; fixed50–100 tail reported separately. MRR,Hits@10,Hits@20,CE,AUC,AP and class-specific CE retained. Read ALL_MEAN_SD.csv, PAIRED_CONTRASTS.csv and UNIFIED_CANDIDATE_REVIEW.json. Any scoped gain is exploratory until mechanism and literature review; no novelty inferred from performance. No test, no new split, no plots or manuscript change. Stop for research review.\n')
def main():
 for name in ['logs','reports','cache','results','smoke']:(HERE/name).mkdir(exist_ok=True)
 if not (HERE/'reports/TOY_SANITY.json').exists():
  with (HERE/'logs/TOY_SANITY.log').open('a') as z:assert subprocess.call([sys.executable,str(HERE/'sanity.py')],stdout=z,stderr=subprocess.STDOUT,cwd=str(ROOT))==0,'TOY_FAILED'
 for ds in DS:run(['prepare','--dataset',ds],'PREPARE_'+ds,True)
 if not (HERE/'reports/PREFLIGHT_COMPLETE.json').exists():
  for arm in f.NAMES+['RAW_FOUR','RESPONSE_GENERIC','LOO_DUP']:run(['smoke','--dataset','cora','--arm',arm],'SMOKE_'+arm)
  run(['smoke','--dataset','pubmed','--arm','MATCHED_REPLACEMENT'],'SMOKE_pubmed_replacement');write(HERE/'reports/PREFLIGHT_COMPLETE.json',dict(state='PASS',new_exactness_tests=True,gradient_smokes=14,matched_new_parameters=33,epochs=100,candidates=10,new_runs=243,test_opened=False))
 queue();summarize();write(HERE/'STATUS.json',dict(state='COMPLETE',completed=243,total=243,candidate_trajectories=90,mechanism_control_trajectories=90,generic_control_trajectories=63,reused_references=27,epochs=100,test_opened=False,next_step='UNIFIED_RESEARCH_REVIEW'))
if __name__=='__main__':
 try:main()
 except Exception:write(HERE/'STATUS.json',dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
