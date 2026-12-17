import csv,json,os,shutil,statistics,subprocess,sys,time,traceback
from pathlib import Path
import numpy as np
import feature_ops as f
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;DS=['cora','pubmed','citeseer'];NAMES=f.NAMES;ARMS=NAMES+[z+'__SHUFFLE' for z in NAMES]+['COMMON_FOUR','METRIC_GENERIC','COV_GENERIC','BRIDGE_GENERIC'];METRICS=['mrr','hits10','hits20','ce','auc','ap']
def write(p,d):
 t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(d,indent=2));os.replace(t,p)
def run(args,name,prep=False):
 env=os.environ.copy()
 if prep:env['NUMBA_NUM_THREADS']='20'
 with (HERE/'logs'/(name+'.log')).open('a') as z:
  p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py')]+args,stdout=z,stderr=subprocess.STDOUT,cwd=str(ROOT),env=env);write(HERE/'STATUS.json',dict(state=name,pid=p.pid,test_opened=False));assert p.wait()==0,name+' FAILED'
def queue():
 jobs=[(ds,arm,s) for s in range(3) for ds in DS for arm in ARMS if not (HERE/'results'/ds/arm/('seed%d'%s)/'result.json').is_file()];active=[];last=0
 while jobs or active:
  for item in tuple(active):
   p,z,ds,arm,s=item
   if p.poll() is not None:z.close();active.remove(item);assert p.returncode==0,'WORKER_FAILED '+repr((ds,arm,s))
  free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).splitlines()[0])
  if jobs and len(active)<5 and free>3500 and time.time()-last>7:
   assert shutil.disk_usage(HERE).free>2*2**30,'DISK_RESERVE';ds,arm,s=jobs.pop(0);z=(HERE/'logs'/('%s_%s_seed%d.log'%(ds,arm,s))).open('a');p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'train','--dataset',ds,'--arm',arm,'--seed',str(s)],stdout=z,stderr=subprocess.STDOUT,cwd=str(ROOT));active.append((p,z,ds,arm,s));last=time.time()
  write(HERE/'STATUS.json',dict(state='RUNNING',completed=len(list((HERE/'results').glob('*/*/*/result.json'))),total=216,pending=len(jobs),active=[dict(pid=p.pid,dataset=ds,arm=arm,seed=s) for p,z,ds,arm,s in active],epochs=100,test_opened=False));time.sleep(3)
