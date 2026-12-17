"""Bounded36-job detached controller; old results and confirmation stay read-only."""
from pathlib import Path
import os,sys,time,json,hashlib,shutil,subprocess,statistics,traceback,fcntl
TASK=Path(__file__).resolve().parent;ROOT=TASK.parent;FAST=ROOT/'PAPER_FAST_TRACK_20261016'
RUN=TASK/'runtime';OUT=ROOT/'result/innovation_strengthening'/TASK.name;DATASETS=('cora','pubmed','citeseer')
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(x,indent=2,default=str)+'\n');os.replace(tmp,p)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def gpu():
 r=subprocess.check_output(['nvidia-smi','--query-gpu=memory.total,memory.used,utilization.gpu','--format=csv,noheader,nounits'],text=True).strip().splitlines()[0]
 t,u,p=map(int,r.split(','));return {'total_mib':t,'used_mib':u,'utilization':p}
def jobs():
 out=[]
 for ds in DATASETS:
  for seed in range(3):
   for arm in ('C','H_SHUFFLE','H_COUNT','LPFORMER100'):
    if arm=='LPFORMER100':
     cmd=[sys.executable,'-u',str(TASK/'lpformer_budget.py'),'--dataset',ds,'--seed',str(seed)];dest=TASK/'lpformer_budget/runtime/training'/ds/f'seed_{seed}/result.json';reserve=4000
    else:
     cmd=[sys.executable,'-u',str(TASK/'runner.py'),'train','--dataset',ds,'--seed',str(seed),'--arm',arm];dest=TASK/'training'/ds/f'seed_{seed}'/arm/'result.json';reserve=2000
    out.append({'id':f'{ds}_seed{seed}_{arm}','dataset':ds,'seed':seed,'arm':arm,'command':cmd,'result':str(dest),'reserve':reserve,'state':'PENDING','attempt':0})
 return out
def complete(j):
 p=Path(j['result'])
 if not p.is_file():return False
 d=read(p);assert d.get('test_opened') is False
 return d.get('state')=='COMPLETE'
def summarize(jj):
 records=[read(j['result']) for j in jj if complete(j)];contrasts=[];integrity=[];gates={};budget=[]
 for ds in DATASETS:
  gates[ds]={'contrasts':{},'shuffle_interpretable':False}
  for arm in ('C','H_SHUFFLE','H_COUNT'):
   new=[r for r in records if r.get('arm')==arm and r['dataset']==ds]
   if len(new)!=3:continue
   new.sort(key=lambda r:r['seed']);old=[read(FAST/'host_reference/training'/ds/f"seed_{r['seed']}/H/result.json") for r in new]
   for r,h in zip(new,old):
    item={'dataset':ds,'seed':r['seed'],'arm':arm,'input_hashes_match':r['input_hashes']==h['input_hashes'],'backbone_initial_hash_match':r['initial_backbone_hash']==h['initial_backbone_hash'],'schedule_match':r['schedule_hash']==h['schedule_hash'],'full_rng_negative_permutation_trace_match':r['trace']==h['trace']};integrity.append(item)
   for ep in ('5','20'):
    for metric in ('mrr','ce','hits10','hits20','auc'):
     delta=[h['curve'][ep][metric]-r['curve'][ep][metric] for h,r in zip(old,new)]
     contrasts.append({'dataset':ds,'contrast':'H_REAL-'+arm,'epoch':int(ep),'metric':metric,'per_seed':delta,'mean':statistics.mean(delta),'sd':statistics.stdev(delta),'wins':sum((v<0 if metric=='ce' else v>0) for v in delta)})
   rr=next(x for x in contrasts if x['dataset']==ds and x['contrast']=='H_REAL-'+arm and x['epoch']==20 and x['metric']=='mrr');gates[ds]['contrasts'][arm]=rr['mean']>=.002 and rr['wins']>=2
   if arm=='H_SHUFFLE':
    powers=[r['control_audit']['R_shuffle'] for r in new]
    gates[ds]['shuffle_interpretable']=all(v['changed_informative_fraction']>=.1 and v['changed_candidate_count']>=10 for p in powers for v in p.values())
  gates[ds]['screen_positive']=len(gates[ds]['contrasts'])==3 and all(gates[ds]['contrasts'].values()) and gates[ds]['shuffle_interpretable']
 for j in jj:
  if j['arm']=='LPFORMER100' and complete(j):
   r=read(j['result']);budget.append({'dataset':j['dataset'],'seed':j['seed'],'fixed100':r['curve']['100'],'exploratory_best_discovery':r.get('exploratory_best_discovery'),'first20_metric_deltas':r.get('first20_metric_deltas_against_fast45'),'source':j['result']})
 positive=sum(x['screen_positive'] for x in gates.values())
 x={'state':'COMPLETE' if len(records)==36 else 'INCOMPLETE','complete_results':len(records),'expected':36,'conditional_H_contrasts':contrasts,'paired_integrity':integrity,'dataset_gates':gates,'recommend_independent_confirmation':positive>=2,'confirmation_executed':False,'lpformer_budget_diagnostics':budget,'test_opened':False,'warning':'post-discovery falsification; seed3+ and sealed confirmation not executed; selected LPFormer not equal selection budget to hosts'}
 write(OUT/'RESULT_INDEX.json',x);write(RUN/'RESULT_INDEX.json',x)
 for name in ('PROTOCOL.md','CAMPAIGN_PROTOCOL.md','SOURCE_FREEZE.json'):
  if (TASK/name).is_file():shutil.copyfile(TASK/name,OUT/name)
 lines=['# Conditional R screen and LPFormer budget diagnostic','',f'Completed{len(records)}/36 jobs. No historical test or sealed confirmation scored.','', '| Dataset | Contrast at20 | Mean ΔMRR | Wins |','|---|---|---:|---:|']
 for r in contrasts:
  if r['epoch']==20 and r['metric']=='mrr':lines.append(f"| {r['dataset']} | {r['contrast']} | {r['mean']:+.6f} | {r['wins']}/3 |")
 lines+=['',f'At least two dataset gates passed: {positive>=2}. This is a recommendation for later independent confirmation, not a claim of a new mechanism or novelty.','', 'LPFormer100 and exploratory development-selected results are reported separately in RESULT_INDEX.json. Do not compare selected checkpoints to fixed20 host checkpoints as identical budgets.']
 (OUT/'FINAL_REPORT.md').write_text('\n'.join(lines)+'\n');return x
