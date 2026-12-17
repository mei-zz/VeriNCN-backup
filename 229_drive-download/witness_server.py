import argparse,json,hashlib,subprocess,sys,shutil,stat
from pathlib import Path
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
ROOT=Path('E:/我的资料库/Documents/Downloads/DCDLP-main');TASK='L3_WITNESS_CONTRAST_20261020';T=ROOT/TASK
A=Path('E:/Z/后续实验结果_20261018/30_L3_WITNESS_CONTRAST_20261020');R='/home/ubuntu/DCDLP-main/'+TASK
def remote(c,source):
 i,o,e=c.exec_command('/home/ubuntu/anaconda3/envs/mei_env/bin/python -',timeout=60);i.write(source);i.channel.shutdown_write();out=o.read().decode('utf-8','replace');err=e.read().decode('utf-8','replace');assert o.channel.recv_exit_status()==0,err[-4000:];return json.loads(out)
def deploy(c):
 audit=json.loads((A/'WORKSPACE_VERIFICATION.json').read_text());expected=audit['expected_hashes']
 d=remote(c,'''import pathlib,json,hashlib,shutil,subprocess
r=pathlib.Path('/home/ubuntu/DCDLP-main');ex=EXPECTED
assert r.name=='DCDLP-main' and (r/'src/dcdlp').is_dir();assert all(hashlib.sha256((r/k).read_bytes()).hexdigest()==v for k,v in ex.items());assert not (r/'TASK').exists()
assert shutil.disk_usage(r).free>3*2**30+200*2**20
assert not subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name','--format=csv,noheader'],text=True).strip()
print(json.dumps(dict(state='PASS',workspace='DCDLP-main',sources_match=True,disk_free=shutil.disk_usage(r).free)))
'''.replace('EXPECTED',repr(expected)).replace("'TASK'",repr(TASK)))
 files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in T.iterdir() if p.is_file()}
 lock=dict(task=TASK,workspace='DCDLP-main',local_commit=audit['local_commit'],workspace_verification='LOCAL_GIT_AND_REMOTE_PATH_SOURCE_HASHES',remote_git_commit=None,parent_hashes=expected,files=files,seeds=[0,1,2],datasets=['cora','citeseer'],arms=['WITNESS','LINEAR_PAIR','FOUR_LME','SHUFFLED_AXES'],screen_epochs=20,conditional_final_epochs=100,new_trajectories=24,max_same_trajectory_continuations=24,primary_checkpoint=100,test_opened=False)
 (T/'SOURCE_FREEZE.json').write_text(json.dumps(lock,indent=2),encoding='utf-8')
 s=c.open_sftp();s.mkdir(R)
 for name in ['logs','reports','cache','results','smoke']:s.mkdir(R+'/'+name)
 for p in T.iterdir():
  if p.is_file():s.put(str(p),R+'/'+p.name);shutil.copy2(str(p),str(A/p.name))
 s.close()
 d=remote(c,'''import pathlib,json,subprocess,os,hashlib
r=pathlib.Path('REMOTE');lock=json.loads((r/'SOURCE_FREEZE.json').read_text())
for name,h in lock['files'].items():assert hashlib.sha256((r/name).read_bytes()).hexdigest()==h
for p in r.glob('*.py'):compile(p.read_text(),str(p),'exec')
env=os.environ.copy();env.update(OMP_NUM_THREADS='3',MKL_NUM_THREADS='3',OPENBLAS_NUM_THREADS='3',NUMBA_NUM_THREADS='4',CUBLAS_WORKSPACE_CONFIG=':4096:8',PYTHONUNBUFFERED='1')
log=open(r/'controller.log','ab',buffering=0)
p=subprocess.Popen(['/home/ubuntu/anaconda3/envs/mei_env/bin/python','-u',str(r/'controller.py')],cwd=str(r.parent),env=env,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True,close_fds=True)
(r/'controller.pid').write_text(str(p.pid));print(json.dumps(dict(state='LAUNCHED',pid=p.pid,task=str(r),detached=True,screen_total=24,screen_epochs=20,conditional_final_epochs=100,test_opened=False)))
'''.replace('REMOTE',R))
 (A/'LAUNCH.json').write_text(json.dumps(d,indent=2));print(json.dumps(d))
