import csv,json,os,statistics,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def write(p,d):
 t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(d,indent=2));os.replace(t,p)
def summary():
 records=[json.loads(p.read_text()) for p in (HERE/'results').glob('*/*/*/result.json')];rows=[];means=[];pairs=[]
 for r in records:
  for mode,m in r['metrics'].items():rows.append(dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'],mode=mode,**m))
 for ds in ['cora','citeseer']:
  for arm in ['WITNESS','FOUR_LME']:
   rr=[r for r in records if r['dataset']==ds and r['arm']==arm]
   if len(rr)!=3:continue
   for mode in ['FULL','BRANCH_OFF','TRAIN_MEAN','CONDITIONAL_SHUFFLE']:
    v=dict(dataset=ds,arm=arm,mode=mode,n=3)
    for m in rr[0]['metrics'][mode]:v[m+'_mean']=statistics.mean(r['metrics'][mode][m] for r in rr);v[m+'_sd']=statistics.stdev(r['metrics'][mode][m] for r in rr)
    means.append(v)
   for control in ['BRANCH_OFF','TRAIN_MEAN','CONDITIONAL_SHUFFLE']:
    for m in rr[0]['metrics']['FULL']:
     delta=[r['metrics']['FULL'][m]-r['metrics'][control][m] for r in sorted(rr,key=lambda r:r['seed'])];pairs.append(dict(dataset=ds,arm=arm,control=control,metric=m,mean_delta=statistics.mean(delta),wins=sum(x<0 if m=='ce' else x>0 for x in delta),deltas=delta))
 if rows:
  with (HERE/'reports/ALL_PER_SEED.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 write(HERE/'reports/SUMMARY.json',dict(mean_sd=means,paired=pairs,completed=len(records),new_training=False,test_opened=False))
def main():
 for n in ['results','reports','logs']:(HERE/n).mkdir(exist_ok=True)
 jobs=[(d,a,s) for s in range(3) for d in ['cora','citeseer'] for a in ['WITNESS','FOUR_LME']];active=[];last=0
 while jobs or active:
  for x in tuple(active):
   p,f,d,a,s=x
   if p.poll() is not None:f.close();active.remove(x);assert p.returncode==0,'WORKER_FAILED '+repr((d,a,s))
  free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).splitlines()[0].strip())
  if jobs and len(active)<4 and free>3000 and time.time()-last>3:
   d,a,s=jobs.pop(0);f=(HERE/'logs'/('%s_%s_seed%d.log'%(d,a,s))).open('a');p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'--dataset',d,'--arm',a,'--seed',str(s)],cwd=str(HERE.parent),stdout=f,stderr=subprocess.STDOUT);active.append((p,f,d,a,s));last=time.time()
  n=len(list((HERE/'results').glob('*/*/*/result.json')));write(HERE/'STATUS.json',dict(state='RUNNING',completed=n,total=12,pending=len(jobs),active=[dict(pid=p.pid,dataset=d,arm=a,seed=s) for p,_,d,a,s in active],new_training=False,test_opened=False));time.sleep(2)
 summary();write(HERE/'STATUS.json',dict(state='COMPLETE',completed=12,total=12,intervention_score_sets=48,new_training=False,new_optimizer_steps=0,test_opened=False,next_step='INTERPRET_DIRECT_BRANCH_AND_TRAINED_HOST_DIFFERENCES_NO_AUTO_NEW_CANDIDATE'))
if __name__=='__main__':
 try:main()
 except Exception:write(HERE/'STATUS.json',dict(state='FAILED',error=traceback.format_exc(),new_training=False,test_opened=False));raise
