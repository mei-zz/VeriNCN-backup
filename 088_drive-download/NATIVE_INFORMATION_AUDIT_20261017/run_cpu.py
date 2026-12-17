"""CPU-only native information decision audit; never launches model training."""
from pathlib import Path
import os,sys,json,time,subprocess,hashlib,shutil,traceback,fcntl
TASK=Path(__file__).resolve().parent;ROOT=TASK.parent;RUN=TASK/'runtime';OUT=ROOT/'result/innovation3'/TASK.name
def read(p):return json.loads(Path(p).read_text())
def write(p,d):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(d,indent=2,default=str)+'\n');os.replace(q,p)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 RUN.mkdir(exist_ok=True);OUT.mkdir(parents=True,exist_ok=True);lock=open(RUN/'CONTROLLER.lock','a+');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 assert ROOT.name=='DCDLP-main' and (ROOT/'pyproject.toml').is_file()
 for p,h in read(TASK/'SOURCE_FREEZE.json')['files'].items():assert sha(ROOT/p)==h,('SOURCE_CHANGED',p)
 started=time.time();env=os.environ.copy();env.update(OMP_NUM_THREADS='8',MKL_NUM_THREADS='8',OPENBLAS_NUM_THREADS='8',PYTHONUNBUFFERED='1')
 write(RUN/'RUN_STATUS.json',dict(state='PREPARING',pid=os.getpid(),started=started,gpu_training=False,test_opened=False))
 with open(RUN/'prepare.log','w') as f:subprocess.run([sys.executable,'-u',str(TASK/'data_audit.py'),'prepare'],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,env=env,timeout=180,check=True)
 specs=[('data_audit',['data_audit.py','audit'],'INFORMATION_AUDIT.json',180),('projection_trade',['trade_search.py','--seconds','1200','--max-trades','200'],'TRADE_SEARCH_RESULT.json',1260),('timestamp_collision',['collision_reconstruction.py','--seconds','600','--group-seconds','5'],'COLLISION_RECONSTRUCTION.json',660)]
 active={};jobs=[]
 try:
  for name,args,result,budget in specs:
   path=RUN/(name+'.log');f=open(path,'w');p=subprocess.Popen([sys.executable,'-u',str(TASK/args[0])]+args[1:],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,env=env,start_new_session=True)
   j=dict(id=name,pid=p.pid,state='RUNNING',started=time.time(),result=str(RUN/result),budget_seconds=budget,log=str(path));jobs.append(j);active[name]=(p,f,j)
  while active:
   if time.time()-started>1800 or shutil.disk_usage(TASK).free<5*1024**3:raise RuntimeError('RESOURCE_LIMIT')
   for name,(p,f,j) in list(active.items()):
    if p.poll() is None and time.time()-j['started']>j['budget_seconds']:os.killpg(p.pid,15);j['timeout']=True
    code=p.poll()
    if code is None:continue
    f.close();del active[name];j['returncode']=code;j['finished']=time.time();j['state']='COMPLETE' if code==0 and Path(j['result']).exists() else 'FAILED'
    if j['state']=='FAILED':j['error_tail']=Path(j['log']).read_text(errors='replace')[-5000:]
   write(RUN/'RUN_STATUS.json',dict(state='RUNNING' if active else 'COLLECTING',pid=os.getpid(),started=started,updated=time.time(),jobs=jobs,gpu_training=False,new_training=False,test_opened=False,sealed_scored=False));time.sleep(1)
  result=dict(state='COMPLETE_AUDIT_ONLY' if all(j['state']=='COMPLETE' for j in jobs) else 'INCOMPLETE_AUDIT',jobs=jobs,started=started,finished=time.time(),new_training=False,gpu_training=False,test_opened=False,sealed_scored=False,novelty='NOT_ESTABLISHED',neural_training_triggered=False)
  for j in jobs:
   if j['state']=='COMPLETE':result[j['id']]=read(j['result']);shutil.copyfile(j['result'],OUT/Path(j['result']).name)
  for name in ('PROTOCOL.md','DATA_PROTOCOL.md','THEORY_AND_PRIOR_ART.md','SOURCE_FREEZE.json'):
   if (TASK/name).exists():shutil.copyfile(TASK/name,OUT/name)
  write(OUT/'AUDIT_INDEX.json',result);write(RUN/'RUN_STATUS.json',result)
  lines=['# Native information audit — no training','',f"State: {result['state']}. Three established innovations: NO. No historical test or reserved suffix was scored. No model was fitted.",'','## Scope','', 'Static pair-projection distinction and recovery from timestamped pairs plus native event-size/count metadata are different questions. Conditional recovery is not universal graph-data injectivity. J is an exact aggregate of an existing NHMC overlap channel, not a new method.','']
  if 'data_audit' in result:
   d=result['data_audit'];lines+=['## Source/task feasibility','','```json',json.dumps(d['trainability'],indent=2),'```','', 'Timestamp observations:','','```json',json.dumps(d['timestamp_audit'],indent=2),'```','']
  if 'projection_trade' in result:
   d=result['projection_trade'];lines+=['## Projection-preserving trade search','','Predictive gain was not tested. Raw mode-specific bounds and witnesses are in TRADE_SEARCH_RESULT.json.','',d['J_equivalence'],'']
  if 'timestamp_collision' in result:
   d=result['timestamp_collision'];lines+=['## Stronger reconstruction operator','',d['operator'],'','Group statuses: '+json.dumps(d['group_status_counts']), 'Interaction-event statuses: '+json.dumps(d['interaction_event_status_counts']),'']
  lines+=['## Decision','','These diagnostics cannot validate a third innovation or authorize neural training. Preserve the graph/COS contextual gains and failed gates; a new method requires a distinct, literature-supported hypothesis and relevant controls. No parameter rescue, replacement dataset or manuscript update is triggered.']
  (OUT/'FINAL_AUDIT_REPORT.md').write_text('\n'.join(lines)+'\n')
 except BaseException:
  for p,f,j in active.values():
   if p.poll() is None:os.killpg(p.pid,15)
   f.close()
  write(RUN/'RUN_STATUS.json',dict(state='FAILED_CONTROLLER',traceback=traceback.format_exc(),jobs=jobs,new_training=False,test_opened=False));raise
if __name__=='__main__':main()
