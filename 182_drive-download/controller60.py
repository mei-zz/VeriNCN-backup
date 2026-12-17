import os,json,time,subprocess,traceback
from pathlib import Path
H=Path(__file__).resolve().parent;JOBS=json.loads(os.environ['J60_JOBS']);PY=os.environ['J60_PY'];ARMS=['CLEAN_CONTINUE','AUG_CONTINUE','AUG_POINT_KD','AUG_MARGIN_KD']
def write(p,o):
 tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(o,indent=2));os.replace(tmp,p)
def execute(command,ds,seed,arm=None):
 if command=='train' and (H/'results'/ds/('seed%d'%seed)/arm/'result.json').exists():return
 args=[PY,'-u',str(H/'runner60.py'),command,'--dataset',ds,'--seed',str(seed)]
 if arm:args+=['--arm',arm]
 env=os.environ.copy();rt=env.get('J60_RUNTIME')
 if rt:
  root=Path(rt);env['PYTHONHOME']=rt;env.pop('PYTHONPATH',None);env['LD_LIBRARY_PATH']=':'.join([str(root/'lib')]+[str(p) for p in (root/'lib/python3.12/site-packages/nvidia').glob('*/lib')])
 with (H/('%s_%s_%s_%s.log'%(command,ds,seed,arm))).open('a') as f:p=subprocess.Popen(args,cwd=str(H.parent),stdout=f,stderr=f,stdin=subprocess.DEVNULL,env=env)
 write(H/'STATUS60.json',dict(state='PREFLIGHT' if command=='preflight' else 'TRAINING',dataset=ds,seed=seed,arm=arm,worker_pid=p.pid,controller_pid=os.getpid(),jobs=JOBS,test_opened=False))
 assert p.wait()==0,('WORKER_FAILED',command,ds,seed,arm)
try:
 if os.environ.get('J60_ADOPT_WORKER'):
  adopted=json.loads(os.environ['J60_ADOPT_WORKER']);proc=Path('/proc')/str(adopted['pid'])
  while proc.exists():
   try:
    if (proc/'stat').read_text().split()[2]=='Z':break
   except OSError:break
   time.sleep(1)
  expected=H/adopted['expected'];assert expected.exists(),'ADOPTED_WORKER_DID_NOT_COMPLETE';assert json.loads(expected.read_text())['state'] in ['COMPLETE','PASS']
 for ds,seed in JOBS:
  execute('preflight',ds,seed)
  for arm in ARMS:execute('train',ds,seed,arm)
 write(H/'STATUS60.json',dict(state='COMPLETE',jobs=JOBS,assigned_fits=4*len(JOBS),controller_pid=os.getpid(),test_opened=False))
except BaseException:
 error=traceback.format_exc();write(H/'ERROR60.json',dict(error=error,test_opened=False));write(H/'STATUS60.json',dict(state='FAILED',error=error,jobs=JOBS,test_opened=False));raise
