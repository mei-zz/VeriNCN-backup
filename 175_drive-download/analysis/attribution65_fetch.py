# coding: utf-8
"""Read only allowed servers, fetch validation artifacts, preserve provenance."""
from pathlib import Path
import concurrent.futures,hashlib,json
from attribution65_prepare import OUT
from converge64_inventory import remote,connect
CODE=r'''
from pathlib import Path
import json,hashlib
P=Path.home()/'DCDLP-main/CONTEXT_ATTRIBUTION_20261025';o=dict(root=str(P),statuses={},cells=[],errors=[])
for folder in ['', 'recovery_attempt1', 'lastfm']:
 B=P/folder
 for name in ['STATUS65.json','RECOVERY65.json','COORDINATOR_STATUS.json','CACHE_RESTORE65.json','TOKEN_COMPRESSED_RESTORE65.json','INPUT_AND_MASK_PREFLIGHT.json']:
  if (B/name).exists():o['statuses'][str((B/name).relative_to(P))]=json.loads((B/name).read_text())
 if not (B/'results').exists():continue
 for p in (B/'results').rglob('result.json'):
  r=json.loads(p.read_text());assert not r['test_opened']
  files=[]
  for q in [p,p.parent/'validation_epoch20.npz',p.parent/'final.pt']:
   assert q.exists(),str(q)
   files.append(dict(path=str(q.relative_to(P)),bytes=q.stat().st_size,sha256=hashlib.sha256(q.read_bytes()).hexdigest()))
  o['cells'].append(dict(result=r,files=files))
 for sub in ['results','smokes']:
  for q in (B/sub).rglob('ERROR.json') if (B/sub).exists() else []:o['errors'].append(dict(path=str(q.relative_to(P)),error=json.loads(q.read_text())))
print(json.dumps(o))
'''

def one(index):
 r=remote(index,CODE);assert r['exit']==0,r
 j=json.loads(r['stdout']);j['server']=r['suffix'];c=connect(index)
 try:
  sf=c.open_sftp()
  for cell in j['cells']:
   for f in cell['files']:
    target=OUT/('server'+r['suffix'])/f['path'];target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():assert hashlib.sha256(target.read_bytes()).hexdigest()==f['sha256']
    else:sf.get(j['root']+'/'+f['path'],str(target))
    assert hashlib.sha256(target.read_bytes()).hexdigest()==f['sha256']
  sf.close()
 finally:c.close()
 return j

if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:rows=list(pool.map(one,[1,3,4]))
 (OUT/'FETCHED_INVENTORY.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
 keys=[(c['result']['dataset'],c['result']['arm'],c['result']['seed']) for j in rows for c in j['cells']]
 assert len(keys)==len(set(keys)),'Duplicate authoritative fits; inspect before selecting results'
 print(json.dumps(dict(new_complete=len(keys),new_expected=33,ready_for_complete_analysis=len(keys)==33,test_opened=False)))
