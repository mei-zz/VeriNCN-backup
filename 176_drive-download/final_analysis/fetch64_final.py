# coding: utf-8
from pathlib import Path
import concurrent.futures,json,time,hashlib
from converge64_inventory import remote,connect,OUT
FINAL=OUT/'final_analysis';FINAL.mkdir(exist_ok=True)
CODE=r'''
from pathlib import Path
import json,subprocess,hashlib
P=Path.home()/'DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025';assert P.parent.name=='DCDLP-main'
o=dict(statuses={},results=[],errors=[],gpu=subprocess.check_output(['nvidia-smi','--query-gpu=memory.used,utilization.gpu','--format=csv,noheader']).decode().strip(),test_opened=False)
for n in ['STATUS64.json','HELPER_STATUS64.json','RECOVERY_STATUS64.json','RELAY_STATUS.json','CONTROLLER_ERROR.json','HELPER_CONTROLLER_ERROR.json','RELAY_ERROR.json','CACHE_PUSH_ERROR.json']:
 q=P/n
 if q.exists():o['statuses'][n]=json.loads(q.read_text())
for p in sorted(P.glob('results/**/result.json')):
 r=json.loads(p.read_text());assert r.get('test_opened') is False
 scores=[]
 for q in p.parent.glob('validation_epoch20.npz'):
  scores.append(dict(path=str(q.relative_to(P)),bytes=q.stat().st_size,sha256=hashlib.sha256(q.read_bytes()).hexdigest()))
 o['results'].append(dict(path=str(p.relative_to(P)),result=r,scores=scores))
for p in sorted(P.glob('results/**/ERROR.json')):o['errors'].append(dict(path=str(p.relative_to(P)),error=json.loads(p.read_text()),superseded=(p.parent/'result.json').exists()))
o['smoke_failures']=[str(p.relative_to(P)) for p in P.glob('failed_smoke*/**/ERROR.json')]
o['current_smoke_errors']=[dict(path=str(p.relative_to(P)),error=json.loads(p.read_text())) for p in P.glob('smokes/**/ERROR.json')]
print(json.dumps(o))
'''
def inventory(i):
 r=remote(i,CODE);assert r['exit']==0,r['stderr'];return dict(server=i,suffix=r['suffix'],snapshot=json.loads(r['stdout']))
def fetch_host(host):
 c=connect(host['server']);s=c.open_sftp();home={1:'/home/zhoulihui',3:'/home/ubuntu',4:'/home/ubuntu2'}[host['server']];base=home+'/DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025';root=FINAL/('server'+host['suffix']);manifest=[]
 try:
  for e in host['snapshot']['results']:
   p=root/e['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(e['result'],indent=2),encoding='utf8')
   for record in e['scores']:
    dest=root/record['path'];dest.parent.mkdir(parents=True,exist_ok=True);s.get(base+'/'+record['path'],str(dest));assert hashlib.sha256(dest.read_bytes()).hexdigest()==record['sha256'];manifest.append(dict(server=host['suffix'],path=str(dest),sha256=record['sha256']))
 finally:s.close();c.close()
 return manifest
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as p:hosts=list(p.map(inventory,[1,3,4]))
 (FINAL/'FINAL_REMOTE_INVENTORY.json').write_text(json.dumps(hosts,indent=2),encoding='utf8')
 with concurrent.futures.ThreadPoolExecutor(3) as p:files=sum(list(p.map(fetch_host,hosts)),[])
 (FINAL/'DOWNLOADED_SCORE_MANIFEST.json').write_text(json.dumps(files,indent=2),encoding='utf8')
 for h in hosts:
  snap=h['snapshot'];print(json.dumps(dict(server=h['suffix'],gpu=snap['gpu'],complete_result_copies=len(snap['results']),score_files=sum(len(r['scores']) for r in snap['results']),statuses={k:dict(state=v.get('state'),failed=v.get('failed'),blocked=v.get('blocked'),pending=len(v.get('pending',[])),running=v.get('running')) for k,v in snap['statuses'].items()},errors=snap['errors'],current_smoke_errors=snap['current_smoke_errors'])))
 print(json.dumps(dict(downloaded_score_files=len(files),hash_checked=True,forbidden_server_connections=0,test_opened=False)))
