"""Single locked external graph; no confirmation reader or candidate search."""
from pathlib import Path
import os,sys,time,json,hashlib,shutil,subprocess,statistics,traceback,fcntl
TASK=Path(__file__).resolve().parent;ROOT=TASK.parent;RUN=TASK/'runtime';OUT=ROOT/'result/innovation_strengthening'/TASK.name
def read(p):return json.loads(Path(p).read_text())
def write(p,d):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(d,indent=2,default=str)+'\n');os.replace(q,p)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def gpu():
 s=subprocess.check_output(['nvidia-smi','--query-gpu=memory.total,memory.used,utilization.gpu','--format=csv,noheader,nounits'],text=True).strip().splitlines()[0];t,u,p=map(int,s.split(','));return dict(total_mib=t,used_mib=u,utilization=p)
def jobs():
 rows=[]
 def add(name,cmd,result,kind='gpu',reserve=2000,deps=()):rows.append(dict(id=name,command=[sys.executable,'-u']+cmd,result=str(TASK/result),kind=kind,reserve=reserve,deps=list(deps),state='PENDING',attempt=0))
 add('prepare_host',[str(TASK/'host.py'),'prepare'],'runtime/features/READY.json','cpu')
 add('prepare_lpformer',[str(TASK/'lpformer_actor.py'),'prepare'],'LP/runtime/cache/actor/READY.json','cpu')
 for seed in range(3):
  for arm in ('M0','COS','COUNT','COUNT_COS','LPFORMER'):
   if arm=='LPFORMER':cmd=[str(TASK/'lpformer_actor.py'),'train','--seed',str(seed)];dest=f'LP/runtime/training/seed_{seed}/result.json';dep='prepare_lpformer';res=4000
   else:cmd=[str(TASK/'host.py'),'train','--seed',str(seed),'--arm',arm];dest=f'runtime/training/seed_{seed}/{arm}/result.json';dep='prepare_host';res=2000
   add(f'seed{seed}_{arm}',cmd,dest,reserve=res,deps=[dep])
 return rows
def complete(j):
 p=Path(j['result'])
 if not p.is_file():return False
 d=read(p);assert d.get('test_opened') is False
 return d.get('state') in ('PASS','READY','COMPLETE')
def summarize(jj):
 records=[]
 for j in jj:
  if j['kind']=='gpu' and complete(j):
   d=read(j['result']);d['arm']=j['id'].split('_',1)[1];records.append(d)
 summary={};contrasts=[];gates={}
 for arm in ('M0','COS','COUNT','COUNT_COS','LPFORMER'):
  group=sorted((d for d in records if d['arm']==arm),key=lambda x:x['seed']);summary[arm]={'complete':len(group),'checkpoints':{}}
  for ep in ('20','100'):
   if not group:continue
   summary[arm]['checkpoints'][ep]={pop:{m:{'mean':statistics.mean(d['curve'][ep][pop][m] for d in group),'sd':statistics.stdev(d['curve'][ep][pop][m] for d in group) if len(group)>1 else None,'per_seed':{str(d['seed']):d['curve'][ep][pop][m] for d in group}} for m in ('mrr','ce','hits10','hits20','auc')} for pop in ('uniform','hard')}
 for other in ('M0','COS','COUNT'):
  cc=sorted((d for d in records if d['arm']=='COUNT_COS'),key=lambda x:x['seed']);oo=sorted((d for d in records if d['arm']==other),key=lambda x:x['seed'])
  if len(cc)!=3 or len(oo)!=3:continue
  for pop in ('uniform','hard'):
   for ep in ('20','100'):
    delta=[a['curve'][ep][pop]['mrr']-b['curve'][ep][pop]['mrr'] for a,b in zip(cc,oo)]
    contrasts.append(dict(contrast='COUNT_COS-'+other,population=pop,epoch=int(ep),per_seed=delta,mean=statistics.mean(delta),sd=statistics.stdev(delta),wins=sum(v>0 for v in delta)))
  hard=next(x for x in contrasts if x['contrast']=='COUNT_COS-'+other and x['epoch']==100 and x['population']=='hard');uniform=next(x for x in contrasts if x['contrast']=='COUNT_COS-'+other and x['epoch']==100 and x['population']=='uniform')
  gates[other]=hard['mean']>=.003 and hard['wins']>=2 and uniform['mean']>=0
 result={'state':'COMPLETE' if len(records)==15 else 'INCOMPLETE','complete_training_results':len(records),'expected':15,'summary':summary,'contrasts':contrasts,'external_screen_positive':len(gates)==3 and all(gates.values()),'gate_by_comparator':gates,'new_algorithm_novelty':'NOT_CLAIMED','test_opened':False,'sealed_confirmation_scored':False,'limitation':'one external source graph; optimizer seeds not independent graphs; transferred frozen recipes; custom heuristic hard candidates not official HeaRT'}
 write(OUT/'RESULT_INDEX.json',result);write(RUN/'RESULT_INDEX.json',result)
 for n in ('PROTOCOL.md','DATA_PROTOCOL.md','SOURCE_FREEZE.json'):
  if (TASK/n).exists():shutil.copyfile(TASK/n,OUT/n)
 lines=['# Actor external-source result','',f'Completed{len(records)}/15 training trajectories. No historical test or new confirmation was scored.','', '| Method | Completed | Uniform MRR@100 | Custom hard MRR@100 |','|---|---:|---:|---:|']
 for arm,o in summary.items():
  v=o['checkpoints'].get('100',{});lines.append(f"| {arm} | {o['complete']} | "+(f"{v['uniform']['mrr']['mean']:.6f} | {v['hard']['mrr']['mean']:.6f}" if v else 'NR | NR')+' |')
 lines+=['',f"External engineering screen positive: {result['external_screen_positive']}. This is not a novelty verdict or proof of three innovations. Development-selected checkpoints are exploratory and separate from fixed100. Same epochs are not equal compute."]
 (OUT/'FINAL_REPORT.md').write_text('\n'.join(lines)+'\n');return result
