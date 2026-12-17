# coding: utf-8
import concurrent.futures,json,time,hashlib
from pathlib import Path
from converge64_inventory import remote,connect,OUT
ROOT=Path('E:/我的资料库/Documents/Downloads/DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025')
CODE=r'''
from pathlib import Path
import json
R=Path.home()/'DCDLP-main';o=[]
for s in range(3):
 for rel in ['BUDGET20_20261017/schedules/citeseer/negatives_seed%d.npy'%s,'L2_JOINT_OPTIMIZATION_20261019/schedules/citeseer/negatives_seed%d.npy'%s]:
  p=R/rel
  if p.is_file():o.append(dict(seed=s,path=str(p),bytes=p.stat().st_size))
print(json.dumps(o))
'''
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as p:r=list(p.map(lambda i:remote(i,CODE),[1,3,4]))
 found=[]
 for v in r:
  assert v['exit']==0,v['stderr']
  for q in json.loads(v['stdout']):q['server']=v['server'];found.append(q)
 print(json.dumps(dict(schedule_locations=found)))
 assert all(any(v['seed']==s for v in found) for s in range(3)),'Exact existing schedule unavailable: cannot invent a replacement'
 for s in range(3):
  q=next(v for v in found if v['seed']==s);c=connect(q['server']);sf=c.open_sftp();p=OUT/'recovered_exact_schedules/citeseer'/('negatives_seed%d.npy'%s);p.parent.mkdir(parents=True,exist_ok=True);sf.get(q['path'],str(p));sf.close();c.close()
  dest=connect(1);fs=dest.open_sftp()
  base='/home/zhoulihui/DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025/datasets'
  for d in [base,base+'/citeseer']:
   try:fs.stat(d)
   except IOError:fs.mkdir(d)
  fs.put(str(p),base+'/citeseer/'+p.name);fs.close();dest.close()
 source=ROOT/'runner64.py';digest=hashlib.sha256(source.read_bytes()).hexdigest()
 for i,user in [(1,'zhoulihui'),(3,'ubuntu'),(4,'ubuntu2')]:
  c=connect(i);f=c.open_sftp();base='/home/'+user+'/DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025';f.put(str(source),base+'/runner64.py');f.close();c.close()
 # Preserve failed smoke attempts, never touch completed fits or live queues.
 archive=r'''
from pathlib import Path
import time,json
P=Path.home()/'DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025';A=P/'failed_smoke_attempt01';A.mkdir(exist_ok=True)
for e in list(P.glob('smokes/**/ERROR.json')):
 d=e.parent;target=A/('_'.join(d.relative_to(P/'smokes').parts))
 if not target.exists():d.rename(target)
s=P/'STATUS64.json'
if s.exists():
 j=json.loads(s.read_text())
 if j['state'].startswith('COMPLETE'):s.rename(P/'STATUS64_ATTEMPT01.json')
print(json.dumps(dict(state='FAILED_SMOKES_ARCHIVED',completed_results_untouched=True)))
'''
 for i in [1,3,4]:
  result=remote(i,archive);assert result['exit']==0,result['stderr']
 (OUT/'RUNTIME_REPAIR_ATTEMPT02.json').write_text(json.dumps(dict(reasons=['CiteSeer20 schedules missing from .66 deployment; copied byte-identical existing schedules','64-negative smoke pool cannot compute Hits100; smoke now retains1000 shared negatives, full evaluation unchanged'],schedule_sources=found,new_runner_sha256=digest,completed_fits_preserved=True,test_opened=False),indent=2),encoding='utf8')