def status(c):
 d=remote(c,'''import pathlib,json,subprocess,shutil
r=pathlib.Path('REMOTE')
d=dict(status=json.loads((r/'STATUS.json').read_text()) if (r/'STATUS.json').exists() else None,gpu=subprocess.getoutput('nvidia-smi --query-gpu=utilization.gpu,memory.used,memory.free --format=csv,noheader,nounits'),disk_free=shutil.disk_usage(r).free)
d['progress']={str(p.relative_to(r)):json.loads(p.read_text()) for p in list(r.glob('screen/*/*/*/progress.json'))+list(r.glob('confirm/*/*/*/progress.json'))}
d['preparation']={str(p.relative_to(r)):json.loads(p.read_text()) for p in r.glob('cache/*/progress.json')}
d['ready']={str(p.relative_to(r)):json.loads(p.read_text()) for p in r.glob('cache/*/READY.json')}
d['preflight']=json.loads((r/'reports/PREFLIGHT_COMPLETE.json').read_text()) if (r/'reports/PREFLIGHT_COMPLETE.json').is_file() else None
d['smoke']={str(p.relative_to(r)):json.loads(p.read_text()) for p in r.glob('smoke/*/*/*/SMOKE.json')}
d['controller_tail']=(r/'controller.log').read_text(errors='replace')[-2000:]
logs=sorted((r/'logs').glob('*.log'),key=lambda p:p.stat().st_mtime,reverse=True)[:6]
d['log_tails']={p.name:p.read_text(errors='replace')[-1500:] for p in logs}
print(json.dumps(d))
'''.replace('REMOTE',R))
 (A/'LATEST_STATUS.json').write_text(json.dumps(d,indent=2));print(json.dumps(d))
def restart(c):
 d=remote(c,'''import pathlib,json,os,shutil,time
r=pathlib.Path('REMOTE');d=json.loads((r/'STATUS.json').read_text());assert d['state']=='FAILED',d
p=int((r/'controller.pid').read_text())
try:os.kill(p,0);live=True
except ProcessLookupError:live=False
assert not live,'CONTROLLER_STILL_LIVE'
tag='startup_'+str(int(time.time()));b=r/'infrastructure_revisions'/tag;b.mkdir(parents=True)
for name in ['runner.py','controller.py','SOURCE_FREEZE.json','STATUS.json','controller.log']:shutil.copy2(r/name,b/name)
assert not list((r/'screen').glob('*/*/*/result.json')),'RESTART_SCOPE_REQUIRES_NO_COMPLETED_FITS'
print(json.dumps(dict(backup=str(b),state=d)))
'''.replace('REMOTE',R));print(json.dumps(d))
 lock=json.loads((T/'SOURCE_FREEZE.json').read_text());lock['files']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in T.iterdir() if p.is_file() and p.name!='SOURCE_FREEZE.json'};lock['infrastructure_correction']='Add explicitly loaded legacy module parent to Python import path; no method/optimizer/data change';(T/'SOURCE_FREEZE.json').write_text(json.dumps(lock,indent=2))
 s=c.open_sftp()
 for name in ['runner.py','controller.py','SOURCE_FREEZE.json']:s.put(str(T/name),R+'/'+name);shutil.copy2(str(T/name),str(A/name))
 s.close()
 d=remote(c,'''import pathlib,json,subprocess,os
r=pathlib.Path('REMOTE')
for p in r.glob('*.py'):compile(p.read_text(),str(p),'exec')
env=os.environ.copy();env.update(OMP_NUM_THREADS='3',MKL_NUM_THREADS='3',OPENBLAS_NUM_THREADS='3',NUMBA_NUM_THREADS='4',CUBLAS_WORKSPACE_CONFIG=':4096:8',PYTHONUNBUFFERED='1')
log=open(r/'controller.log','ab',buffering=0)
p=subprocess.Popen(['/home/ubuntu/anaconda3/envs/mei_env/bin/python','-u',str(r/'controller.py')],cwd=str(r.parent),env=env,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True,close_fds=True)
(r/'controller.pid').write_text(str(p.pid));print(json.dumps(dict(state='RESTARTED',pid=p.pid,method_unchanged=True,test_opened=False)))
'''.replace('REMOTE',R));(A/'RESTART.json').write_text(json.dumps(d,indent=2));print(json.dumps(d))
def fetch(c):
 s=c.open_sftp()
 def walk(src,dst):
  dst.mkdir(exist_ok=True,parents=True)
  for z in s.listdir_attr(src):
   p=src+'/'+z.filename;q=dst/z.filename
   if stat.S_ISDIR(z.st_mode):walk(p,q)
   elif z.filename.endswith(('.json','.csv','.npz','.pt.gz','.log','.py','.md')) and (not q.is_file() or q.stat().st_size!=z.st_size):s.get(p,str(q))
 walk(R,A);s.close();print(json.dumps(dict(state='FETCHED',archive=str(A),test_opened=False)))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('command',choices=['deploy','status','fetch','restart']);a=p.parse_args();c=connect();assert c.get_transport().getpeername()[0]=='10.16.126.245'
 try:{'deploy':deploy,'status':status,'fetch':fetch,'restart':restart}[a.command](c)
 finally:c.close()
