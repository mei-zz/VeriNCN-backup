# coding: utf-8
import concurrent.futures,json,time
from pathlib import Path
from converge64_inventory import remote,OUT
CODE=r'''
from pathlib import Path
import json,subprocess,time
P=Path.home()/'DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025';o={}
for name in ['STATUS64.json','HELPER_STATUS64.json','RELAY_STATUS.json','PARALLEL_HGB_LAN_HANDOFF.json','CACHE_PUSH_ERROR.json','RELAY_ERROR.json','CONTROLLER_ERROR.json','HELPER_CONTROLLER_ERROR.json']:
 q=P/name
 if q.is_file():o[name]=json.loads(q.read_text())
o['gpu']=subprocess.check_output(['nvidia-smi','--query-gpu=memory.used,utilization.gpu','--format=csv,noheader']).decode().strip()
o['latest_epochs']=[];o['complete_cells']=[];o['errors']=[];o['smokes']=[]
for p in P.glob('results/**/result.json'):
 j=json.loads(p.read_text());o['complete_cells'].append({k:j[k] for k in ['dataset','arm','seed','state']})
for p in P.glob('results/**/progress.json'):
 j=json.loads(p.read_text())
 if not (p.parent/'result.json').exists():o['latest_epochs'].append({k:j[k] for k in ['dataset','arm','seed','epoch','elapsed_seconds']})
for p in list(P.glob('smokes/**/ERROR.json'))+list(P.glob('results/**/ERROR.json')):
 j=json.loads(p.read_text());o['errors'].append(dict(path=str(p.relative_to(P)),error=j['traceback'][-1200:]))
for p in P.glob('smokes/**/result.json'):
 j=json.loads(p.read_text());o['smokes'].append({k:j[k] for k in ['dataset','arm','seed','state','peak_gpu_mib']})
q=P/'datasets/hgb_pubmed/host/cache/PROPOSED_READY.json'
if q.exists():o['exact_cache']=json.loads(q.read_text())
for suffix in ['66','78']:
 q=P/('CACHE_PUSH_'+suffix+'.json')
 if q.exists():o['cache_push_'+suffix]=json.loads(q.read_text())
print(json.dumps(o))
'''
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as p:rr=list(p.map(lambda i:remote(i,CODE),[1,3,4]))
 result=[]
 for r in rr:
  assert r['exit']==0,r['stderr'];o=json.loads(r['stdout']);result.append(dict(server=r['suffix'],snapshot=o));s=o.get('STATUS64.json',{});h=o.get('HELPER_STATUS64.json',{})
  print(json.dumps(dict(server=r['suffix'],gpu=o['gpu'],main_state=s.get('state'),main_running=s.get('running'),main_pending=len(s.get('pending',[])),helper_running=h.get('running'),helper_pending=len(h.get('pending',[])),new_complete=len(o['complete_cells']),epochs=o['latest_epochs'],errors=o['errors'],main_blocked=s.get('blocked'),helper_blocked=h.get('blocked'),hgb_smokes=[x for x in o['smokes'] if x['dataset']=='hgb_pubmed'],cache=o.get('exact_cache'),push66=o.get('cache_push_66'),push78=o.get('cache_push_78'),relay=o.get('RELAY_STATUS.json'),handoff=o.get('PARALLEL_HGB_LAN_HANDOFF.json'))))
 (OUT/('STABILITY_SNAPSHOT_%d.json'%int(time.time()))).write_text(json.dumps(result,indent=2),encoding='utf8')
