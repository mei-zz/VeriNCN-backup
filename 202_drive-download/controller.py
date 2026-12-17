"""Fixed J coverage: nine CiteSeer and nine collab fits, matched live controls."""
import os,sys,json,time,subprocess,traceback,shutil
from pathlib import Path
H=Path(__file__).resolve().parent;os.chdir(H.parent)
ARMS=['COALITION','ROLE_RANDOM','FULL_EVENT']
def write(name,obj):
 p=H/name;t=p.with_suffix('.tmp');t.write_text(json.dumps(obj,indent=2));t.replace(p)
def run(script,args,log,state):
 with (H/log).open('a') as f:
  p=subprocess.Popen([sys.executable,str(H/script)]+args,stdout=f,stderr=subprocess.STDOUT)
  write('STATUS.json',dict(state=state,pid=os.getpid(),worker_pid=p.pid,script=script,args=args,total=18,test_opened=False))
  rc=p.wait()
 if rc:raise RuntimeError(str([script,args,rc,log]))
def main():
 run('restore_citation.py',[],'restore_citation.log','RESTORING_FROZEN_CACHES')
 # CPU-only collab event construction overlaps CiteSeer GPU training.
 class Existing:
  def __init__(self,pid):self.pid=pid
  def wait(self):
   while (Path('/proc')/str(self.pid)).exists():
    stat=Path('/proc')/str(self.pid)/'stat'
    if stat.exists() and stat.read_text().split()[2]=='Z':break
    time.sleep(5)
   return 0 if (H/'collab/cache/ROLE_READY.json').exists() else 1
 previous=H/'PREPARATION_PID.json';existing=None
 if previous.exists():
  pid=json.loads(previous.read_text()).get('collab_prepare_pid');proc=Path('/proc')/str(pid)/'cmdline'
  if proc.exists() and str(H/'collab.py').encode() in proc.read_bytes():existing=pid
 if existing:background=Existing(existing)
 else:
  background_log=(H/'collab_prepare.log').open('a')
  background=subprocess.Popen([sys.executable,str(H/'collab.py'),'prepare'],stdout=background_log,stderr=subprocess.STDOUT)
 write('PREPARATION_PID.json',dict(collab_prepare_pid=background.pid,controller_pid=os.getpid(),test_opened=False))
 completed=[]
 for ds,script in [('citeseer','citation.py'),('collab','collab.py')]:
  if ds=='citeseer':run(script,['prepare'],ds+'_prepare.log','PREPARING')
  else:
   write('STATUS.json',dict(state='WAITING_CPU_PREPARATION',pid=os.getpid(),worker_pid=background.pid,completed=completed,total=18,test_opened=False))
   if background.wait():raise RuntimeError('Collab event preparation failed: collab_prepare.log')
  for arm in ARMS:
   check=H/ds/'smoke'/arm/('seed0/SMOKE.json' if ds=='citeseer' else 'SMOKE.json')
   if not check.exists():run(script,['smoke','--arm',arm],ds+'_'+arm+'_smoke.log','PREFLIGHT')
   assert json.loads(check.read_text())['state']=='PASS'
  write(ds+'_PREFLIGHT.json',dict(state='PASS',dataset=ds,arms=ARMS,test_opened=False))
  for seed in range(3):
   for arm in ARMS:
    result=H/ds/'results'/arm/('seed%d'%seed)/'result.json'
    if not result.exists():
     if shutil.disk_usage(H).free<3*2**30:raise RuntimeError('Disk reserve below 3GiB')
     # One worker: collab's exact event bank and large full-graph decoder share GPU.
     run(script,['train','--arm',arm,'--seed',str(seed)],'%s_%s_seed%d.log'%(ds,arm,seed),'TRAINING')
    completed.append([ds,arm,seed]);write('COMPLETION_LEDGER.json',dict(completed=completed,total=18,test_opened=False))
 write('PREFLIGHT.json',dict(state='PASS',datasets=['citeseer','collab'],arms=ARMS,test_opened=False))
 rows=[]
 for ds,arm,seed in completed:
  x=json.loads((H/ds/'results'/arm/('seed%d'%seed)/'result.json').read_text());rows.append(dict(dataset=ds,arm=arm,seed=seed,result=x))
 write('SUMMARY.json',dict(state='COMPLETE',per_seed=rows,primary_fixed_epoch=100,test_opened=False))
 write('STATUS.json',dict(state='COMPLETE',completed=18,total=18,test_opened=False))
if __name__=='__main__':
 try:main()
 except Exception:write('ERROR.json',dict(state='FAILED',traceback=traceback.format_exc(),test_opened=False));raise
