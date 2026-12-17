# coding: utf-8
import json,concurrent.futures
from pathlib import Path
from converge64_inventory import remote,connect,OUT
CODE=r'''
from pathlib import Path
import json
R=Path.home()/'DCDLP-main';o=[]
for d in ['cora','citeseer','pubmed']:
 for s in range(3):
  p=R/'BUDGET20_20261017/training'/d/('seed_'+str(s))/'B0/result.json'
  o.append(dict(dataset=d,seed=s,path=str(p.relative_to(R)),result=json.loads(p.read_text()) if p.is_file() else None,scores=[str(q.relative_to(R)) for q in p.parent.glob('validation*.npz')]))
print(json.dumps(o))
'''
if __name__=='__main__':
 r=remote(1,CODE);assert r['exit']==0;r=json.loads(r['stdout']);(OUT/'EXISTING_NCNC20_RECORDS.json').write_text(json.dumps(r,indent=2),encoding='utf8')
 previous=json.loads((OUT/'RUNTIME_AND_EXISTING_RESULTS.json').read_text(encoding='utf8'));pool=[]
 for host in previous:
  for e in host['probe']['results']:
   q=e['result'];path=e['path'];arm=q.get('arm');ds=q.get('dataset','collab' if path.startswith('PAPER_OGBL_COLLAB') else None)
   key='FULL' if arm in ['CONTRAST_JOINT','Proposed'] else 'COUNT' if arm=='COUNT_NEW_FUSION' else 'NCNC' if arm=='NCNC' else None
   if q.get('state')=='COMPLETE' and q.get('epochs')==20 and key and not q.get('test_opened',False):pool.append(dict(dataset=ds,arm=key,seed=q['seed'],source=path,result=q,scores=e['scores'],server=host['server']))
 for e in r:
  q=e['result']
  if q and q.get('state')=='COMPLETE' and q.get('epochs')==20 and not q.get('test_opened',False):pool.append(dict(dataset=e['dataset'],arm='NCNC',seed=e['seed'],source=e['path'],result=q,scores=e['scores'],server=1))
 unique={}
 for e in pool:
  key=(e['dataset'],e['arm'],e['seed'])
  if key not in unique:unique[key]=e
 def fetch(e):
  c=connect(e['server']);sf=c.open_sftp()
  try:
   home={1:'/home/zhoulihui',3:'/home/ubuntu',4:'/home/ubuntu2'}[e['server']];p=OUT/'reused'/e['dataset']/e['arm']/('seed%d'%e['seed']);p.mkdir(parents=True,exist_ok=True)
   (p/'result.json').write_text(json.dumps(e['result'],indent=2),encoding='utf8');files=[]
   for source in e['scores']:
    if '20' not in Path(source).name and e['arm']!='NCNC':continue
    sf.get(home+'/DCDLP-main/'+source,str(p/Path(source).name));files.append(Path(source).name)
   return dict(dataset=e['dataset'],arm=e['arm'],seed=e['seed'],source=e['source'],source_server=e['server'],score_files=files,test_opened=False)
  finally:sf.close();c.close()
 with concurrent.futures.ThreadPoolExecutor(3) as p:manifest=list(p.map(fetch,unique.values()))
 (OUT/'REUSE_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf8');print(json.dumps(dict(reused=len(manifest),counts={a:sum(v['arm']==a for v in manifest) for a in ['FULL','COUNT','NCNC']},nc20=[(x['dataset'],x['seed'],bool(x['result'])) for x in r])))
