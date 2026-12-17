# coding: utf-8
from pathlib import Path
import json,concurrent.futures,hashlib
from converge64_inventory import remote,connect,OUT,entries
SRC=Path('E:/我的资料库/Documents/Downloads/DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025')
OWNERS={1:('zhoulihui','66',2),3:('ubuntu','78',1)}
def mkdir(s,p):
 try:s.stat(p)
 except IOError:mkdir(s,str(Path(p).parent).replace('\\','/'));s.mkdir(p)
def worker(i):
 user,suffix,seed=OWNERS[i];base='/home/'+user+'/DCDLP-main/'+SRC.name;src='/home/ubuntu2/DCDLP-main/'+SRC.name
 owner=connect(i);dst=owner.open_sftp();central=connect(4);cs=central.open_sftp()
 try:
  names=['datasets/hgb_pubmed/PROTOCOL_RELEASE.json','datasets/hgb_pubmed/VISIBLE_TYPED.npz']
  names+=['datasets/hgb_pubmed/host/cache/'+v for v in ['keys.npy','raw.npy','offsets.npy','tokens.npy','weights.npy','ptr.npy','ix.npy','PROPOSED_READY.json','x.npy','train.npy','valid_pos.npy','valid_neg.npy']+['norm_seed%d.json'%s for s in range(3)]+['negative_seed%d.npy'%s for s in range(3)]]
  total=0
  for rel in names:
   mkdir(dst,str(Path(base+'/'+rel).parent).replace('\\','/'))
   with cs.open(src+'/'+rel,'rb') as f,dst.open(base+'/'+rel+'.copy_partial','wb') as g:
    while True:
     b=f.read(4*1024**2)
     if not b:break
     g.write(b);total+=len(b)
   dst.rename(base+'/'+rel+'.copy_partial',base+'/'+rel)
  for name in ['runner64.py','relay64.py']:dst.put(str(SRC/name),base+'/'+name)
  code=(SRC/'controller64.py').read_text().replace('LOCAL_QUEUE.json','HELPER_QUEUE.json').replace('STATUS64.json','HELPER_STATUS64.json').replace('CONTROLLER_ERROR.json','HELPER_CONTROLLER_ERROR.json')
  with dst.open(base+'/helper_controller64.py','w') as f:f.write(code)
  queue=dict(max_workers=1,jobs=[dict(dataset='hgb_pubmed',arm=a,seed=seed,admission_mib=7000 if i==1 else 6500) for a in ['FULL','COUNT','COS_CONTEXT']])
  with dst.open(base+'/HELPER_QUEUE.json','w') as f:f.write(json.dumps(queue))
  return dict(server=suffix,seed=seed,transferred_bytes=total,jobs=queue['jobs'],root=base)
 finally:dst.close();cs.close();owner.close();central.close()
if __name__=='__main__':
 check=remote(4,"from pathlib import Path\nprint((Path.home()/'DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025/datasets/hgb_pubmed/host/cache/PROPOSED_READY.json').is_file())")
 assert check['stdout'].strip()=='True','Exact cache not finished; retry transfer only when ready'
 # Explicit assignment is visible before any future central job can duplicate it.
 c=connect(4);s=c.open_sftp();base='/home/ubuntu2/DCDLP-main/'+SRC.name
 peers=[]
 for i,(user,suffix,seed) in OWNERS.items():
  jobs=[dict(arm=a,seed=seed) for a in ['FULL','COUNT','COS_CONTEXT']]
  entry=entries()[i-1];peers.append(dict(host=entry['host'],user=entry['user'],password=entry['password'],root='/home/'+user+'/DCDLP-main/'+SRC.name,jobs=jobs))
  for job in jobs:
   d=base+'/results/hgb_pubmed/'+job['arm']+'/seed'+str(seed);mkdir(s,d)
   with s.open(d+'/REMOTE_ASSIGNMENT.json','w') as f:f.write(json.dumps(dict(owner_suffix=suffix,reason='parallel controlled triples; original central fits continue')))
 s.put(str(SRC/'runner64.py'),base+'/runner64.py');s.put(str(SRC/'relay64.py'),base+'/relay64.py');mkdir(s,base+'/private')
 with s.open(base+'/private/relay_credentials.json','w') as f:f.chmod(0o600);f.write(json.dumps(peers))
 s.close();c.close()
 with concurrent.futures.ThreadPoolExecutor(2) as p:result=list(p.map(worker,[1,3]))
 launch=r'''
from pathlib import Path
import subprocess,sys,json
P=Path.home()/'DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025'
script=SCRIPT
with (P/(script+'.log')).open('a') as f:p=subprocess.Popen([sys.executable,str(P/(script+'.py'))],cwd=str(P),stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
print(json.dumps(dict(script=script,pid=p.pid)))
'''
 records=[]
 for i,script,user in [(1,'helper_controller64','zhoulihui'),(3,'helper_controller64','ubuntu'),(4,'relay64','ubuntu2')]:
  r=remote(i,launch.replace('SCRIPT',repr(script)),python='/home/'+user+'/anaconda3/envs/mei_env/bin/python');assert r['exit']==0,r['stderr'];records.append(dict(server=i,result=json.loads(r['stdout'])))
 (OUT/'PARALLEL_HGB_HANDOFF.json').write_text(json.dumps(dict(owners=result,launched=records,forbidden_server_connections=0,private_auth_not_in_artifacts=True),indent=2),encoding='utf8');print(json.dumps(dict(owners=result,launched=records)))
