# coding: utf-8
import json,concurrent.futures
from converge64_inventory import remote,OUT
CODE=r'''
from pathlib import Path
import json,sys,torch,importlib.util
R=Path.home()/'DCDLP-main'
o={'torch':torch.__version__,'python':sys.version.split()[0],'cuda':torch.cuda.is_available(),'sources':{},'results':[],'core_files':{}}
for name in ['BUDGET20_20261017/budget20_common.py','HYPERGRAPH_RESEARCH/PAPER_SPRINT_01/scripts/sprint01.py','L3_J_FINAL_TRANSFER_20261023/host_adapter57.py']:
 p=R/name;o['core_files'][name]=p.read_text() if p.is_file() else None
for exp in ['L1_IN_NEW_FUSION_20261019','L2_JOINT_OPTIMIZATION_20261019','PAPER_THREE_INNOVATIONS_FINAL_20261017','PAPER_OGBL_COLLAB_20261019']:
 p=R/exp
 if not p.is_dir():continue
 for q in p.glob('**/result.json'):
  if any(w in str(q.relative_to(p)).lower() for w in ['test','vendor','third_party']):continue
  try:j=json.loads(q.read_text())
  except:continue
  ds=j.get('dataset');seed=j.get('seed');arm=j.get('arm')
  if seed not in [0,1,2] or (exp=='PAPER_THREE_INNOVATIONS_FINAL_20261017' and arm not in ['B0']):continue
  o['results'].append(dict(path=str(q.relative_to(R)),result=j,scores=[str(z.relative_to(R)) for z in q.parent.glob('validation*.npz')]))
try:
 import torch_sparse,torch_scatter; o['torch_sparse']=torch_sparse.__version__
except Exception as e:o['torch_sparse_error']=repr(e)
try:import dgl;o['dgl']=dgl.__version__
except Exception as e:o['dgl_error']=repr(e)
print(json.dumps(o))
'''
def one(i):
 py={1:'/home/zhoulihui/anaconda3/envs/mei_env/bin/python',3:'/home/ubuntu/anaconda3/envs/mei_env/bin/python',4:'/home/ubuntu2/anaconda3/envs/mei_env/bin/python'}[i]
 return remote(i,CODE,python=py,timeout=120)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as p:r=list(p.map(one,[1,3,4]))
 allrows=[]
 for v in r:
  assert v['exit']==0,v['stderr'];j=json.loads(v['stdout']);allrows.append(dict(server=v['server'],suffix=v['suffix'],probe=j))
  print(json.dumps(dict(server=v['suffix'],torch=j['torch'],python=j['python'],dgl=j.get('dgl_error',j.get('dgl')),torch_sparse=j.get('torch_sparse_error',j.get('torch_sparse')),matching_records=len(j['results']))))
 with (OUT/'RUNTIME_AND_EXISTING_RESULTS.json').open('x',encoding='utf8') as f:json.dump(allrows,f,indent=2)
 for v in allrows:
  for name,code in v['probe']['core_files'].items():
   if code is not None:
    p=OUT/'remote_sources'/('server'+v['suffix'])/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(code,encoding='utf8')
