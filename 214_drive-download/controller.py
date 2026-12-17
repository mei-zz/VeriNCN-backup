import os,sys,json,time,subprocess,traceback,shutil,hashlib
from pathlib import Path
H=Path(__file__).resolve().parent
os.chdir(H.parent)
def write(name,obj):
 p=H/name;t=p.with_suffix('.tmp');t.write_text(json.dumps(obj,indent=2));t.replace(p)
def command(args,log):
 with open(H/log,'a') as f:
  z=subprocess.run([sys.executable,str(H/'runner.py')]+args,stdout=f,stderr=subprocess.STDOUT)
 if z.returncode:raise RuntimeError('FAILED '+str(args)+' see '+log)
def gpu():
 return int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits']).decode().strip().splitlines()[0])
def main():
 write('STATUS.json',dict(state='PREPARING',pid=os.getpid(),total=18,test_opened=False))
 for ds in ['cora','pubmed']:
  command(['prepare','--dataset',ds],ds+'_prepare.log')
  write('STATUS.json',dict(state='SMOKE_CHECK',dataset=ds,total=18,test_opened=False))
  for arm in ['RESP_SET','RAW_SET','M0']:
   p=H/ds/'smoke'/arm/'seed0/SMOKE.json'
   if not p.exists():command(['smoke','--dataset',ds,'--arm',arm,'--seed','0'],ds+'_'+arm+'_smoke.log')
   s=json.loads(p.read_text());assert s['state']=='PASS'
 # Enforce same host initialization and exact capacity within each dataset.
 audit={};peaks={}
 for ds in ['cora','pubmed']:
  a={arm:json.loads((H/ds/'smoke'/arm/'seed0/PARAMETER_AUDIT.json').read_text()) for arm in ['M0','RESP_SET','RAW_SET']}
  assert len({v['initial_actual_host_hash'] for v in a.values()})==1
  assert a['RESP_SET']['total_parameters']==a['RAW_SET']['total_parameters']==a['M0']['total_parameters']+1169
  assert a['RESP_SET']['initial_new_head_hash']==a['RAW_SET']['initial_new_head_hash']
  audit[ds]=a;peaks[ds]=max(json.loads((H/ds/'smoke'/arm/'seed0/SMOKE.json').read_text())['peak_gpu_mib'] for arm in a)
 write('PARAMETER_MATCH.json',dict(state='PASS',datasets=audit,peak_gpu_mib=peaks,test_opened=False))
 queue=[(ds,arm,s) for s in range(3) for arm in ['RESP_SET','RAW_SET','M0'] for ds in ['pubmed','cora']]
 running=[];complete=[];failures=[];attempts={};limit=4;oom_pending=False
 while queue or running:
  for item in list(running):
   proc,job,log=item
   code=proc.poll()
   if code is None:continue
   running.remove(item);ds,arm,s=job;result=H/ds/'results'/arm/('seed%d'%s)/'result.json'
   if code==0 and result.exists():complete.append(job)
   else:
    text=log.read_text(errors='replace');oom='out of memory' in text.lower() or 'CUBLAS_STATUS_ALLOC_FAILED' in text
    failures.append(dict(job=job,returncode=code,oom=oom,log=str(log)))
    if oom and attempts.get(str(job),0)<2:
     old=H/ds/'results'/arm/('seed%d'%s)
     if old.exists():old.rename(old.with_name(old.name+'_oom_attempt1'))
     queue.insert(0,job);limit=1;oom_pending=True
    else:
     write('STATUS.json',dict(state='FAILED_DRAINING',failed=failures,running=[x[1] for x in running],test_opened=False))
     for pr,_,_ in running:pr.wait()
     raise RuntimeError('Nonrecoverable worker failure '+str(job))
  if oom_pending and not running:oom_pending=False
  while queue and len(running)<limit and not oom_pending:
   if shutil.disk_usage(H).free<4*2**30:raise RuntimeError('DISK_RESERVE_BELOW_4_GIB')
   job=queue[0];ds,arm,s=job
   if gpu()<max(2200,int(peaks[ds]*1.35))+1600:break
   queue.pop(0);result=H/ds/'results'/arm/('seed%d'%s)/'result.json'
   if result.exists():complete.append(job);continue
   attempts[str(job)]=attempts.get(str(job),0)+1
   log=H/('%s_%s_seed%d_attempt%d.log'%(ds,arm,s,attempts[str(job)]))
   with log.open('w') as out:proc=subprocess.Popen([sys.executable,str(H/'runner.py'),'train','--dataset',ds,'--arm',arm,'--seed',str(s)],stdout=out,stderr=subprocess.STDOUT)
   running.append((proc,job,log));time.sleep(6)
  write('STATUS.json',dict(state='RUNNING',pid=os.getpid(),total=18,completed=len(complete),running=[dict(pid=x[0].pid,job=x[1]) for x in running],queued=len(queue),gpu_free_mib=gpu(),max_workers=limit,failures=failures,test_opened=False))
  time.sleep(10)
 rows=[];contrasts={}
 for ds in ['cora','pubmed']:
  vals={}
  for arm in ['M0','RESP_SET','RAW_SET']:
   vals[arm]=[]
   for seed in range(3):
    r=json.loads((H/ds/'results'/arm/('seed%d'%seed)/'result.json').read_text());v=r['validation']['100'];vals[arm].append(v);rows.append(dict(dataset=ds,arm=arm,seed=seed,**v))
  contrasts[ds]={}
  for ref in ['M0','RAW_SET']:
   contrasts[ds][ref]={}
   for m in vals[ref][0]:
    d=[vals['RESP_SET'][s][m]-vals[ref][s][m] for s in range(3)];contrasts[ds][ref][m]=dict(paired=d,mean=sum(d)/3,wins=sum(x<0 if m=='ce' else x>0 for x in d))
 write('SUMMARY.json',dict(state='COMPLETE',per_seed=rows,contrasts=contrasts,primary_fixed_epoch=100,test_opened=False))
 write('STATUS.json',dict(state='COMPLETE',completed=18,total=18,failures=failures,test_opened=False))
if __name__=='__main__':
 try:main()
 except Exception:
  write('ERROR.json',dict(state='FAILED',traceback=traceback.format_exc(),test_opened=False));raise
