# coding: utf-8
from pathlib import Path
import concurrent.futures,json
from converge64_inventory import remote
from attribution65_prepare import OUT,NAME
CODE=r'''
from pathlib import Path
import json,subprocess,time
P=Path.home()/'DCDLP-main/CONTEXT_ATTRIBUTION_20261025';o=dict(at=time.time())
s=P/'STATUS65.json';o['status']=json.loads(s.read_text()) if s.exists() else None
o['gpu']=subprocess.check_output(['nvidia-smi','--query-gpu=memory.used,utilization.gpu','--format=csv,noheader']).decode().strip()
o['results']=[];o['progress']=[];o['errors']=[];o['smokes']=[]
for path in (P/'results').rglob('result.json') if (P/'results').exists() else []:o['results'].append(dict(path=str(path.relative_to(P)),result=json.loads(path.read_text())))
for path in (P/'results').rglob('progress.json') if (P/'results').exists() else []:o['progress'].append(json.loads(path.read_text()))
for folder in ['results','smokes']:
 for path in (P/folder).rglob('ERROR.json') if (P/folder).exists() else []:o['errors'].append(dict(path=str(path.relative_to(P)),error=json.loads(path.read_text())))
for path in (P/'smokes').rglob('result.json') if (P/'smokes').exists() else []:
 j=json.loads(path.read_text());o['smokes'].append(dict(dataset=j['dataset'],arm=j['arm'],seed=j['seed'],state=j['state'],checks=j['parameter_audit'].get('smoke_checks')))
print(json.dumps(o))
'''
def collect():
    with concurrent.futures.ThreadPoolExecutor(3) as p:raw=list(p.map(lambda i:remote(i,CODE),[1,3,4]))
    rows=[]
    for row in raw:
        assert row['exit']==0,row
        j=json.loads(row['stdout']);j['server']=row['suffix'];rows.append(j)
        print(json.dumps(dict(server=row['suffix'],state=j['status']['state'] if j['status'] else None,pending=len(j['status']['pending']) if j['status'] else None,done=len(j['results']),running=j['status']['running'] if j['status'] else None,progress=j['progress'],gpu=j['gpu'],smokes=j['smokes'],errors=j['errors'])))
    (OUT/'LATEST_STATUS.json').write_text(json.dumps(rows,indent=2),encoding='utf8');return rows
if __name__=='__main__':collect()
