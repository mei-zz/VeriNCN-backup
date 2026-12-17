"""Detached resource-aware execution; no candidate generation or test access."""
from pathlib import Path
import os,sys,time,json,subprocess,hashlib,shutil,traceback,fcntl,statistics
TASK=Path(__file__).resolve().parent;ROOT=TASK.parent;RUN=TASK/'runtime'
REPORT=ROOT/'result/innovation_strengthening/PAPER_FAST_TRACK_20261016'
PY=sys.executable
DATASETS=('cora','pubmed','citeseer')
def read(p):return json.loads(Path(p).read_text())
def write(p,obj):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(obj,indent=2,default=str)+'\n');os.replace(q,p)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def gpu():
 out=subprocess.check_output(['nvidia-smi','--query-gpu=memory.total,memory.used,utilization.gpu','--format=csv,noheader,nounits'],text=True)
 total,used,util=map(int,out.strip().splitlines()[0].split(','));return dict(total_mib=total,used_mib=used,utilization=util)
def job(name,cmd,result,kind='gpu',deps=(),reserve=2000):
 return dict(id=name,command=[PY,'-u']+cmd,result=str(TASK/result),kind=kind,deps=list(deps),reserve=reserve,attempt=0,state='PENDING')
def jobs():
 out=[]
 for ds in DATASETS:
  out.append(job('host_prepare_'+ds,['PAPER_FAST_TRACK_20261016/host_reference.py','prepare','--dataset',ds],f'host_cache/{ds}/READY.json','cpu'))
  out.append(job('ppr_prepare_'+ds,['PAPER_FAST_TRACK_20261016/lpformer/run.py','prepare','--dataset',ds],f'lpformer/runtime/cache/{ds}/READY.json','cpu'))
 for ds in DATASETS:
  for seed in (0,1,2):
   for arm in ('M0','M1','M3','H','LPFORMER'):
    if arm=='LPFORMER':
     cmd=['PAPER_FAST_TRACK_20261016/lpformer/run.py','train','--dataset',ds,'--seed',str(seed),'--epochs','20'];dest=f'lpformer/runtime/training/{ds}/seed_{seed}/result.json';deps=['ppr_prepare_'+ds];reserve=4000
    else:
     cmd=(['PAPER_FAST_TRACK_20261016/semantic_binding/h_cos.py','--dataset',ds,'--seed',str(seed)] if arm=='H' else ['PAPER_FAST_TRACK_20261016/host_reference.py','train','--dataset',ds,'--seed',str(seed),'--arm',arm])
     dest=f'host_reference/training/{ds}/seed_{seed}/{arm}/result.json';deps=['host_prepare_'+ds];reserve=2000
    out.append(job(f'{ds}_seed{seed}_{arm}',cmd,dest,deps=deps,reserve=reserve))
 return out
def complete(j):
 p=Path(j['result'])
 if not p.exists():return False
 d=read(p);assert d.get('test_opened') is False,('TEST_ACCESS_FLAG',str(p))
 return d.get('state') in ('READY','COMPLETE')
def aggregate(alljobs):
 records=[]
 for j in alljobs:
  if j['kind']!='gpu' or not complete(j):continue
  d=read(j['result']);d['arm']=d.get('arm','LPFORMER');d['source_result']=str(Path(j['result']).relative_to(ROOT));records.append(d)
 summary={}
 for ds in DATASETS:
  summary[ds]={}
  for arm in ('M0','M1','M3','H','LPFORMER'):
   rr=[r for r in records if r['dataset']==ds and r['arm']==arm]
   summary[ds][arm]={'completed':len(rr),'checkpoints':{}}
   for ep in ('5','20'):
    present=[r for r in rr if ep in r['curve']]
    if not present:continue
    summary[ds][arm]['checkpoints'][ep]={m:{'mean':statistics.mean(r['curve'][ep][m] for r in present),'sd':statistics.stdev(r['curve'][ep][m] for r in present) if len(present)>1 else None,'per_seed':{str(r['seed']):r['curve'][ep][m] for r in present}} for m in ('mrr','ce','hits10','hits20','auc')}
 index={'state':'COMPLETE' if len(records)==45 else 'INCOMPLETE','expected_training_results':45,'complete_training_results':len(records),'summary':summary,'source_results':[r['source_result'] for r in records],'test_opened':False,'semantic_binding_training':'NOT_RUN_PRECHECK_FAILED','interpretation':'3 seed discovery screen; common candidates but LPFormer official PPR training semantics differ; no novelty or full convergence established'}
 write(REPORT/'RESULT_INDEX.json',index);write(RUN/'RESULT_INDEX.json',index)
 for p in (TASK/'PROTOCOL.md',TASK/'SOURCE_FREEZE.json'):
  if p.exists():shutil.copyfile(p,REPORT/p.name)
 lines=['# PAPER FAST TRACK: execution summary','',f"Training results: {len(records)}/45. All candidates and sampler schedules were locked before training. Semantic binding failed its gate and was not trained. No historical test opened.",'','Epoch20 discovery means (not test, no best-epoch selection):','','| Dataset | Arm | Completed | MRR | CE | Hits10 | Hits20 | AUC |','|---|---|---:|---:|---:|---:|---:|---:|']
 for ds in DATASETS:
  for arm,obj in summary[ds].items():
   mm=obj['checkpoints'].get('20',{});lines.append('| '+ds+' | '+arm+' | '+str(obj['completed'])+' | '+' | '.join(f"{mm[m]['mean']:.6f}" if m in mm else 'NR' for m in ('mrr','ce','hits10','hits20','auc'))+' |')
 lines+=['','LPFormer preserves its global inner-train PPR, while frozen structural features use candidate masking: do not describe training semantics as identical. Equal20epochs are not full convergence or equal compute. Three optimizer seeds are not independent graphs. H/COS is a conventional engineering reference. Read raw paired results before scientific promotion.']
 (REPORT/'EXECUTION_SUMMARY.md').write_text('\n'.join(lines)+'\n')
 return index
