import os,sys,json,time,subprocess,shutil,traceback
from pathlib import Path
H=Path(__file__).resolve().parent;os.chdir(H.parent)
ARMS=['MEMBER_K','MEMBER_PERM','SAME_ROLE_SIZE','REMAINDER_COS'];DS=['cora','pubmed'];TOTAL=24
def write(name,obj):
 p=H/name;t=p.with_suffix('.tmp');t.write_text(json.dumps(obj,indent=2));t.replace(p)
def run(args,log):
 with (H/log).open('a') as f:z=subprocess.run([sys.executable,str(H/'runner.py')]+args,stdout=f,stderr=subprocess.STDOUT)
 if z.returncode:raise RuntimeError('WORKER_FAILED '+str(args)+' '+log)
def freegpu():return int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits']).decode().strip().splitlines()[0])
def main():
 write('STATUS.json',dict(state='PRECHECK',pid=os.getpid(),total=TOTAL,test_opened=False))
 if shutil.disk_usage(H).free<6*2**30:raise RuntimeError('DISK_PREPROCESS_RESERVE_LT6GIB')
 with (H/'toy.log').open('a') as f:subprocess.run([sys.executable,str(H/'toy_sanity.py')],stdout=f,stderr=subprocess.STDOUT,check=True)
 assert json.loads((H/'TOY_SANITY.json').read_text())['state']=='PASS'
 peaks={};audit={}
 for ds in DS:
  write('STATUS.json',dict(state='PREPARING',dataset=ds,total=TOTAL,test_opened=False));run(['prepare','--dataset',ds],ds+'_prepare.log');run(['power','--dataset',ds],ds+'_power.log')
  for arm in ARMS:
   write('STATUS.json',dict(state='SMOKE',dataset=ds,arm=arm,total=TOTAL,test_opened=False))
   if not (H/ds/'smoke'/arm/'seed0/SMOKE.json').exists():run(['smoke','--dataset',ds,'--arm',arm],ds+'_'+arm+'_smoke.log')
  a={arm:json.loads((H/ds/'smoke'/arm/'seed0/PARAMETER_AUDIT.json').read_text()) for arm in ARMS}
  for field in ['total_parameters','initial_actual_host_hash','initial_new_head_hash']:assert len({v[field] for v in a.values()})==1,field
  peaks[ds]=max(json.loads((H/ds/'smoke'/arm/'seed0/SMOKE.json').read_text())['peak_gpu_mib'] for arm in ARMS);audit[ds]=a
 write('PARAMETER_MATCH.json',dict(state='PASS',audit=audit,peaks=peaks,test_opened=False))
 capacity=freegpu();queue=[(ds,arm,s) for s in range(3) for arm in ARMS for ds in ['pubmed','cora']];running=[];done=[];failures=[];attempt={};limit=4;drain=False
 def reserve(ds):return max(1000,int(peaks[ds]*1.35)+512)
 while queue or running:
  for item in list(running):
   pr,job,log=item;code=pr.poll()
   if code is None:continue
   running.remove(item);ds,arm,s=job;dest=H/ds/'results'/arm/('seed%d'%s)
   if code==0 and (dest/'result.json').exists():done.append(job)
   else:
    txt=log.read_text(errors='replace');oom='out of memory' in txt.lower() or 'CUBLAS_STATUS_ALLOC_FAILED' in txt;failures.append(dict(job=job,code=code,oom=oom,log=str(log)))
    if oom and attempt[str(job)]==1:
     if dest.exists():dest.rename(dest.with_name(dest.name+'_oom_attempt1'))
     queue.insert(0,job);limit=1;drain=True
    else:
     write('STATUS.json',dict(state='FAILED_DRAINING',failures=failures,test_opened=False))
     for child,_,_ in running:child.wait()
     raise RuntimeError('FAILED '+str(job))
  if drain and not running:drain=False
  while queue and len(running)<limit and not drain:
   job=queue[0];ds,arm,s=job;needed=reserve(ds)
   if freegpu()<needed+1600 or sum(reserve(j[0]) for _,j,_ in running)+needed>capacity-1600:break
   if shutil.disk_usage(H).free<4*2**30:raise RuntimeError('DISK_RESERVE_LT4GIB')
   queue.pop(0)
   if (H/ds/'results'/arm/('seed%d'%s)/'result.json').exists():done.append(job);continue
   attempt[str(job)]=attempt.get(str(job),0)+1;log=H/('%s_%s_seed%d_attempt%d.log'%(ds,arm,s,attempt[str(job)]))
   with log.open('w') as f:pr=subprocess.Popen([sys.executable,str(H/'runner.py'),'train','--dataset',ds,'--arm',arm,'--seed',str(s)],stdout=f,stderr=subprocess.STDOUT)
   running.append((pr,job,log));time.sleep(5)
  write('STATUS.json',dict(state='RUNNING',pid=os.getpid(),total=TOTAL,completed=len(done),queued=len(queue),running=[dict(pid=pr.pid,job=job) for pr,job,_ in running],max_workers=limit,failures=failures,test_opened=False));time.sleep(10)
 rows=[]
 for ds in DS:
  for arm in ARMS:
   for s in range(3):
    a=json.loads((H/ds/'results'/arm/('seed%d'%s)/'result.json').read_text());rows.append(dict(dataset=ds,arm=arm,seed=s,**a['validation']['100']))
 write('SUMMARY.json',dict(state='COMPLETE',rows=rows,primary_metrics=['ap','auc'],primary_fixed_epoch=100,test_opened=False));write('STATUS.json',dict(state='COMPLETE',completed=TOTAL,total=TOTAL,failures=failures,test_opened=False))
if __name__=='__main__':
 try:main()
 except Exception:
  write('ERROR.json',dict(state='FAILED',traceback=traceback.format_exc(),test_opened=False));raise
