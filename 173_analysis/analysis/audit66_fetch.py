# coding: utf-8
from pathlib import Path
import json,concurrent.futures,hashlib
from audit66_prepare import OUT,SRC
from attribution65_deploy import PY
from converge64_inventory import remote,connect
CODE=r'''
from pathlib import Path
import json,hashlib
P=Path.home()/'DCDLP-main/CONTEXT_INTERFERENCE_AUDIT_20261025';o=dict(root=str(P),files=[],statuses={})
for name in ['INFERENCE_STATUS66.json','CPU_STATUS66.json','CPU_RECOVERY_STATUS66.json','RISK_STATUS66.json','HGB_CANONICAL_FOLD_RECOVERY.json']:
 if (P/name).exists():o['statuses'][name]=json.loads((P/name).read_text())
for dsdir in (P/'data').iterdir():
 if not dsdir.is_dir():continue
 for d in dsdir.iterdir():
  if not d.is_dir() or not all((d/(a+'_READY.json')).exists() for a in ['M01','M11']):continue
  for name in ['DESCRIPTORS.npz']+[a+s for a in ['M01','M11'] for s in ['_READY.json','_TRAIN_SCORES.npz','_VALID_PARTS.npz']]:
   f=d/name;o['files'].append(dict(path=str(f.relative_to(P)),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
  cp=d/'CPU_PROBE'
  f=d/'BENEFIT_RISK_COMPLETE.json'
  if f.exists():o['files'].append(dict(path=str(f.relative_to(P)),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
  if (cp/'READY.json').exists():
   for name in ['RESULT.json','READY.json','VALID_SCORES.npz','VALID_QUERY_CONTRIBUTIONS.npz']:
    f=cp/name;o['files'].append(dict(path=str(f.relative_to(P)),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
o['error_logs']={str(x.relative_to(P)):x.read_text()[-2500:] for x in (P/'logs').glob('*CPU.log') if 'Traceback' in x.read_text()}
print(json.dumps(o))
'''
def one(i):
 r=remote(i,CODE,python=PY[i]);assert r['exit']==0,r
 j=json.loads(r['stdout']);j['server']=r['suffix'];c=connect(i)
 try:
  sf=c.open_sftp()
  for f in j['files']:
   p=OUT/f['path'];p.parent.mkdir(parents=True,exist_ok=True)
   if p.exists():assert hashlib.sha256(p.read_bytes()).hexdigest()==f['sha256'],str(p)
   else:sf.get(j['root']+'/'+f['path'],str(p));assert hashlib.sha256(p.read_bytes()).hexdigest()==f['sha256']
  sf.close()
 finally:c.close()
 return j
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:rows=list(pool.map(one,[1,3,4]))
 (OUT/'FETCH_INVENTORY.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
 for j in rows:
  print(json.dumps(dict(server=j['server'],files=len(j['files']),states={k:dict(state=v['state'],done=len(v.get('done',[])),pending=len(v.get('pending',[])),running=v.get('running',[]),failed=v.get('failed',[])) for k,v in j['statuses'].items()},errors=list(j['error_logs']))))
