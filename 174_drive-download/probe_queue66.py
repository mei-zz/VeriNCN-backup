"""Run only authorized CPU diagnostic fits after frozen inference is ready."""
from pathlib import Path
import json,subprocess,sys,time,os
P=Path(__file__).resolve().parent
def main():
 jobs=json.loads((P/'INFERENCE_JOBS.json').read_text());pending=list(dict.fromkeys((j['dataset'],j['seed']) for j in jobs));running=[];done=[];failed=[]
 while pending or running:
  for item in list(running):
   if item[1].poll() is not None:
    running.remove(item);(done if item[1].returncode==0 else failed).append(item[0])
  for ds,seed in list(pending):
   if len(running)>=2:break
   d=P/'data'/ds/('seed%d'%seed)
   if any((d/(a+'_ERROR.json')).exists() for a in ['M01','M11']):pending.remove((ds,seed));failed.append((ds,seed));continue
   if not all((d/(a+'_READY.json')).exists() for a in ['M01','M11']):continue
   pending.remove((ds,seed))
   with (P/'logs'/(ds+'_seed%d_CPU.log'%seed)).open('a') as f:
    p=subprocess.Popen([sys.executable,str(P/'probe66.py'),'--dataset',ds,'--seed',str(seed)],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
   running.append(((ds,seed),p))
  j=dict(state='CPU_DIAGNOSTICS_RUNNING' if pending or running else 'COMPLETE_WITH_ERRORS' if failed else 'COMPLETE',pending=pending,running=[dict(dataset=x[0][0],seed=x[0][1],pid=x[1].pid) for x in running],done=done,failed=failed,neural_training=0,test_opened=False)
  tmp=P/'CPU_STATUS66.json.tmp';tmp.write_text(json.dumps(j,indent=2));os.replace(tmp,P/'CPU_STATUS66.json');time.sleep(3)
if __name__=='__main__':main()
