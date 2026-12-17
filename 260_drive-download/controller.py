import csv,json,os,shutil,statistics,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;DS=['cora','pubmed','citeseer'];ARMS=['LEARNED_CONTRAST','LEARNED_RAW','LEARNED_FOUR','LEARNED_SHUFFLE'];METRICS=['mrr','hits10','hits20','ce','auc','ap']
def write(p,d):
 t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(d,indent=2));os.replace(t,p)
def run(args,name):
 with (HERE/'logs'/(name+'.log')).open('a') as z:
  p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py')]+args,stdout=z,stderr=subprocess.STDOUT,cwd=str(ROOT));write(HERE/'STATUS.json',dict(state=name,pid=p.pid,test_opened=False));assert p.wait()==0,name+' FAILED'
def ref(ds,arm,s):return json.loads((ROOT/'SOC_ATTRIBUTION100_20261020/results'/ds/arm/('seed%d'%s)/'result.json').read_text())
def queue(jobs,epochs):
 total=len(jobs);active=[];last=0;phase='screen' if epochs==20 else 'extended'
 while jobs or active:
  for item in tuple(active):
   p,z,ds,arm,s=item
   if p.poll() is not None:z.close();active.remove(item);assert p.returncode==0,'WORKER_FAILED '+repr((ds,arm,s))
  free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).splitlines()[0])
  if jobs and len(active)<4 and free>3200 and time.time()-last>8:
   assert shutil.disk_usage(HERE).free>2*2**30,'DISK_RESERVE';ds,arm,s=jobs.pop(0);z=(HERE/'logs'/('%s_%s_%s_seed%d.log'%(phase,ds,arm,s))).open('a');args=[sys.executable,'-u',str(HERE/'runner.py'),'train','--dataset',ds,'--arm',arm,'--seed',str(s),'--epochs',str(epochs)]+(['--resume'] if epochs>20 else []);p=subprocess.Popen(args,stdout=z,stderr=subprocess.STDOUT,cwd=str(ROOT));active.append((p,z,ds,arm,s));last=time.time()
  write(HERE/'STATUS.json',dict(state='RUNNING',phase=phase,epochs=epochs,completed=len(list((HERE/phase).glob('*/*/*/result.json'))),total=total,pending=len(jobs),active=[dict(pid=p.pid,dataset=ds,arm=arm,seed=s) for p,z,ds,arm,s in active],test_opened=False));time.sleep(3)
def summarize(phase,epoch):
 records=[json.loads(p.read_text()) for p in (HERE/phase).glob('*/*/*/result.json')];rows=[];contrasts=[];decisions=[]
 for r in records:rows.append(dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'],**r['validation'][str(epoch)]))
 for ds in sorted(set(r['dataset'] for r in rows)):
  for arm in ['NO_SOC','CAPACITY']:
   for s in range(3):rows.append(dict(dataset=ds,arm=arm,seed=s,**ref(ds,arm,s)['validation'][str(epoch)]))
  candidate={r['seed']:r for r in rows if r['dataset']==ds and r['arm']=='LEARNED_CONTRAST'}
  for arm in ['NO_SOC','CAPACITY','LEARNED_RAW','LEARNED_FOUR','LEARNED_SHUFFLE']:
   bb={r['seed']:r for r in rows if r['dataset']==ds and r['arm']==arm}
   for m in METRICS:
    dd=[candidate[s][m]-bb[s][m] for s in range(3)];contrasts.append(dict(dataset=ds,control=arm,metric=m,delta=statistics.mean(dd),wins=sum(d<0 if m=='ce' else d>0 for d in dd),per_seed=dd))
  cc={r['control']:r for r in contrasts if r['dataset']==ds and r['metric']=='mrr'};powers=[json.loads((HERE/phase/ds/'LEARNED_SHUFFLE'/('seed%d'%s)/('encoder_epoch%d.json'%epoch)).read_text())['actual_shuffle_input_change_fraction'] for s in range(3)];go=all(cc[a]['delta']>0 and cc[a]['wins']>=2 for a in ['NO_SOC','LEARNED_FOUR']) and all(cc[a]['delta']>0 for a in ['LEARNED_RAW','LEARNED_SHUFFLE']) and min(powers)>=.5;decisions.append(dict(dataset=ds,promote=go,mrr=cc,shuffle_change=powers))
 if rows:
  with (HERE/'reports'/(phase.upper()+'_PER_SEED.csv')).open('w',newline='') as z:w=csv.DictWriter(z,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 write(HERE/'reports'/(phase.upper()+'_PAIRED.json'),dict(epoch=epoch,contrasts=contrasts,decisions=decisions,test_opened=False));write(HERE/'reports'/(phase.upper()+'_RESULTS.json'),dict(results=records,test_opened=False));return [r['dataset'] for r in decisions if r['promote']]
def main():
 for name in ['logs','reports','smoke','screen','extended']:(HERE/name).mkdir(exist_ok=True)
 for arm in ARMS:run(['smoke','--dataset','cora','--arm',arm],'SMOKE_cora_'+arm)
 run(['smoke','--dataset','pubmed','--arm','LEARNED_CONTRAST'],'SMOKE_pubmed_LEARNED_CONTRAST')
 write(HERE/'reports/PREFLIGHT_COMPLETE.json',dict(state='PASS',gradient_smokes=5,mask_and_swap=True,epochs=20,test_opened=False))
 queue([(ds,arm,s) for s in range(3) for ds in DS for arm in ARMS],20);go=summarize('screen',20);write(HERE/'reports/SCREEN_DECISION.json',dict(promoted_datasets=go,rule='fixed20MRR positive mean and >=2/3wins versus BASE and same-encoder FOUR; positive mean versus RAW and effective SHUFFLE; no significance gate',secondary_signals_preserved=True,test_opened=False))
 if go:queue([(ds,arm,s) for s in range(3) for ds in go for arm in ARMS],50);summarize('extended',50)
 write(HERE/'STATUS.json',dict(state='COMPLETE',screen_complete=36,screen_total=36,reused_reference_trajectories=18,promoted_datasets=go,extended_complete=len(go)*12,epochs='20screen;conditional50same-trajectory',test_opened=False,next_step='REVIEW_NO_AUTOMATIC100_OR200'))
if __name__=='__main__':
 try:main()
 except Exception:write(HERE/'STATUS.json',dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
