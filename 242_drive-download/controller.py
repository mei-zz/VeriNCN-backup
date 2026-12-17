import csv,json,os,shutil,statistics,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
def write(p,d):
 t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(d,indent=2));os.replace(t,p)
def runone(args,name):
 with (HERE/'logs'/(name+'.log')).open('a') as f:
  p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py')]+args,cwd=str(ROOT),stdout=f,stderr=subprocess.STDOUT);write(HERE/'STATUS.json',dict(state=name,pid=p.pid,test_opened=False));assert p.wait()==0,name+' FAILED'
def references():
 rr=[]
 for arm in ['NO_SOC','CAPACITY','SOC','NCNC','BUDDY']:
  for seed in range(3):
   task='SOC_ATTRIBUTION100_20261020' if arm in ['NO_SOC','CAPACITY'] else 'SOC_EXTERNAL_LONG100_20261020';p=ROOT/task/'results/pubmed'/arm/('seed%d'%seed)/'result.json';r=json.loads(p.read_text());assert r['state']=='COMPLETE' and r['epochs']==100 and not r['test_opened'];rr.append(dict(path=str(p),record=r))
 write(HERE/'reports/REFERENCE_RESULTS.json',dict(primary_reused=6,additional_context=9,retrained=False,records=rr,test_opened=False));return [r['record'] for r in rr]
def summarize():
 rr=references()+[json.loads(p.read_text()) for p in (HERE/'confirm/pubmed').glob('*/*/result.json')];rows=[];means=[];pairs=[]
 for r in rr:
  for ep,m in r['validation'].items():rows.append(dict(dataset='pubmed',arm=r['arm'],seed=r['seed'],epoch=int(ep),**m))
 for ep in [5,10,20,30,40,50,60,70,80,90,100]:
  for arm in ['WITNESS','FOUR_LME','NO_SOC','CAPACITY','SOC','NCNC','BUDDY']:
   r=[r for r in rows if r['arm']==arm and r['epoch']==ep]
   if len(r)!=3:continue
   d=dict(dataset='pubmed',arm=arm,epoch=ep,n=3)
   for m in ['mrr','hits10','hits20','ce','auc','ap']:d[m+'_mean']=statistics.mean(x[m] for x in r);d[m+'_sd']=statistics.stdev(x[m] for x in r)
   means.append(d)
  aa={r['seed']:r for r in rows if r['arm']=='WITNESS' and r['epoch']==ep}
  if sorted(aa)!=[0,1,2]:continue
  for arm in ['FOUR_LME','NO_SOC','CAPACITY','SOC','NCNC','BUDDY']:
   bb={r['seed']:r for r in rows if r['arm']==arm and r['epoch']==ep}
   if sorted(bb)!=[0,1,2]:continue
   for m in ['mrr','hits10','hits20','ce','auc','ap']:
    d=[aa[s][m]-bb[s][m] for s in range(3)];pairs.append(dict(epoch=ep,control=arm,metric=m,mean_delta=statistics.mean(d),wins=sum(x<0 if m=='ce' else x>0 for x in d),deltas=d))
 with (HERE/'reports/ALL_PER_SEED_VALIDATION.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 write(HERE/'reports/SUMMARY.json',dict(mean_sd=means,paired=pairs,primary_epoch=100,new_completed=len(rr)-15,reused_primary=6,reused_context=9,test_opened=False))
def main():
 for n in ['cache','logs','reports','smoke','confirm']:(HERE/n).mkdir(exist_ok=True)
 assert shutil.disk_usage(HERE).free>2*2**30+600*2**20
 references();runone(['prepare'],'PREPARE_PUBMED')
 for arm in ['WITNESS','FOUR_LME']:runone(['smoke','--arm',arm],'SMOKE_'+arm)
 write(HERE/'reports/PREFLIGHT_COMPLETE.json',dict(state='PASS',actual_gradient_smokes=2,formula_unchanged=True,test_opened=False))
 jobs=[(arm,s) for s in range(3) for arm in ['WITNESS','FOUR_LME']];active=[];last=0
 while jobs or active:
  for x in tuple(active):
   p,f,arm,seed=x
   if p.poll() is not None:f.close();active.remove(x);assert p.returncode==0,'WORKER_FAILED '+arm+str(seed)
  free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).splitlines()[0].strip())
  if jobs and len(active)<4 and free>3500 and time.time()-last>12:
   assert shutil.disk_usage(HERE).free>2*2**30,'DISK_RESERVE'
   arm,seed=jobs.pop(0);f=(HERE/'logs'/('%s_seed%d.log'%(arm,seed))).open('a');p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'train','--arm',arm,'--seed',str(seed)],cwd=str(ROOT),stdout=f,stderr=subprocess.STDOUT);active.append((p,f,arm,seed));last=time.time()
  n=len(list((HERE/'confirm/pubmed').glob('*/*/result.json')));write(HERE/'STATUS.json',dict(state='RUNNING',completed=n,total=6,pending=len(jobs),active=[dict(pid=p.pid,arm=arm,seed=seed) for p,_,arm,seed in active],epochs=100,test_opened=False));time.sleep(4)
 summarize();write(HERE/'STATUS.json',dict(state='COMPLETE',completed=6,total=6,reused_primary=6,reused_context=9,test_opened=False,next_step='FREEZE_SCOPE_AND_REVIEW_NO_NEW_FORMULA_OR_COLLAB_RESCUE'))
if __name__=='__main__':
 try:main()
 except Exception:write(HERE/'STATUS.json',dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
