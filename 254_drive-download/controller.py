"""Sixty finite new fits, twelve immutable SOC references; no auto extension."""
import csv,json,os,shutil,statistics,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;ARMS=['NO_SOC','CAPACITY','SHUFFLED_AXES','FOUR_MOMENT_MLP','VARIANCE_MAG'];DS=['cora','pubmed','citeseer','collab']
def write(p,d):
 t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(d,indent=2,allow_nan=False));os.replace(t,p)
def command(args,name):
 with (HERE/'logs'/(name+'.log')).open('a') as f:
  p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py')]+args,cwd=str(ROOT),stdout=f,stderr=subprocess.STDOUT);write(HERE/'STATUS.json',dict(state=name,pid=p.pid,test_opened=False));assert p.wait()==0,name+' FAILED'
def references():
 rr=[]
 for ds in DS:
  for seed in range(3):
   p=ROOT/'SOC_EXTERNAL_LONG100_20261020/results'/ds/'SOC'/('seed%d'%seed)/'result.json';r=json.loads(p.read_text());assert r['state']=='COMPLETE' and r['epochs']==100 and not r['test_opened'];rr.append(dict(path=str(p),record=r))
 write(HERE/'reports/REFERENCE_RESULTS.json',dict(reference_task='SOC_EXTERNAL_LONG100_20261020',count=12,retrained=False,results=rr,test_opened=False));return [r['record'] for r in rr]
def summarize():
 records=references()+[json.loads(p.read_text()) for p in (HERE/'results').glob('*/*/*/result.json')];rows=[]
 for r in records:
  for ep,m in r['validation'].items():rows.append(dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'],epoch=int(ep),**m))
 names=['dataset','arm','seed','epoch']+sorted(set().union(*(r.keys() for r in rows))-{'dataset','arm','seed','epoch'})
 with (HERE/'reports/ALL_PER_SEED_VALIDATION.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=names);w.writeheader();w.writerows(rows)
 means=[];pairs=[]
 for ds in DS:
  for ep in [5,10,20,30,40,50,60,70,80,90,100]:
   for arm in ['SOC']+ARMS:
    rr=[r for r in rows if r['dataset']==ds and r['epoch']==ep and r['arm']==arm]
    if len(rr)!=3:continue
    d=dict(dataset=ds,arm=arm,epoch=ep,n=3)
    for m in rr[0]:
     if m not in ['dataset','arm','seed','epoch']:d[m+'_mean']=statistics.mean(r[m] for r in rr);d[m+'_sd']=statistics.stdev(r[m] for r in rr)
    means.append(d)
   aa={r['seed']:r for r in rows if r['dataset']==ds and r['epoch']==ep and r['arm']=='SOC'}
   for arm in ARMS:
    bb={r['seed']:r for r in rows if r['dataset']==ds and r['epoch']==ep and r['arm']==arm}
    if sorted(bb)!=[0,1,2]:continue
    for m in aa[0]:
     if m in ['dataset','arm','seed','epoch']:continue
     dd=[aa[s][m]-bb[s][m] for s in range(3)];pairs.append(dict(dataset=ds,epoch=ep,comparison='SOC-'+arm,metric=m,mean_delta=statistics.mean(dd),wins=sum(x<0 if m=='ce' else x>0 for x in dd),ties=sum(x==0 for x in dd),deltas=dd))
 write(HERE/'reports/SUMMARY.json',dict(mean_sd=means,paired_contrasts=pairs,new_completed=len(records)-12,reused=12,primary_epoch=100,test_opened=False))
def main():
 for name in ['logs','results','reports','cache','smoke']:(HERE/name).mkdir(exist_ok=True)
 assert shutil.disk_usage(HERE).free>4*2**30
 references()
 for ds in ['cora','citeseer','pubmed','collab']:command(['prepare','--dataset',ds],'PREPARE_'+ds)
 for ds in ['cora','collab']:
  for arm in ARMS:command(['smoke','--dataset',ds,'--arm',arm],'SMOKE_'+ds+'_'+arm)
 write(HERE/'reports/PREFLIGHT_COMPLETE.json',dict(state='PASS',new_arms=5,real_gradient_smokes=10,reference_initial_host_match=True,test_opened=False))
 jobs=[(ds,arm,seed) for seed in range(3) for ds in ['collab','cora','citeseer','pubmed'] for arm in ARMS];active=[];last_launch=0;last_summary=0
 while jobs or active:
  for item in tuple(active):
   p,f,ds,arm,seed=item
   if p.poll() is not None:f.close();active.remove(item);assert p.returncode==0,'WORKER_FAILED '+repr((ds,arm,seed))
  free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).splitlines()[0].strip())
  if jobs and len(active)<4 and time.time()-last_launch>15:
   choices=[(i,x) for i,x in enumerate(jobs) if (x[0]!='collab' or sum(z[2]=='collab' for z in active)<2) and free>(6500 if x[0]=='collab' else 4000)]
   if choices:
    assert shutil.disk_usage(HERE).free>2*2**30,'DISK_RESERVE'
    i,(ds,arm,seed)=choices[0];jobs.pop(i);f=(HERE/'logs'/('%s_%s_seed%d.log'%(ds,arm,seed))).open('a');p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'train','--dataset',ds,'--arm',arm,'--seed',str(seed)],cwd=str(ROOT),stdout=f,stderr=subprocess.STDOUT);active.append((p,f,ds,arm,seed));last_launch=time.time()
  n=len(list((HERE/'results').glob('*/*/*/result.json')));write(HERE/'STATUS.json',dict(state='RUNNING',completed=n,total=60,reused_SOC=12,pending=len(jobs),active=[dict(pid=p.pid,dataset=ds,arm=arm,seed=seed) for p,_,ds,arm,seed in active],free_gpu_mib=free,test_opened=False))
  if time.time()-last_summary>120:summarize();last_summary=time.time()
  time.sleep(5)
 summarize();write(HERE/'STATUS.json',dict(state='COMPLETE',completed=60,total=60,reused_SOC=12,combined=72,test_opened=False,next_step='COMPONENT_CLAIM_FREEZE_REVIEW_NO_AUTOMATIC_RESCUE_OR_NEW_VARIANT'))
if __name__=='__main__':
 try:main()
 except Exception:write(HERE/'STATUS.json',dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
