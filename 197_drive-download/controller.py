"""Bounded 24-fit queue. Never stops unrelated GPU processes."""
import os,sys,json,time,subprocess,traceback,shutil
from pathlib import Path
H=Path(__file__).resolve().parent
os.chdir(H.parent)
def write(name,obj):
 p=H/name;t=p.with_suffix('.tmp');t.write_text(json.dumps(obj,indent=2));t.replace(p)
def gpu():return int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits']).decode().strip().splitlines()[0])
def run(args,log):
 with (H/log).open('a') as out:r=subprocess.run([sys.executable,str(H/'runner.py')]+args,stdout=out,stderr=subprocess.STDOUT)
 if r.returncode:raise RuntimeError('Worker failed: '+str(args)+'; log='+log)
def main():
 write('STATUS.json',dict(state='PREPARING',pid=os.getpid(),total=24,test_opened=False))
 for ds in ['cora','pubmed']:run(['prepare','--dataset',ds],ds+'_prepare.log')
 peaks={};audits={}
 for ds in ['cora','pubmed']:
  peaks[ds]=0;audits[ds]={}
  for arm in ['RESP_SET','RAW_SET','RESID_RESP','RESID_PERM']:
   f=H/ds/'smoke'/arm/'seed0/SMOKE.json'
   if not f.exists():run(['smoke','--dataset',ds,'--arm',arm],ds+'_'+arm+'_smoke.log')
   m=json.loads(f.read_text());assert m['state']=='PASS';peaks[ds]=max(peaks[ds],m['peak_gpu_mib'])
   audits[ds][arm]=json.loads((f.parent/'PARAMETER_AUDIT.json').read_text())
  aa=audits[ds];assert len({a['initial_actual_host_hash'] for a in aa.values()})==1;assert len({a['initial_new_head_hash'] for a in aa.values()})==1;assert len({a['total_parameters'] for a in aa.values()})==1
 write('PARAMETER_MATCH.json',dict(state='PASS',audit=audits,peaks=peaks,test_opened=False))
 queue=[(ds,arm,seed) for seed in range(3) for arm in ['RESP_SET','RAW_SET','RESID_RESP','RESID_PERM'] for ds in ['cora','pubmed']];running=[];complete=[]
 while queue or running:
  for pr,job,log in list(running):
   if pr.poll() is None:continue
   running.remove((pr,job,log));ds,arm,s=job
   if pr.returncode!=0 or not (H/ds/'results'/arm/('seed%d'%s)/'result.json').exists():
    write('STATUS.json',dict(state='FAILED_DRAINING',failed=job,log=log,running=[x[1] for x in running],test_opened=False))
    for other,_,_ in running:other.wait()
    raise RuntimeError('Training failed '+str(job))
   complete.append(job)
  if queue and len(running)<2:
   ds,arm,s=queue[0]
   if shutil.disk_usage(H).free<768*2**20:raise RuntimeError('Disk reserve below 768 MiB')
   if gpu()>max(2500,int(peaks[ds]*1.4))+1300:
    queue.pop(0);result=H/ds/'results'/arm/('seed%d'%s)/'result.json'
    if result.exists():complete.append((ds,arm,s))
    else:
     log='%s_%s_seed%d.log'%(ds,arm,s)
     with (H/log).open('a') as out:pr=subprocess.Popen([sys.executable,str(H/'runner.py'),'train','--dataset',ds,'--arm',arm,'--seed',str(s)],stdout=out,stderr=subprocess.STDOUT)
     running.append((pr,(ds,arm,s),log))
  write('STATUS.json',dict(state='RUNNING' if running else 'WAITING_GPU',pid=os.getpid(),total=24,completed=len(complete),queued=len(queue),running=[dict(pid=x[0].pid,job=x[1]) for x in running],gpu_free_mib=gpu(),test_opened=False))
  time.sleep(10)
 rows=[]
 for ds,arm,s in complete:
  r=json.loads((H/ds/'results'/arm/('seed%d'%s)/'result.json').read_text());rows.append(dict(dataset=ds,arm=arm,seed=s,metrics=r['validation']['100'],seconds=r['seconds']))
 write('SUMMARY.json',dict(state='COMPLETE',per_seed=rows,test_opened=False,primary_fixed_epoch=100))
 write('STATUS.json',dict(state='COMPLETE',completed=24,total=24,test_opened=False))
if __name__=='__main__':
 try:main()
 except Exception:
  write('ERROR.json',dict(state='FAILED',traceback=traceback.format_exc(),test_opened=False));raise

