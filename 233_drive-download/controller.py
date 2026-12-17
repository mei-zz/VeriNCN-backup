import sys,subprocess,time,json,os,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def state(d):
 p=HERE/'STATUS.json';t=p.with_suffix('.tmp');t.write_text(json.dumps(d,indent=2));os.replace(t,p)
def main():
 for n in ['logs','results','cache','reports']:(HERE/n).mkdir(exist_ok=True)
 with (HERE/'logs/prepare.log').open('a') as f:
  p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'prepare'],stdout=f,stderr=subprocess.STDOUT);state(dict(state='PREPARING',pid=p.pid,test_opened=False));assert p.wait()==0,'FEATURE_PREPARATION_FAILED'
 queue=[(s,a) for s in range(3) for a in ['ADAPTIVE','ORDINARY_MLP','SHUFFLED_CONDITION']];active=[]
 while queue or active:
  for item in tuple(active):
   p,f,s,a=item
   if p.poll() is not None:f.close();active.remove(item);assert p.returncode==0,'WORKER_FAILED '+a+str(s)
  if queue and len(active)<2:
   free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip().splitlines()[0])
   if free>5500:
    s,a=queue.pop(0);f=(HERE/'logs'/(a+'_seed%d.log'%s)).open('a');p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'train','--seed',str(s),'--arm',a],stdout=f,stderr=subprocess.STDOUT);active.append((p,f,s,a))
  state(dict(state='RUNNING',completed=sum(1 for p in (HERE/'results').glob('*/*/result.json')),total=9,pending=len(queue),active=[dict(pid=p.pid,seed=s,arm=a) for p,_,s,a in active],test_opened=False));time.sleep(4)
 state(dict(state='COMPLETE',completed=9,total=9,test_opened=False,next_step='REVIEW_ADAPTIVE_VS_ORIGINAL_MLP_SHUFFLE_NO_AUTO_EXTENSION'))
if __name__=='__main__':
 try:main()
 except Exception:state(dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
