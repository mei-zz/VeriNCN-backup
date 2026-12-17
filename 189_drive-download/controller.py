import os,sys,json,time,subprocess,traceback,shutil
from pathlib import Path
H=Path(__file__).resolve().parent;os.chdir(H.parent)
DS=['cora','pubmed'];VERSIONS=['NCNC','M0','RESP_SET','COALITION','MEMBER_K','REMAINDER_COS']
def write(name,obj):
 p=H/name;t=p.with_suffix('.tmp');t.write_text(json.dumps(obj,indent=2));t.replace(p)
def launch(script,args,log):
 with (H/log).open('a') as f:return subprocess.Popen([sys.executable,str(H/script)]+args,stdout=f,stderr=subprocess.STDOUT)
def command(script,args,log):
 p=launch(script,args,log);code=p.wait()
 if code:raise RuntimeError('FAILED '+script+' '+str(args)+' see '+log)
def gpu_free():return int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits']).decode().strip().splitlines()[0])
def checks():
 queue=[(ds,v) for ds in DS for v in VERSIONS];running=[];done=[]
 while queue or running:
  for item in list(running):
   pr,job=item
   if pr.poll() is None:continue
   running.remove(item)
   if pr.returncode:raise RuntimeError('CHECK_FAILED '+str(job))
   done.append(job)
  while queue and len(running)<3 and gpu_free()>4500:
   ds,v=queue.pop(0)
   if (H/'checks'/ds/v/'seed0/COMPLETE.json').exists():done.append((ds,v));continue
   pr=launch('evaluate.py',['--dataset',ds,'--version',v,'--check'],ds+'_'+v+'_check.log');running.append((pr,(ds,v)));time.sleep(5)
  write('STATUS.json',dict(state='CHECKPOINT_REPLAY_AND_VIEW_CHECK',checks_completed=len(done),checks_total=12,running=[j for _,j in running],test_opened=False));time.sleep(3)
 write('PRECHECK.json',dict(state='PASS',families=6,datasets=2,checks=12,zero_deletion_score_replay=True,thirty_percent_finite_decoding=True,test_opened=False))

def main():
 if shutil.disk_usage(H).free<5*2**30:raise RuntimeError('DISK_SPACE_LT5GIB')
 write('STATUS.json',dict(state='PREPARING_PILOT_VIEWS',pid=os.getpid(),test_opened=False))
 command('tests_metrics.py',[],'metrics_tests.log')
 for ds in DS:
  for rate in [0,.3]:command('build_view.py',['--dataset',ds,'--rate',str(rate),'--perturb-seed','0'],ds+'_pilot_build.log')
 checks()
 views=[(ds,rate,s) for s in range(3) for rate in [.1,.2,.3] for ds in ['pubmed','cora'] if not (rate==.3 and s==0)]
 jobs=[(ds,v,s) for s in range(3) for v in VERSIONS for ds in ['pubmed','cora']]
 cpu=[];gpu=[];done=[];built=[];fail=[];attempts={};limit=3;drain=False
 while views or jobs or cpu or gpu:
  for item in list(cpu):
   pr,job=item
   if pr.poll() is None:continue
   cpu.remove(item)
   if pr.returncode:raise RuntimeError('VIEW_BUILD_FAILED '+str(job))
   built.append(job)
  for item in list(gpu):
   pr,job,log=item;code=pr.poll()
   if code is None:continue
   gpu.remove(item);ds,v,s=job
   if code==0 and (H/'results'/ds/v/('seed%d'%s)/'COMPLETE.json').exists():done.append(job)
   else:
    txt=(H/log).read_text(errors='replace');oom='out of memory' in txt.lower() or 'CUBLAS_STATUS_ALLOC_FAILED' in txt;fail.append(dict(job=job,code=code,oom=oom,log=log))
    if oom and attempts[str(job)]==1:
     d=H/'results'/ds/v/('seed%d'%s)
     if d.exists():d.rename(d.with_name(d.name+'_oom_attempt1'))
     jobs.insert(0,job);limit=1;drain=True
    else:raise RuntimeError('EVAL_FAILED '+str(job))
  if drain and not gpu:drain=False
  if shutil.disk_usage(H).free<3*2**30:raise RuntimeError('DISK_RESERVE_LT3GIB')
  while views and len(cpu)<2:
   ds,rate,s=views.pop(0);args=['--dataset',ds,'--rate',str(rate),'--perturb-seed',str(s)];pr=launch('build_view.py',args,'%s_drop%d_s%d_build.log'%(ds,round(rate*100),s));cpu.append((pr,(ds,rate,s)))
  while jobs and len(gpu)<limit and not drain and gpu_free()>4500:
   job=jobs.pop(0);ds,v,s=job
   if (H/'results'/ds/v/('seed%d'%s)/'COMPLETE.json').exists():done.append(job);continue
   attempts[str(job)]=attempts.get(str(job),0)+1;log='%s_%s_seed%d_attempt%d.log'%(ds,v,s,attempts[str(job)]);pr=launch('evaluate.py',['--dataset',ds,'--version',v,'--seed',str(s)],log);gpu.append((pr,job,log));time.sleep(5)
  write('STATUS.json',dict(state='RUNNING_FROZEN_MISSING_STRUCTURE_DIAGNOSTIC',pid=os.getpid(),model_jobs_completed=len(done),model_jobs_total=36,unique_evaluations_expected=360,view_builders=[dict(pid=p.pid,job=j) for p,j in cpu],gpu_workers=[dict(pid=p.pid,job=j) for p,j,_ in gpu],remaining_model_jobs=len(jobs),remaining_views=len(views),failures=fail,test_opened=False,new_training=False));time.sleep(5)
 command('summarize.py',[],'summary.log');write('STATUS.json',dict(state='COMPLETE',model_jobs_completed=36,unique_evaluations=360,failures=fail,test_opened=False,new_training=False))
if __name__=='__main__':
 try:main()
 except Exception:
  write('ERROR.json',dict(state='FAILED',traceback=traceback.format_exc(),test_opened=False));raise
