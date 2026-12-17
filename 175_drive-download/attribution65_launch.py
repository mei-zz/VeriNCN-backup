# coding: utf-8
import concurrent.futures,json
from attribution65_prepare import OUT
from attribution65_deploy import PY
from converge64_inventory import remote
CODE=r'''
from pathlib import Path
import json,os,subprocess,sys
P=Path.home()/'DCDLP-main/CONTEXT_ATTRIBUTION_20261025';assert P.parent.name=='DCDLP-main'
s=P/'STATUS65.json'
if s.exists():
 j=json.loads(s.read_text());pid=j.get('pid')
 if pid and Path('/proc/'+str(pid)).exists():raise RuntimeError('Already live; no duplicate queue')
 raise RuntimeError('Existing campaign status; explicit resume needed')
env=os.environ.copy();env.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',NUMBA_NUM_THREADS='12',PYTHONUNBUFFERED='1')
with (P/'controller.log').open('a') as f:p=subprocess.Popen([sys.executable,str(P/'controller65.py')],cwd=str(P),env=env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
print(json.dumps(dict(state='DETACHED_LAUNCHED',pid=p.pid,python=sys.executable,directory=str(P),test_opened=False)))
'''
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as p:rows=list(p.map(lambda i:remote(i,CODE,python=PY[i]),[1,3,4]))
 for row in rows:assert row['exit']==0,row
 (OUT/'LAUNCH_RECORD.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
 for row in rows:print(json.dumps(row))
