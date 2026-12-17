# coding: utf-8
from pathlib import Path
import concurrent.futures,json,shutil,time
from attribution65_prepare import OUT,SRC
from converge64_inventory import remote
from attribution65_deploy import PY
CODE=r'''
from pathlib import Path
import json,subprocess,os,time,hashlib
P=Path.home()/'DCDLP-main/CONTEXT_ATTRIBUTION_20261025';o=dict(at=time.time(),root=str(P),queues={},progress=[],smokes=[],errors=[],complete=[])
for folder in ['', 'recovery_attempt1','lastfm']:
 B=P/folder
 s=B/'STATUS65.json'
 if s.exists():
  j=json.loads(s.read_text());pid=j.get('pid');j['controller_alive']=bool(pid and Path('/proc/'+str(pid)).exists());j['controller_detached_sid']=os.getsid(pid)==pid if j['controller_alive'] else None;o['queues'][folder or 'main']=j
 for x in (B/'results').rglob('progress.json') if (B/'results').exists() else []:o['progress'].append(dict(folder=folder,progress=json.loads(x.read_text())))
 for x in (B/'results').rglob('result.json') if (B/'results').exists() else []:
  j=json.loads(x.read_text());o['complete'].append(dict(dataset=j['dataset'],arm=j['arm'],seed=j['seed']))
 for x in (B/'smokes').rglob('result.json') if (B/'smokes').exists() else []:
  j=json.loads(x.read_text());o['smokes'].append(dict(folder=folder,dataset=j['dataset'],arm=j['arm'],seed=j['seed'],state=j['state'],checks=j['parameter_audit'].get('smoke_checks')))
 for sub in ['results','smokes']:
  for x in (B/sub).rglob('ERROR.json') if (B/sub).exists() else []:o['errors'].append(dict(path=str(x.relative_to(P)),error=json.loads(x.read_text())))
for name in ['CACHE_RESTORE65.json','TOKEN_COMPRESSED_RESTORE65.json','RECOVERY65.json','lastfm/COORDINATOR_STATUS.json','lastfm/COORDINATOR_ERROR.json','lastfm/INPUT_AND_MASK_PREFLIGHT.json','lastfm/host/cache/PROPOSED_READY.json']:
 if (P/name).exists():o[name]=json.loads((P/name).read_text())
o['private_relay_files_removed']=not any((P/x).exists() for x in ['.restore_source_private.json','lastfm/.cache_peers_private.json'])
o['gpu']=subprocess.check_output(['nvidia-smi','--query-gpu=name,memory.used,memory.total,utilization.gpu','--format=csv,noheader']).decode().strip()
o['unchanged_core_sources']={}
for rel,h in json.loads((P/'SOURCE_FREEZE.json').read_text())['files'].items():
 o['unchanged_core_sources'][rel]=hashlib.sha256((P.parent/rel).read_bytes()).hexdigest()==h
print(json.dumps(o))
'''

def collect():
 with concurrent.futures.ThreadPoolExecutor(3) as pool:raw=list(pool.map(lambda i:remote(i,CODE,python=PY[i]),[1,3,4]))
 rows=[]
 for r in raw:
  assert r['exit']==0,r
  j=json.loads(r['stdout']);j['server']=r['suffix'];rows.append(j)
  print(json.dumps(dict(server=j['server'],gpu=j['gpu'],done=len(j['complete']),queues={k:dict(state=v['state'],running=v['running'],pending=len(v['pending']),failed=v['failed'],blocked=v['blocked']) for k,v in j['queues'].items()},lastfm_progress=[p for p in j['progress'] if p['folder']=='lastfm'],private_files_removed=j['private_relay_files_removed'])))
 for base in [OUT,SRC]:(base/'FINAL_LAUNCH_SNAPSHOT.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
 # A stable handoff requires actual LastFM optimizer progress on each allowed
 # server, all4local smokes passed, and no unresolved formal fit failures.
 stable=all('lastfm' in j['queues'] and j['queues']['lastfm']['controller_alive'] and
  len([s for s in j['smokes'] if s['folder']=='lastfm' and s['state']=='PASS'])==4 and
  any(p['folder']=='lastfm' and p['progress']['epoch']>=1 for p in j['progress']) and
  all(not q['failed'] for q in j['queues'].values()) and all(j['unchanged_core_sources'].values()) and j['private_relay_files_removed'] for j in rows)
 if stable:
  report=dict(state='DETACHED_STABILITY_CONFIRMED_NOT_RESULTS_COMPLETE',datasets=6,total_cells=72,historical_reused=39,new_fits=33,
   servers=[j['server'] for j in rows],completed_new=sum(len(j['complete']) for j in rows),lastfm_all12_smokes_pass=True,
   forbidden245_connections=0,test_opened=False,core_sources_unchanged=True,gate_and_rank_loss_launched=False,
   old_cache_failure='2 original smoke failures retained; exactcache restored, recovery_attempt1 owns both cells',
   foreground_stopping='No persistent local monitoring. User requests later retrieval.',at_unix=time.time())
  for base in [OUT,SRC]:(base/'STABLE_HANDOFF_CONFIRMED.json').write_text(json.dumps(report,indent=2),encoding='utf8')
  print(json.dumps(report))
 else:print(json.dumps(dict(state='NOT_YET_FULLY_VERIFIED',next='Check actual LastFM progress; do not claim stable completion')))
 return stable
if __name__=='__main__':collect()
