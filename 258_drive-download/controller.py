"""Detached bounded queue, finite jobs and automatic validation summaries."""
import csv,json,os,shutil,subprocess,sys,time,traceback,statistics
from pathlib import Path
HERE=Path(__file__).resolve().parent
def write(p,d):
 t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(d,indent=2));os.replace(t,p)
def command(args,name):
 with (HERE/'logs'/(name+'.log')).open('a') as f:
  p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py')]+args,cwd=str(HERE.parent),stdout=f,stderr=subprocess.STDOUT)
  write(HERE/'STATUS.json',dict(state=name,pid=p.pid,test_opened=False))
  assert p.wait()==0,name+' FAILED: inspect logs'
def summary():
 rows=[]
 for p in (HERE/'results').glob('*/*/*/result.json'):
  r=json.loads(p.read_text());assert r['state']=='COMPLETE' and r['epochs']==100 and not r['test_opened']
  for epoch,m in r['validation'].items():rows.append(dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'],epoch=int(epoch),**m))
 if not rows:return
 names=['dataset','arm','seed','epoch']+sorted(set().union(*(r.keys() for r in rows))-{'dataset','arm','seed','epoch'})
 with (HERE/'reports/ALL_PER_SEED_VALIDATION.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=names);w.writeheader();w.writerows(rows)
 means=[];pairs=[]
 for ds in ['cora','pubmed','citeseer','collab']:
  for ep in [5,10,20,30,40,50,60,70,80,90,100]:
   for arm in ['SOC','NCNC','BUDDY']:
    rr=[r for r in rows if r['dataset']==ds and r['epoch']==ep and r['arm']==arm]
    if len(rr)!=3:continue
    d=dict(dataset=ds,arm=arm,epoch=ep,n=3)
    for m in rr[0]:
     if m not in ['dataset','arm','seed','epoch']:d[m+'_mean']=statistics.mean(r[m] for r in rr);d[m+'_sd']=statistics.stdev(r[m] for r in rr)
    means.append(d)
   aa={r['seed']:r for r in rows if r['dataset']==ds and r['epoch']==ep and r['arm']=='SOC'}
   for ref in ['NCNC','BUDDY']:
    bb={r['seed']:r for r in rows if r['dataset']==ds and r['epoch']==ep and r['arm']==ref}
    if sorted(aa)!=[0,1,2] or sorted(bb)!=[0,1,2]:continue
    for m in aa[0]:
     if m in ['dataset','arm','seed','epoch']:continue
     dd=[aa[s][m]-bb[s][m] for s in [0,1,2]]
     pairs.append(dict(dataset=ds,epoch=ep,comparison='SOC-'+ref,metric=m,mean_delta=statistics.mean(dd),wins=sum(x<0 if m=='ce' else x>0 for x in dd),n=3,deltas=dd))
 write(HERE/'reports/SUMMARY.json',dict(mean_sd=means,paired_contrasts=pairs,primary_epoch=100,test_opened=False))
def main():
 for name in ['logs','reports','results','cache','smoke']:(HERE/name).mkdir(exist_ok=True)
 # Exact feature definitions checked on toy graphs, then existing data.
 with (HERE/'logs/sanity.log').open('a') as f:
  p=subprocess.Popen([sys.executable,'-u',str(HERE/'sanity.py')],cwd=str(HERE.parent),stdout=f,stderr=subprocess.STDOUT);assert p.wait()==0,'MOMENT_SANITY_FAILED'
 for ds in ['cora','citeseer','pubmed','collab']:command(['prepare','--dataset',ds],'PREPARE_'+ds)
 for ds in ['cora','collab']:
  for arm in ['SOC','NCNC','BUDDY']:command(['smoke','--dataset',ds,'--arm',arm],'SMOKE_'+ds+'_'+arm)
 write(HERE/'reports/PREFLIGHT_COMPLETE.json',dict(state='PASS',datasets=4,gradient_smokes=6,test_opened=False))
 # Long collab jobs are admitted first; small jobs fill remaining capacity.
 jobs=[(ds,arm,seed) for seed in range(3) for ds in ['collab','cora','citeseer','pubmed'] for arm in ['SOC','NCNC','BUDDY']]
 active=[];last_summary=0;last_launch=0
 while jobs or active:
  for item in tuple(active):
   p,f,ds,arm,seed=item
   if p.poll() is not None:f.close();active.remove(item);assert p.returncode==0,'WORKER_FAILED '+repr((ds,arm,seed))
  free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).splitlines()[0].strip())
  if jobs and len(active)<4 and time.time()-last_launch>15:
   choices=[(i,x) for i,x in enumerate(jobs) if (x[0]!='collab' or sum(z[2]=='collab' for z in active)<2) and free>(6500 if x[0]=='collab' and x[1]=='SOC' else 4500 if x[0]=='collab' else 3000 if x[1]=='BUDDY' else 4000)]
   if choices:
    assert shutil.disk_usage(HERE).free>2*2**30,'DISK_RESERVE'
    i,(ds,arm,seed)=choices[0];jobs.pop(i);f=(HERE/'logs'/('%s_%s_seed%d.log'%(ds,arm,seed))).open('a')
    p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'train','--dataset',ds,'--arm',arm,'--seed',str(seed)],cwd=str(HERE.parent),stdout=f,stderr=subprocess.STDOUT);active.append((p,f,ds,arm,seed));last_launch=time.time()
  complete=len(list((HERE/'results').glob('*/*/*/result.json')))
  write(HERE/'STATUS.json',dict(state='RUNNING',completed=complete,total=36,pending=len(jobs),active=[dict(pid=p.pid,dataset=ds,arm=arm,seed=seed) for p,_,ds,arm,seed in active],free_gpu_mib=free,test_opened=False))
  if time.time()-last_summary>120:summary();last_summary=time.time()
  time.sleep(5)
 summary();write(HERE/'STATUS.json',dict(state='COMPLETE',completed=36,total=36,test_opened=False,next_step='RETRIEVE_AND_REVIEW_NO_AUTO_NEW_CANDIDATE'))
if __name__=='__main__':
 try:main()
 except Exception:write(HERE/'STATUS.json',dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
