import os,json,time,subprocess,traceback,concurrent.futures
from pathlib import Path
H=Path(__file__).resolve().parent;JOBS=json.loads(os.environ['J57_JOBS']);PY=os.environ['J57_PY'];MAX=int(os.environ.get('J57_CONCURRENCY','1'));ARMS=['M0','RAW_SET','COS','FULL_EVENT','COALITION','ROLE_RANDOM']
ADOPT=json.loads(os.environ.get('J57_ADOPT','{}'))
def write(x):(H/'STATUS57.json').write_text(json.dumps(x,indent=2))
def execute(command,ds,arm=None,seed=None):
 adopted=ADOPT.pop(command+'|'+ds,None)
 if adopted:
  proc=Path('/proc')/str(adopted)
  while proc.exists():
   try:
    if (proc/'stat').read_text().split()[2]=='Z':break
   except OSError:break
   time.sleep(3)
  ready=H/ds/('host/cache/PROPOSED_READY.json' if command=='host' else 'events/READY.json');assert ready.exists(),'ADOPTED_PREPARATION_FAILED';return
 if command=='smoke':
  p=H/ds/'smoke'/arm/('seed%d'%seed)/'SMOKE.json'
  if p.exists():assert json.loads(p.read_text())['state']=='PASS';return
 if command in ['smoke','train'] and os.environ.get('J57_RUNTIME_READY'):
  while not Path(os.environ['J57_RUNTIME_READY']).exists():time.sleep(5)
 args=[os.environ.get('J57_PREP_PY',PY) if command in ['host','events'] else PY,'-u',str(H/'runner57.py'),command,'--dataset',ds]
 if arm is not None:args+=['--arm',arm,'--seed',str(seed)]
 name='_'.join(map(str,[command,ds,arm,seed]))
 env=os.environ.copy();runtime=os.environ.get('J57_RUNTIME_ROOT')
 if runtime and args[0].startswith(runtime):
  rt=Path(runtime);env['PYTHONHOME']=runtime;env.pop('PYTHONPATH',None);env['LD_LIBRARY_PATH']=':'.join([str(rt/'lib')]+[str(p) for p in (rt/'lib/python3.12/site-packages/nvidia').glob('*/lib')])
 with (H/(name+'.log')).open('a') as f:p=subprocess.Popen(args,cwd=str(H.parent),stdout=f,stderr=f,env=env)
 rc=p.wait();assert rc==0,(name,rc)
def prepare(ds,seed):
 write(dict(state='PREPARING',dataset=ds,controller_pid=os.getpid(),test_opened=False));execute('host',ds);execute('events',ds)
 initial=[];peaks=[]
 for arm in ARMS:
  execute('smoke',ds,arm,seed);x=json.loads((H/ds/'smoke'/arm/('seed%d'%seed)/'SMOKE.json').read_text());assert x['state']=='PASS';initial.append(x['initial_host']);peaks.append(x['peak_gpu_mib'])
 assert len(set(initial))==1,'UNMATCHED_INITIAL_HOST'
 (H/ds/'PREFLIGHT57.json').write_text(json.dumps(dict(state='PASS',six_arms=ARMS,paired_host_initialization=True,maximum_peak_gpu_mib=max(peaks),test_opened=False),indent=2))
def fit(job):
 ds,arm,seed=job;p=H/ds/'results'/arm/('seed%d'%seed)/'result.json'
 if p.exists():assert json.loads(p.read_text())['state']=='COMPLETE';return
 adopted=ADOPT.pop('train|'+ds+'|'+arm+'|'+str(seed),None)
 if adopted:
  proc=Path('/proc')/str(adopted)
  while proc.exists():
   try:
    if (proc/'stat').read_text().split()[2]=='Z':break
   except OSError:break
   time.sleep(3)
  assert p.exists() and json.loads(p.read_text())['state']=='COMPLETE','ADOPTED_TRAINING_FAILED';return
 execute('train',ds,arm,seed)
def main():
 jobs=[(ds,a,s) for ds,s in JOBS for a in ARMS]
 with concurrent.futures.ThreadPoolExecutor(max_workers=1) as cpu:
  pre=cpu.submit(execute,'host',JOBS[1][0]) if len(JOBS)>1 else None
  for index,(ds,seed) in enumerate(JOBS):
   if index and pre:pre.result()
   prepare(ds,seed)
   free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip().splitlines()[0]);peak=json.loads((H/ds/'PREFLIGHT57.json').read_text())['maximum_peak_gpu_mib']
   owned={int(v) for k,v in ADOPT.items() if k.startswith('train|'+ds+'|')}
   if owned:
    for line in subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,used_memory','--format=csv,noheader,nounits'],text=True).splitlines():
     parts=line.split(',')
     if int(parts[0].strip()) in owned:free+=int(parts[1].strip())
   max_workers=min(MAX,max(1,int((free-2000)//max(peak*1.5,1500))))
   block=[(ds,a,seed) for a in ARMS];write(dict(state='TRAINING',jobs=block,controller_pid=os.getpid(),max_concurrent=max_workers,test_opened=False))
   with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:list(pool.map(fit,block))
 write(dict(state='COMPLETE_ASSIGNED_SHARD',jobs=jobs,completed=len(jobs),test_opened=False));(H/'SHARD_COMPLETE57.json').write_text(json.dumps(dict(state='COMPLETE',jobs=jobs,test_opened=False)))
if __name__=='__main__':
 try:main()
 except Exception:write(dict(state='FAILED',traceback=traceback.format_exc(),test_opened=False));raise
