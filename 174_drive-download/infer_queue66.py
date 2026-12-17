"""Bounded read-only inference queue, not a training controller."""
from pathlib import Path
import json,subprocess,sys,time,os
P=Path(__file__).resolve().parent
def main():
 jobs=json.loads((P/'INFERENCE_JOBS.json').read_text());done=[];failed=[];running=[];pending=list(jobs);logs=P/'logs';logs.mkdir(exist_ok=True)
 while pending or running:
  for item in list(running):
   rc=item['p'].poll()
   if rc is not None:
    running.remove(item);(done if rc==0 else failed).append(dict(item['j'],exit=rc))
  if pending and len(running)<2:
   free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits']).decode().strip())
   if free>4500:
    j=pending.pop(0)
    with (logs/(j['dataset']+'_'+j['arm']+'_seed%d.log'%j['seed'])).open('a') as f:
     p=subprocess.Popen([sys.executable,str(P/'extract66.py'),'--dataset',j['dataset'],'--seed',str(j['seed']),'--arm',j['arm']],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
    running.append(dict(j=j,p=p));time.sleep(3)
  status=dict(state='INFERENCE_RUNNING' if pending or running else 'COMPLETE_WITH_ERRORS' if failed else 'COMPLETE',pid=os.getpid(),pending=pending,running=[dict(x['j'],pid=x['p'].pid) for x in running],done=done,failed=failed,neural_training=0,test_opened=False)
  t=P/'INFERENCE_STATUS66.json.tmp';t.write_text(json.dumps(status,indent=2));os.replace(t,P/'INFERENCE_STATUS66.json');time.sleep(3)
if __name__=='__main__':main()
