import subprocess,sys,json,time,os,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def state(d):
 p=HERE/'STATUS.json';tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(d,indent=2));os.replace(tmp,p)
def main():
 for name in ['logs','cache','results','reports']:(HERE/name).mkdir(exist_ok=True)
 with (HERE/'logs/prepare.log').open('a') as f:ret=subprocess.call([sys.executable,'-u',str(HERE/'runner.py'),'prepare'],stdout=f,stderr=subprocess.STDOUT)
 assert ret==0,'PREPARATION_FAILED'
 active=[]
 for seed in range(3):
  if (HERE/'results'/('seed%d'%seed)/'result.json').is_file():continue
  f=(HERE/'logs'/('seed%d.log'%seed)).open('a');p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'train','--seed',str(seed)],stdout=f,stderr=subprocess.STDOUT);active.append((p,f,seed))
 while active:
  for item in tuple(active):
   p,f,seed=item
   if p.poll() is not None:
    f.close();active.remove(item);assert p.returncode==0,'SEED_FAILED '+str(seed)
  state(dict(state='RUNNING',active=[dict(pid=p.pid,seed=s) for p,_,s in active],completed=sum((HERE/'results'/('seed%d'%s)/'result.json').is_file() for s in range(3)),total=3,test_opened=False,full_author_expert_roster=False));time.sleep(4)
 state(dict(state='COMPLETE',completed=3,total=3,test_opened=False,full_author_expert_roster=False,next_step='REVIEW_MATCHED_CALIBRATION_TAIL_COMPARISON'))
if __name__=='__main__':
 try:main()
 except Exception:state(dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
