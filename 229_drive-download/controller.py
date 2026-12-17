import csv,json,os,shutil,statistics,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;ARMS=['WITNESS','LINEAR_PAIR','FOUR_LME','SHUFFLED_AXES'];DS=['cora','citeseer']
def write(p,d):
 tmp=p.with_name(p.name+'.tmp');tmp.write_text(json.dumps(d,indent=2));os.replace(tmp,p)
def runone(args,name):
 with (HERE/'logs'/(name+'.log')).open('a') as f:
  p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py')]+args,cwd=str(ROOT),stdout=f,stderr=subprocess.STDOUT);write(HERE/'STATUS.json',dict(state=name,pid=p.pid,test_opened=False));assert p.wait()==0,name+' FAILED'
def queue(jobs,epochs,resume=False):
 active=[];last=0;total=len(jobs);phase='screen' if epochs==20 else 'confirm'
 while jobs or active:
  for x in tuple(active):
   p,f,ds,arm,seed=x
   if p.poll() is not None:f.close();active.remove(x);assert p.returncode==0,'WORKER_FAILED '+repr((phase,ds,arm,seed))
  free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).splitlines()[0].strip())
  if jobs and len(active)<6 and free>2500 and time.time()-last>8:
   assert shutil.disk_usage(HERE).free>2*2**30,'DISK_RESERVE'
   ds,arm,seed=jobs.pop(0);f=(HERE/'logs'/('%s_%s_%s_seed%d.log'%(phase,ds,arm,seed))).open('a');args=[sys.executable,'-u',str(HERE/'runner.py'),'train','--dataset',ds,'--arm',arm,'--seed',str(seed),'--epochs',str(epochs)]+(['--resume'] if resume else []);p=subprocess.Popen(args,cwd=str(ROOT),stdout=f,stderr=subprocess.STDOUT);active.append((p,f,ds,arm,seed));last=time.time()
  n=len(list((HERE/phase).glob('*/*/*/result.json')));write(HERE/'STATUS.json',dict(state='RUNNING',phase=phase,completed=n,total=total,pending=len(jobs),active=[dict(pid=p.pid,dataset=ds,arm=arm,seed=seed) for p,_,ds,arm,seed in active],test_opened=False));time.sleep(3)
def ref(ds,arm,seed):return json.loads((ROOT/'SOC_ATTRIBUTION100_20261020/results'/ds/arm/('seed%d'%seed)/'result.json').read_text())
def decision():
 decisions=[];go=[]
 for ds in DS:
  candidates={s:json.loads((HERE/'screen'/ds/'WITNESS'/('seed%d'%s)/'result.json').read_text()) for s in range(3)};comparisons=[];qualifying=[]
  for m in ['mrr','hits10','hits20','ce','auc','ap']:
   ok=True
   for arm in ['NO_SOC','CAPACITY']:
    delta=[candidates[s]['validation']['20'][m]-ref(ds,arm,s)['validation']['20'][m] for s in range(3)];wins=sum(x<0 if m=='ce' else x>0 for x in delta);mean=statistics.mean(delta);comparisons.append(dict(metric=m,control=arm,mean_delta=mean,wins=wins,deltas=delta));ok=ok and wins>=2 and (mean<0 if m=='ce' else mean>0)
   if ok:qualifying.append(m)
  if qualifying:go.append(ds)
  decisions.append(dict(dataset=ds,promote=bool(qualifying),qualifying_metrics=qualifying,contrasts=comparisons,rule='same metric positive mean and >=2/3wins vs BOTH frozen NO_SOC and CAPACITY; no all-metric or significance requirement'))
 write(HERE/'reports/SCREEN_DECISION.json',dict(decisions=decisions,promoted_datasets=go,protocol='exploratory20epoch screen then same-trajectory100epoch continuation only; no temperature sweep',test_opened=False));return go
def summarize(phase,ep):
 rows=[];contrasts=[]
 for p in (HERE/phase).glob('*/*/*/result.json'):
  r=json.loads(p.read_text());rows.append(dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'],epoch=ep,**r['validation'][str(ep)]))
 for ds in sorted(set(r['dataset'] for r in rows)):
  for arm in ['NO_SOC','CAPACITY']:
   for seed in range(3):rows.append(dict(dataset=ds,arm=arm,seed=seed,epoch=ep,**ref(ds,arm,seed)['validation'][str(ep)]))
  aa={r['seed']:r for r in rows if r['dataset']==ds and r['arm']=='WITNESS'}
  for arm in ['NO_SOC','CAPACITY','LINEAR_PAIR','FOUR_LME','SHUFFLED_AXES']:
   bb={r['seed']:r for r in rows if r['dataset']==ds and r['arm']==arm}
   for m in ['mrr','hits10','hits20','ce','auc','ap']:
    d=[aa[s][m]-bb[s][m] for s in range(3)];contrasts.append(dict(dataset=ds,control=arm,metric=m,mean_delta=statistics.mean(d),wins=sum(x<0 if m=='ce' else x>0 for x in d),deltas=d))
 if rows:
  with (HERE/'reports'/(phase.upper()+'_PER_SEED.csv')).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 write(HERE/'reports'/(phase.upper()+'_CONTRASTS.json'),dict(epoch=ep,paired=contrasts,test_opened=False))
def main():
 for name in ['cache','logs','reports','smoke','screen','confirm']:(HERE/name).mkdir(exist_ok=True)
 with (HERE/'logs/sanity.log').open('a') as f:
  p=subprocess.Popen([sys.executable,'-u',str(HERE/'sanity.py')],stdout=f,stderr=subprocess.STDOUT,cwd=str(ROOT));assert p.wait()==0,'SANITY_FAILED'
 for ds in DS:runone(['prepare','--dataset',ds],'PREPARE_'+ds)
 for arm in ARMS:runone(['smoke','--dataset','cora','--arm',arm],'SMOKE_'+arm)
 write(HERE/'reports/PREFLIGHT_COMPLETE.json',dict(state='PASS',exact_features=True,actual_gradients=4,test_opened=False))
 queue([(ds,a,s) for s in range(3) for ds in DS for a in ARMS],20);summarize('screen',20);promoted=decision()
 if promoted:queue([(ds,a,s) for s in range(3) for ds in promoted for a in ARMS],100,True);summarize('confirm',100)
 write(HERE/'STATUS.json',dict(state='COMPLETE',screen_completed=24,screen_total=24,promoted_datasets=promoted,confirm_completed=len(promoted)*12,confirm_total=len(promoted)*12,test_opened=False,next_step='REVIEW_FIXED_CANDIDATE_NO_AUTO_NEW_VARIANT_OR_TEMPERATURE_RESCUE'))
if __name__=='__main__':
 try:main()
 except Exception:write(HERE/'STATUS.json',dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