def main():
 RUN.mkdir(exist_ok=True);OUT.mkdir(parents=True,exist_ok=True);lock=open(RUN/'SUPERVISOR.lock','a+');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert ROOT.name=='DCDLP-main' and (TASK/'common_inputs/READY.json').is_file()
 for p,h in read(TASK/'SOURCE_FREEZE.json')['files'].items():assert sha(ROOT/p)==h,('SOURCE_CHANGED',p)
 jj=jobs();active={};start=time.time();last=0
 for j in jj:
  if complete(j):j['state']='COMPLETE'
 try:
  while any(j['state'] in ('RUNNING','PENDING') for j in jj):
   for key,(proc,handle,j) in list(active.items()):
    if proc.poll() is None and time.time()-j['started']>(1800 if j['kind']=='cpu' else 14400):os.killpg(proc.pid,15);j['timeout']=True
    code=proc.poll()
    if code is None:continue
    handle.close();del active[key];j['returncode']=code;j['finished']=time.time()
    if code==0 and complete(j):j['state']='COMPLETE'
    else:
     tail=Path(j['log']).read_text(errors='replace')[-18000:]
     if j['kind']=='gpu' and 'out of memory' in tail.lower() and j['attempt']==0:j.update(state='PENDING',attempt=1,reserve=13000,retry_reason='CUDA_OOM_EXCLUSIVE_UNCHANGED_CONFIG')
     else:j.update(state='FAILED',error_tail=tail[-5000:])
   for j in jj:
    if j['state']!='PENDING':continue
    deps=[x for x in jj if x['id'] in j['deps']]
    if any(x['state'] in ('FAILED','SKIPPED_DEPENDENCY') for x in deps):j['state']='SKIPPED_DEPENDENCY';continue
    if any(x['state']!='COMPLETE' for x in deps):continue
    if complete(j):j['state']='COMPLETE';continue
    if shutil.disk_usage(TASK).free<5*1024**3:raise RuntimeError('DISK_RESERVE_5GB')
    running=[x[2] for x in active.values()];gg=[x for x in running if x['kind']=='gpu']
    if j['kind']=='gpu':
     if len(gg)>=4 or sum(x['reserve'] for x in gg)+j['reserve']>13000:continue
     g=gpu()
     if g['total_mib']-g['used_mib']<j['reserve']+700:continue
    elif sum(x['kind']=='cpu' for x in running)>=2:continue
    env=os.environ.copy();env.update(PYTHONUNBUFFERED='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',NUMBA_NUM_THREADS='8',CUBLAS_WORKSPACE_CONFIG=':4096:8')
    path=RUN/'logs'/f"{j['id']}_attempt{j['attempt']}.log";path.parent.mkdir(exist_ok=True);handle=open(path,'w')
    proc=subprocess.Popen(j['command'],cwd=ROOT,stdout=handle,stderr=subprocess.STDOUT,env=env,start_new_session=True);j.update(state='RUNNING',pid=proc.pid,started=time.time(),log=str(path));active[j['id']]=(proc,handle,j);print('START',j['id'],proc.pid,flush=True)
   if time.time()-last>=5:
    write(RUN/'RUN_STATUS.json',{'state':'RUNNING','pid':os.getpid(),'started':start,'updated':time.time(),'complete':sum(j['state']=='COMPLETE' for j in jj),'expected_training':15,'running':[j['id'] for j in jj if j['state']=='RUNNING'],'failed':[j['id'] for j in jj if j['state']=='FAILED'],'jobs':jj,'gpu':gpu(),'test_opened':False,'sealed_opened':False});last=time.time()
   time.sleep(2)
  r=summarize(jj);write(RUN/'RUN_STATUS.json',{'state':r['state'],'pid':os.getpid(),'started':start,'finished':time.time(),'complete_training_results':r['complete_training_results'],'jobs':jj,'test_opened':False,'sealed_opened':False})
 except BaseException:
  for proc,handle,j in active.values():
   if proc.poll() is None:os.killpg(proc.pid,15)
   handle.close()
  write(RUN/'RUN_STATUS.json',{'state':'FAILED_CONTROLLER','traceback':traceback.format_exc(),'jobs':jj,'test_opened':False});raise
if __name__=='__main__':main()
