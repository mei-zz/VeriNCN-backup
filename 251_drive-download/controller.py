import csv,json,os,shutil,statistics,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
ARMS=['NO_SOC','CAPACITY','ROLE','RAW_ROLE','ROLE_SHUFFLE'];DS=['cora','pubmed','citeseer'];METRICS=['mrr','hits10','hits20','ce','auc','ap'];TAIL=[150,160,170,180,190,200]
def write(p,d):
 t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(d,indent=2));os.replace(t,p)
def run(args,name,prepare=False):
 env=os.environ.copy()
 if prepare:env['NUMBA_NUM_THREADS']='20'
 with (HERE/'logs'/(name+'.log')).open('a') as log:
  p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py')]+args,stdout=log,stderr=subprocess.STDOUT,cwd=str(ROOT),env=env);write(HERE/'STATUS.json',dict(state=name,pid=p.pid,test_opened=False));assert p.wait()==0,name+' FAILED'
def summarize():
 records=[json.loads(p.read_text()) for p in (HERE/'results').glob('*/*/*/result.json')];rows=[];contrasts=[]
 for r in records:
  for ep in [100,200]:rows.append(dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'],epoch=ep,**r['validation'][str(ep)]))
  rows.append(dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'],epoch='tail150-200',**{m:statistics.mean(r['validation'][str(ep)][m] for ep in TAIL) for m in METRICS}))
 for ds in DS:
  for ep in [100,200,'tail150-200']:
   aa={r['seed']:r for r in rows if r['dataset']==ds and r['epoch']==ep and r['arm']=='ROLE'}
   for arm in ['NO_SOC','CAPACITY','RAW_ROLE','ROLE_SHUFFLE']:
    bb={r['seed']:r for r in rows if r['dataset']==ds and r['epoch']==ep and r['arm']==arm}
    for m in METRICS:
     dd=[aa[s][m]-bb[s][m] for s in range(3)];contrasts.append(dict(dataset=ds,epoch=ep,control=arm,metric=m,mean_delta=statistics.mean(dd),wins=sum(d<0 if m=='ce' else d>0 for d in dd),deltas=dd))
 with (HERE/'reports/PER_SEED.csv').open('w',newline='') as z:w=csv.DictWriter(z,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 write(HERE/'reports/PAIRED_CONTRASTS.json',dict(contrasts=contrasts,tail_is_one_mean_per_seed_not_six_replicates=True,test_opened=False))
 write(HERE/'reports/ALL_RESULTS.json',dict(results=records,test_opened=False))
def main():
 for name in ['logs','reports','cache','smoke','results']:(HERE/name).mkdir(exist_ok=True)
 with (HERE/'logs/sanity.log').open('w') as z:assert subprocess.call([sys.executable,str(HERE/'sanity.py')],stdout=z,stderr=subprocess.STDOUT)==0,'TOY_SANITY_FAILED'
 for ds in DS:run(['prepare','--dataset',ds],'PREPARE_'+ds,True)
 for arm in ARMS:run(['smoke','--dataset','cora','--arm',arm],'SMOKE_'+arm)
 for arm in ['ROLE','CAPACITY']:run(['smoke','--dataset','pubmed','--arm',arm],'SMOKE_pubmed_'+arm)
 write(HERE/'reports/PREFLIGHT_COMPLETE.json',dict(state='PASS',toy_and_real_feature_checks=True,gradient_smokes=7,epochs=200,test_opened=False))
 jobs=[(ds,arm,s) for s in range(3) for ds in DS for arm in ARMS];active=[];last=0
 while jobs or active:
  for item in tuple(active):
   p,z,ds,arm,s=item
   if p.poll() is not None:z.close();active.remove(item);assert p.returncode==0,'WORKER_FAILED '+repr((ds,arm,s))
  free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).splitlines()[0])
  if jobs and len(active)<5 and free>2600 and time.time()-last>7:
   assert shutil.disk_usage(HERE).free>2*2**30,'DISK_RESERVE';ds,arm,s=jobs.pop(0);z=(HERE/'logs'/('%s_%s_seed%d.log'%(ds,arm,s))).open('a');p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'train','--dataset',ds,'--arm',arm,'--seed',str(s)],stdout=z,stderr=subprocess.STDOUT,cwd=str(ROOT));active.append((p,z,ds,arm,s));last=time.time()
  write(HERE/'STATUS.json',dict(state='RUNNING',completed=len(list((HERE/'results').glob('*/*/*/result.json'))),total=45,pending=len(jobs),active=[dict(pid=p.pid,dataset=ds,arm=arm,seed=s) for p,z,ds,arm,s in active],test_opened=False));time.sleep(3)
 summarize();write(HERE/'STATUS.json',dict(state='COMPLETE',completed=45,total=45,epochs=200,test_opened=False,next_step='REVIEW_NO_AUTO_NEW_VARIANT'))
if __name__=='__main__':
 try:main()
 except Exception:write(HERE/'STATUS.json',dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