def main():
 RUN.mkdir(exist_ok=True);REPORT.mkdir(parents=True,exist_ok=True)
 lock=open(RUN/'SUPERVISOR.lock','a+');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert ROOT.name=='DCDLP-main' and (ROOT/'pyproject.toml').is_file()
 freeze=read(TASK/'SOURCE_FREEZE.json')
 for name,digest in freeze['files'].items():assert sha(ROOT/name)==digest,('SOURCE_CHANGED',name)
 jj=jobs();active={};started=time.time();last=0
 for j in jj:
  if complete(j):j['state']='COMPLETE'
 try:
  while any(j['state'] in ('PENDING','RUNNING') for j in jj):
   for name,(proc,handle,j) in list(active.items()):
    code=proc.poll()
    if code is None:continue
    handle.close();del active[name];j['returncode']=code;j['finished']=time.time()
    if code==0 and complete(j):j['state']='COMPLETE'
    else:
     log=Path(j['log']).read_text(errors='replace')[-20000:]
     if j['kind']=='gpu' and 'out of memory' in log.lower() and j['attempt']==0:
      j['attempt']=1;j['reserve']=13000;j['state']='PENDING';j['retry_reason']='CUDA_OOM_EXCLUSIVE_SAME_CONFIG'
     else:j['state']='FAILED';j['error_tail']=log[-4000:]
   for j in jj:
    if j['state']!='PENDING':continue
    dependencies=[x for x in jj if x['id'] in j['deps']]
    if any(x['state'] in ('FAILED','SKIPPED_DEPENDENCY') for x in dependencies):j['state']='SKIPPED_DEPENDENCY';continue
    if any(x['state']!='COMPLETE' for x in dependencies):continue
    if complete(j):j['state']='COMPLETE';continue
    if shutil.disk_usage(TASK).free<5*1024**3:raise RuntimeError('DISK_RESERVE_BELOW_5G_NO_DELETE')
    running=[x[2] for x in active.values()]
    if j['kind']=='cpu':
     if sum(x['kind']=='cpu' for x in running)>=3:continue
    else:
     rr=[x for x in running if x['kind']=='gpu']
     if len(rr)>=4 or sum(x['reserve'] for x in rr)+j['reserve']>13000:continue
     g=gpu()
     if g['total_mib']-g['used_mib']<j['reserve']+700:continue
    env=os.environ.copy();env.update(PYTHONUNBUFFERED='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',NUMBA_NUM_THREADS='8',CUBLAS_WORKSPACE_CONFIG=':4096:8')
    path=RUN/'logs'/f"{j['id']}_attempt{j['attempt']}.log";path.parent.mkdir(exist_ok=True);handle=open(path,'w')
    proc=subprocess.Popen(j['command'],cwd=ROOT,stdout=handle,stderr=subprocess.STDOUT,env=env,start_new_session=True)
    j.update(state='RUNNING',pid=proc.pid,started=time.time(),log=str(path));active[j['id']]=(proc,handle,j)
    print('START',j['id'],proc.pid,flush=True)
   if time.time()-last>=5:
    state={'state':'RUNNING','pid':os.getpid(),'started':started,'updated':time.time(),'complete':sum(j['state']=='COMPLETE' for j in jj),'running':[j['id'] for j in jj if j['state']=='RUNNING'],'failed':[j['id'] for j in jj if j['state']=='FAILED'],'expected_training_results':45,'test_opened':False,'gpu':gpu(),'disk_free_bytes':shutil.disk_usage(TASK).free,'jobs':jj}
    write(RUN/'RUN_STATUS.json',state);last=time.time()
   time.sleep(2)
  index=aggregate(jj);write(RUN/'RUN_STATUS.json',{'state':index['state'],'pid':os.getpid(),'started':started,'finished':time.time(),'complete_training_results':index['complete_training_results'],'jobs':jj,'test_opened':False})
 except BaseException:
  for proc,handle,j in active.values():
   if proc.poll() is None:os.killpg(proc.pid,15)
   handle.close()
  write(RUN/'RUN_STATUS.json',{'state':'FAILED_CONTROLLER','traceback':traceback.format_exc(),'jobs':jj,'test_opened':False});raise
if __name__=='__main__':main()