def main():
 RUN.mkdir(exist_ok=True);OUT.mkdir(parents=True,exist_ok=True);lock=open(RUN/'SUPERVISOR.lock','a+');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert ROOT.name=='DCDLP-main' and (ROOT/'pyproject.toml').is_file()
 for p,h in read(TASK/'SOURCE_FREEZE.json')['files'].items():assert sha(ROOT/p)==h,('SOURCE_CHANGED',p)
 jj=jobs();active={};started=time.time();last=0
 for j in jj:
  if complete(j):j['state']='COMPLETE'
 try:
  while any(j['state'] in ('RUNNING','PENDING') for j in jj):
   for name,(proc,fh,j) in list(active.items()):
    code=proc.poll()
    if code is None:continue
    fh.close();del active[name];j['returncode']=code;j['finished']=time.time()
    if code==0 and complete(j):j['state']='COMPLETE'
    else:
     tail=Path(j['log']).read_text(errors='replace')[-18000:]
     if 'out of memory' in tail.lower() and j['attempt']==0:j.update(state='PENDING',attempt=1,reserve=13000,retry_reason='CUDA_OOM_EXCLUSIVE_IDENTICAL_CONFIG')
     else:j.update(state='FAILED',error_tail=tail[-5000:])
   for j in jj:
    if j['state']!='PENDING':continue
    if complete(j):j['state']='COMPLETE';continue
    if len(active)>=4 or sum(x[2]['reserve'] for x in active.values())+j['reserve']>13000:continue
    if shutil.disk_usage(TASK).free<5*1024**3:raise RuntimeError('DISK_RESERVE_BELOW_5GB')
    g=gpu()
    if g['total_mib']-g['used_mib']<j['reserve']+700:continue
    env=os.environ.copy();env.update(PYTHONUNBUFFERED='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',NUMBA_NUM_THREADS='8',CUBLAS_WORKSPACE_CONFIG=':4096:8')
    path=RUN/'logs'/f"{j['id']}_attempt{j['attempt']}.log";path.parent.mkdir(exist_ok=True);fh=open(path,'w')
    proc=subprocess.Popen(j['command'],cwd=ROOT,stdout=fh,stderr=subprocess.STDOUT,env=env,start_new_session=True);j.update(state='RUNNING',pid=proc.pid,started=time.time(),log=str(path));active[j['id']]=(proc,fh,j);print('START',j['id'],proc.pid,flush=True)
   if time.time()-last>=5:
    write(RUN/'RUN_STATUS.json',{'state':'RUNNING','pid':os.getpid(),'started':started,'updated':time.time(),'expected':36,'complete':sum(j['state']=='COMPLETE' for j in jj),'running':[j['id'] for j in jj if j['state']=='RUNNING'],'failed':[j['id'] for j in jj if j['state']=='FAILED'],'gpu':gpu(),'disk_free_bytes':shutil.disk_usage(TASK).free,'jobs':jj,'test_opened':False,'confirmation_opened':False});last=time.time()
   time.sleep(2)
  x=summarize(jj);write(RUN/'RUN_STATUS.json',{'state':x['state'],'pid':os.getpid(),'started':started,'finished':time.time(),'complete':x['complete_results'],'expected':36,'jobs':jj,'test_opened':False,'confirmation_opened':False})
 except BaseException:
  for proc,fh,j in active.values():
   if proc.poll() is None:os.killpg(proc.pid,15)
   fh.close()
  write(RUN/'RUN_STATUS.json',{'state':'FAILED_CONTROLLER','traceback':traceback.format_exc(),'jobs':jj,'test_opened':False,'confirmation_opened':False});raise
if __name__=='__main__':main()
