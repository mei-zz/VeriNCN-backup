# coding: utf-8
import concurrent.futures,json
from converge64_inventory import remote,OUT
CODE=r'''
import os,subprocess,sys,json,time
from pathlib import Path
P=Path.home()/'DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025';assert P.parent.name=='DCDLP-main'
status=P/'STATUS64.json'
if status.exists():
 j=json.loads(status.read_text());pid=j.get('pid')
 if pid and Path('/proc/'+str(pid)).exists():raise RuntimeError('Existing live controller; do not duplicate queue')
env=os.environ.copy();env.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',NUMBA_NUM_THREADS='16',PYTHONUNBUFFERED='1')
with (P/'controller.log').open('a') as f:p=subprocess.Popen([sys.executable,str(P/'controller64.py')],cwd=str(P),env=env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
print(json.dumps(dict(state='DETACHED_LAUNCHED',pid=p.pid,python=sys.executable,root=str(P),test_opened=False)))
'''
if __name__=='__main__':
 py={1:'/home/zhoulihui/anaconda3/envs/mei_env/bin/python',3:'/home/ubuntu/anaconda3/envs/mei_env/bin/python',4:'/home/ubuntu2/anaconda3/envs/mei_env/bin/python'}
 with concurrent.futures.ThreadPoolExecutor(3) as p:r=list(p.map(lambda i:remote(i,CODE,python=py[i]),[1,3,4]))
 (OUT/'LAUNCH_RECORD.json').write_text(json.dumps(r,indent=2),encoding='utf8')
 for v in r:print(json.dumps(v))