def summarize():
 records=[json.loads(p.read_text()) for p in (HERE/'results').glob('*/*/*/result.json')];assert len(records)==216;refs=[];rows=[];meanrows=[];contrast=[];rankings=[];classes=[]
 for ds in DS:
  for arm in ['NO_SOC','CAPACITY']:
   for s in range(3):refs.append(json.loads((ROOT/'SOC_ATTRIBUTION100_20261020/results'/ds/arm/('seed%d'%s)/'result.json').read_text()))
 for r in records+refs:rows.append(dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'],**r['validation']['100']))
 for r in records:
  p=HERE/'results'/r['dataset']/r['arm']/('seed%d'%r['seed'])/'validation_epoch100.npz'
  with np.load(p) as z:ps=z['positive'].astype(np.float64);ns=z['negative'].astype(np.float64)
  classes.append(dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'],positive_ce=float(np.logaddexp(0.,-ps).mean()),negative_ce=float(np.logaddexp(0.,ns).mean())))
 for ds in DS:
  for arm in ARMS+['NO_SOC','CAPACITY']:
   rr=[r for r in rows if r['dataset']==ds and r['arm']==arm];meanrows.append(dict(dataset=ds,arm=arm,**{m:statistics.mean(r[m] for r in rr) for m in METRICS},**{m+'_sd':statistics.stdev(r[m] for r in rr) for m in METRICS}))
  ready=json.loads((HERE/'cache'/ds/'READY.json').read_text())
  for name in NAMES:
   aa={r['seed']:r for r in rows if r['dataset']==ds and r['arm']==name};controls=['NO_SOC','CAPACITY','COMMON_FOUR',name+'__SHUFFLE']+(['METRIC_GENERIC'] if name=='IDENTITY_RESIDUAL_METRIC' else ['COV_GENERIC'] if name=='ENDPOINT_COV_EXCESS' else ['BRIDGE_GENERIC'] if name=='CROSS_BRANCH_EXCESS' else [])
   for arm in controls:
    bb={r['seed']:r for r in rows if r['dataset']==ds and r['arm']==arm}
    for m in METRICS:
     dd=[aa[s][m]-bb[s][m] for s in range(3)];contrast.append(dict(dataset=ds,candidate=name,control=arm,metric=m,delta=statistics.mean(dd),wins=sum(x<0 if m=='ce' else x>0 for x in dd),seed0=dd[0],seed1=dd[1],seed2=dd[2]))
   qualified=[];supported=[]
   for m in ['mrr','hits10','auc','ap']:
    cc={r['control']:r for r in contrast if r['dataset']==ds and r['candidate']==name and r['metric']==m}
    if all(cc[arm]['delta']>0 and cc[arm]['wins']>=2 for arm in ['NO_SOC','CAPACITY']):
     qualified.append(m)
     if all(cc[arm]['delta']>0 and cc[arm]['wins']>=2 for arm in controls):supported.append(m)
   rankings.append(dict(dataset=ds,candidate=name,performance_lead_metrics=qualified,matched_control_lead_metrics=supported,mechanism_status='EXPLORATORY_CONTROL_LEAD' if supported else 'UNRESOLVED',diagnostics=ready['splits']['valid']['candidate_diagnostics'][name],selection_bias='ten-candidate screen on reused validation, not independent proof or novelty guarantee'))
 def csvout(name,data):
  with (HERE/'reports'/name).open('w',newline='') as z:w=csv.DictWriter(z,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
 csvout('ALL_PER_SEED.csv',rows);csvout('ALL_MEAN_SD.csv',meanrows);csvout('PAIRED_CONTRASTS.csv',contrast);csvout('CLASS_CE.csv',classes);write(HERE/'reports/ALL_RESULTS_AND_REFERENCES.json',dict(results=records,references=refs,test_opened=False));write(HERE/'reports/UNIFIED_CANDIDATE_REVIEW.json',dict(candidates=rankings,no_automatic_paper_claim=True,test_opened=False))
 lines=['# Ten-candidate fixed100 exploratory screen','', 'All216newfits complete;10candidates,10correspondence controls,4genericcontrols,3datasets,3seeds.18original/CAPACITY references reused. All candidates reported. No test, fixed100 runs, no plots or manuscript updates.','', '|Dataset|Candidate|MRR|vs original|vs CAPACITY|vs shuffle|','|---|---|---:|---:|---:|---:|']
 for ds in DS:
  for name in NAMES:
   val=next(r['mrr'] for r in meanrows if r['dataset']==ds and r['arm']==name);cc={r['control']:r['delta'] for r in contrast if r['dataset']==ds and r['candidate']==name and r['metric']=='mrr'};lines.append('|%s|%s|%.6f|%+.6f|%+.6f|%+.6f|'%(ds,name,val,cc['NO_SOC'],cc['CAPACITY'],cc[name+'__SHUFFLE']))
 lines+=['','Read UNIFIED_CANDIDATE_REVIEW.json for scoped secondary leads. Performance does not establish mechanism or novelty;candidate screening introduces selection bias. Check actual support/feature change, positive-class CE and targeted mechanism controls before promoting any paper contribution. Do not select on test. No new candidate auto-starts.'];(HERE/'reports/FINAL_REPORT.md').write_text('\n'.join(lines))
def main():
 for name in ['logs','reports','cache','results','smoke']:(HERE/name).mkdir(exist_ok=True)
 for ds in DS:
  ready=HERE/'cache'/ds/'READY.json';assert ready.exists() and json.loads(ready.read_text())['state']=='COMPLETE'
 if not (HERE/'reports/PREFLIGHT_COMPLETE.json').is_file():
  for arm in ['SIGNED_COORD','IDENTITY_RESIDUAL_METRIC','COMMON_FOUR','METRIC_GENERIC','COV_GENERIC','BRIDGE_GENERIC']:run(['smoke','--dataset','cora','--arm',arm],'SMOKE_'+arm)
  run(['smoke','--dataset','pubmed','--arm','IDENTITY_RESIDUAL_METRIC'],'SMOKE_pubmed_metric')
 write(HERE/'reports/PREFLIGHT_COMPLETE.json',dict(state='PASS',feature_toy_exactness_reused_from_parent=True,gradient_smokes=7,epochs=100,candidates=10,test_opened=False));queue();summarize();write(HERE/'STATUS.json',dict(state='COMPLETE',completed=216,total=216,candidate_trajectories=90,correspondence_control_trajectories=90,generic_control_trajectories=36,reused_references=18,epochs=100,test_opened=False,next_step='UNIFIED_REVIEW_WAIT_FOR_RESEARCH_REVIEW'))
if __name__=='__main__':
 try:main()
 except Exception:write(HERE/'STATUS.json',dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
