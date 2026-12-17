"""Bounded18-fit controller with smoke gates and memory admission."""
import csv,json,os,shutil,subprocess,sys,time,traceback
from pathlib import Path
H=Path(__file__).resolve().parent
def write(name,obj):
 p=H/name;t=p.with_suffix('.tmp');t.write_text(json.dumps(obj,indent=2));t.replace(p)
def gpu():return int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits']).decode().splitlines()[0])
def launch(command,ds,arm,seed,log):
 with (H/log).open('w') as out:return subprocess.Popen([sys.executable,str(H/'runner.py'),command,'--dataset',ds,'--arm',arm,'--seed',str(seed)],stdout=out,stderr=subprocess.STDOUT)
def main():
 os.chdir(H.parent);arms=['FROZEN_RAW','FROZEN_RESP','JOINT_RESP'];peaks={};audit={}
 write('STATUS.json',dict(state='SMOKE_CHECK',pid=os.getpid(),total=18,test_opened=False))
 for ds in ['cora','pubmed']:
  audit[ds]={};peaks[ds]=0
  for arm in arms:
   dest=H/ds/'smoke'/arm/'seed0'
   if not (dest/'SMOKE.json').exists():
    pr=launch('smoke',ds,arm,0,ds+'_'+arm+'_smoke.log');assert pr.wait()==0,('SMOKE_FAILED',ds,arm)
   sm=json.loads((dest/'SMOKE.json').read_text());assert sm['state']=='PASS'
   if arm.startswith('FROZEN'):assert sm['host_state_unchanged']
   audit[ds][arm]=json.loads((dest/'PARAMETER_AUDIT.json').read_text());peaks[ds]=max(peaks[ds],sm['peak_gpu_mib'])
  assert len({v['initial_actual_host_hash'] for v in audit[ds].values()})==1
  assert len({v['initial_new_head_hash'] for v in audit[ds].values()})==1
  assert len({v['total_parameters'] for v in audit[ds].values()})==1
 write('PREFLIGHT.json',dict(state='PASS',audit=audit,peak_gpu_mib=peaks,test_opened=False))
 queue=[(ds,arm,seed) for seed in range(3) for arm in arms for ds in ['cora','pubmed']];running=[];done=[]
 while queue or running:
  for proc,job in list(running):
   rc=proc.poll()
   if rc is None:continue
   running.remove((proc,job));ds,arm,seed=job
   assert rc==0 and (H/ds/'results'/arm/('seed%d'%seed)/'result.json').exists(),('WORKER_FAILED',job,rc)
   done.append(job)
  while queue and len(running)<2:
   ds,arm,seed=queue[0]
   assert shutil.disk_usage(H).free>3*2**30,'DISK_RESERVE_BELOW_3_GIB'
   if gpu()<max(3000,int(peaks[ds]*1.5))+1800:break
   job=queue.pop(0)
   if (H/ds/'results'/arm/('seed%d'%seed)/'result.json').exists():done.append(job);continue
   proc=launch('train',ds,arm,seed,'%s_%s_seed%d.log'%(ds,arm,seed));running.append((proc,job));time.sleep(5)
  write('STATUS.json',dict(state='RUNNING',pid=os.getpid(),completed=len(done),total=18,running=[dict(pid=x.pid,job=j) for x,j in running],queued=len(queue),gpu_free_mib=gpu(),test_opened=False));time.sleep(10)
 rows=[];contrasts={};costs=[];smoke_seconds=0.
 for ds in ['cora','pubmed']:
  by={}
  for seed in range(3):
   traces=[json.loads((H/ds/'results'/arm/('seed%d'%seed)/'result.json').read_text())['trace'] for arm in arms]
   assert traces[0]==traces[1]==traces[2],('PAIRED_SCHEDULE_OR_PERMUTATION_MISMATCH',ds,seed)
  for arm in arms:
   by[arm]=[]
   smoke_seconds+=json.loads((H/ds/'smoke'/arm/'seed0/SMOKE.json').read_text())['seconds']
   for seed in range(3):
    result=json.loads((H/ds/'results'/arm/('seed%d'%seed)/'result.json').read_text());v=result['validation']['100'];by[arm].append(v);rows.append(dict(dataset=ds,arm=arm,seed=seed,**v));costs.append(dict(dataset=ds,arm=arm,seed=seed,additional_epochs=100,seconds_including_validation=result['seconds'],training_seconds=sum(x['seconds'] for x in result['history'])))
  by['M0']=[]
  for seed in range(3):
   v=json.loads((H.parent/'L3_RESP_SET_CORA_PUBMED100_20261022'/ds/'results/M0'/('seed%d'%seed)/'result.json').read_text())['validation']['100'];by['M0'].append(v);rows.append(dict(dataset=ds,arm='M0',seed=seed,**v))
  contrasts[ds]={}
  for aa,bb in [('FROZEN_RESP','FROZEN_RAW'),('FROZEN_RESP','JOINT_RESP'),('FROZEN_RESP','M0'),('FROZEN_RAW','M0')]:
   contrasts[ds][aa+'-'+bb]={m:dict(paired=[by[aa][s][m]-by[bb][s][m] for s in range(3)],mean=sum(by[aa][s][m]-by[bb][s][m] for s in range(3))/3) for m in by[aa][0]}
 pretrain=[]
 for ds in ['cora','pubmed']:
  for seed in range(3):
   rr=json.loads((H.parent/'L3_RESP_SET_CORA_PUBMED100_20261022'/ds/'results/M0'/('seed%d'%seed)/'result.json').read_text());pretrain.append(dict(dataset=ds,seed=seed,epochs=100,seconds_including_validation=rr['seconds'],training_seconds=sum(x['seconds'] for x in rr['history'])))
 write('SUMMARY.json',dict(state='COMPLETE',per_seed=rows,contrasts=contrasts,primary='clean validation MRR; fixed additional epoch100',cost=dict(note='M0 shared100 pretraining epochs +100 new epochs per arm;200 cumulative epochs per resulting model; discarded smoke separately logged',new_fit_costs=costs,shared_pretraining_costs=pretrain,additional_full_epochs=1800,shared_pretraining_epochs=600,discarded_smoke_seconds_including_replay=smoke_seconds,total_new_fit_seconds=sum(x['seconds_including_validation'] for x in costs),total_shared_pretraining_seconds=sum(x['seconds_including_validation'] for x in pretrain)),test_opened=False))
 with (H/'per_seed.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 write('STATUS.json',dict(state='COMPLETE',completed=18,total=18,test_opened=False))
if __name__=='__main__':
 try:main()
 except Exception:write('ERROR.json',dict(state='FAILED',traceback=traceback.format_exc(),test_opened=False));raise
