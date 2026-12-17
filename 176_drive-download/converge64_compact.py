# coding: utf-8
import concurrent.futures,json,time
from converge64_inventory import remote,OUT
CODE=r'''
from pathlib import Path
import json,subprocess,time
P=Path.home()/'DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025';s=json.loads((P/'STATUS64.json').read_text()) if (P/'STATUS64.json').exists() else {}
o=dict(gpu=subprocess.check_output(['nvidia-smi','--query-gpu=memory.used,utilization.gpu','--format=csv,noheader']).decode().strip(),status=s,errors=[],progress=[],smokes=[])
for path in list(P.glob('smokes/**/ERROR.json'))+list(P.glob('results/**/ERROR.json')):
 j=json.loads(path.read_text());o['errors'].append(dict(path=str(path.relative_to(P)),traceback=j['traceback'][-3500:]))
for q in P.glob('results/**/progress.json'):
 j=json.loads(q.read_text());j['result_complete']=(q.parent/'result.json').exists();o['progress'].append(j)
for q in P.glob('smokes/**/result.json'):
 j=json.loads(q.read_text());o['smokes'].append({k:j[k] for k in ['dataset','arm','state','peak_gpu_mib','seconds']})
for name in ['PREPARATION_PROGRESS.json','EXACT_CACHE_PILOT.json','PROPOSED_READY.json']:
 q=P/'datasets/hgb_pubmed/host/cache'/name
 if q.exists():o[name]=json.loads(q.read_text())
for q in [P/'CONTROLLER_ERROR.json']:
 if q.exists():o['controller_error']=json.loads(q.read_text())
print(json.dumps(o))
'''
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as p:raw=list(p.map(lambda i:remote(i,CODE),[1,3,4]))
 all=[]
 for r in raw:
  assert r['exit']==0,r['stderr'];o=json.loads(r['stdout']);all.append(dict(server=r['suffix'],snapshot=o));s=o['status'];p=o['progress'];print(json.dumps(dict(server=r['suffix'],gpu=o['gpu'],state=s.get('state'),done=len(s.get('done',[])),running=s.get('running'),pending=len(s.get('pending',[])),failed=s.get('failed'),blocked=s.get('blocked'),progress=[{k:x[k] for k in ['dataset','arm','seed','epoch','elapsed_seconds','result_complete']} for x in p],cache=o.get('PREPARATION_PROGRESS.json'),errors=[dict(path=e['path'],last_line=e['traceback'].splitlines()[-1]) for e in o['errors']],smokes=o['smokes'])))
 path=OUT/('COMPACT_SNAPSHOT_%d.json'%int(time.time()));path.write_text(json.dumps(all,indent=2),encoding='utf8')
