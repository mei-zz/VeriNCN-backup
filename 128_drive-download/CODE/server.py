"""Local SSH deployment/status helper. Reads .env only through the approved auth helper."""
import argparse,hashlib,json,shutil,subprocess,sys,time
from pathlib import Path
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect

ROOT=Path('E:/我的资料库/Documents/Downloads/DCDLP-main')
HERE=ROOT/'L3_RESP_SET_COLLAB100_20261021'
ARCHIVE=Path('E:/Z/后续实验结果_20261018/43_L3_RESP_SET_COLLAB100_20261021')
REMOTE_ROOT='/home/ubuntu/DCDLP-main'
REMOTE=REMOTE_ROOT+'/L3_RESP_SET_COLLAB100_20261021'
PARENT=ROOT/'PAPER_OGBL_COLLAB_20261019'
TASK_FILES=['runner.py','event_ops.py','controller.py','PROTOCOL.md','server.py']
VENDOR=next((ROOT/'HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/vendor').glob('NeuralCommonNeighbor-*')).name
SHARED_FILES=['PAPER_OGBL_COLLAB_20261019/runner.py','PAPER_OGBL_COLLAB_20261019/features.py']+[f'HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/vendor/{VENDOR}/{name}' for name in ['model.py','utils.py','NeighborOverlap.py']]

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def remote_py(c,src,timeout=120):
    import base64
    command="/home/ubuntu/anaconda3/envs/mei_env/bin/python -c \"import base64;exec(base64.b64decode('"+base64.b64encode(src.encode()).decode()+"'))\""
    i,o,e=c.exec_command(command,timeout=timeout);out=o.read().decode('utf8','replace');err=e.read().decode('utf8','replace');code=o.channel.recv_exit_status()
    if code:raise RuntimeError(f'remote exit={code}: {err[-3000:]} {out[-3000:]}')
    return json.loads(out.strip().splitlines()[-1])

def verify(c):
    assert c.get_transport().getpeername()[0]=='10.16.126.245'
    gitroot=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','--show-toplevel']).decode().strip()
    assert Path(gitroot).resolve()==ROOT.resolve() and ROOT.name=='DCDLP-main'
    local_commit=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD']).decode().strip()
    shared={rel:sha(ROOT/rel) for rel in SHARED_FILES}
    py='''import pathlib,json,hashlib,shutil,subprocess,os
r=pathlib.Path('/home/ubuntu/DCDLP-main');expected=EXPECTED;task=r/'L3_RESP_SET_COLLAB100_20261021';p=r/'PAPER_OGBL_COLLAB_20261019';assert r.name=='DCDLP-main' and (r/'src/dcdlp').is_dir();actual={k:hashlib.sha256((r/k).read_bytes()).hexdigest() for k in expected};assert actual==expected,(actual,expected);ready=json.loads((p/'cache/INPUT_READY.json').read_text());assert ready['state']=='COMPLETE' and ready['test_deserialized'] is False;assert json.loads((r/'PAPER_OGBL_COLLAB_20261019/STATUS.json').read_text())['state']=='COMPLETE';assert json.loads((r/'L3_SECOND_ORDER_CONTRAST_COLLAB_20261019/STATUS.json').read_text())['state']=='COMPLETE';assert all((p/'cache'/q).exists() for q in ['keys.npy','ptr.npy','ix.npy','x.npy','train.npy','negative_seed0.npy','PROPOSED_READY.json','raw.npy','offsets.npy','tokens.npy','weights.npy']);disk=shutil.disk_usage(r).free;mem=shutil.disk_usage('/dev/shm').free;gpu=subprocess.getoutput('nvidia-smi --query-gpu=name,memory.total,memory.free,utilization.gpu --format=csv,noheader,nounits');apps=subprocess.getoutput('nvidia-smi --query-compute-apps=pid,process_name --format=csv,noheader');assert not apps;assert disk>2.5*2**30 and mem>8*2**30;assert not task.exists() or not any(task.iterdir());print(json.dumps(dict(state='PASS',workspace='DCDLP-main',remote_path=str(r),source_hashes_match=True,parent_status='COMPLETE',input_meta=ready,disk_free=disk,shm_free=mem,gpu=gpu,gpu_apps=apps)))'''.replace('EXPECTED',repr(shared))
    result=remote_py(c,py)
    return dict(state='PASS',workspace='DCDLP-main',local_git_root=gitroot,local_commit=local_commit,verification_method='local Git root + remote project path + relevant source hashes',shared_hashes=shared,remote=result,test_opened=False)

def deploy():
    ARCHIVE.mkdir(parents=True,exist_ok=True);(ARCHIVE/'source').mkdir(exist_ok=True)
    for name in TASK_FILES:
        p=HERE/name;assert p.is_file();shutil.copy2(p,ARCHIVE/'source'/name)
    c=connect()
    try:
        v=verify(c)
        s=c.open_sftp();s.mkdir(REMOTE)
        for folder in ['cache','logs','reports','smoke','results']:s.mkdir(REMOTE+'/'+folder)
        for name in TASK_FILES:s.put(str(HERE/name),REMOTE+'/'+name)
        s.close()
        task_hashes={name:sha(HERE/name) for name in TASK_FILES}
        freeze=dict(task='L3_RESP_SET_COLLAB100_20261021',workspace='DCDLP-main',local_commit=v['local_commit'],workspace_verification=v,task_source_hashes=task_hashes,shared_source_hashes=v['shared_hashes'],dataset='official ogbl-collab time split; train and valid only',arms=['M0','RESP_SET','RAW_SET'],seeds=[0,1,2],epochs=100,new_fits=9,eval_epochs=[20,50,100],official_primary='Hits@50',negative_schedule='exact existing seed-specific fixed train-negative pool; same as collab100 references',normalization='train positive and paired fixed train negative occurrences only',test_opened=False)
        (HERE/'SOURCE_FREEZE.json').write_text(json.dumps(freeze,indent=2));shutil.copy2(HERE/'SOURCE_FREEZE.json',ARCHIVE/'SOURCE_FREEZE.json')
        sftp=c.open_sftp();sftp.put(str(HERE/'SOURCE_FREEZE.json'),REMOTE+'/SOURCE_FREEZE.json');sftp.close()
        (ARCHIVE/'WORKSPACE_VERIFICATION.json').write_text(json.dumps(v,indent=2))
        return v
    finally:c.close()

def exactness():
    c=connect()
    try:return remote_py(c,"import pathlib,subprocess,json;r=pathlib.Path('/home/ubuntu/DCDLP-main/L3_RESP_SET_COLLAB100_20261021');p=subprocess.run(['/home/ubuntu/anaconda3/envs/mei_env/bin/python','-u',str(r/'runner.py'),'exactness'],cwd=str(r.parent),capture_output=True,text=True,timeout=300);assert p.returncode==0,p.stderr[-4000:];print(json.dumps(json.loads((r/'reports/TOY_EXACTNESS.json').read_text())))",timeout=360)
    finally:c.close()

def launch():
    c=connect()
    try:
        d=remote_py(c,"""import pathlib,json,hashlib,os,subprocess
r=pathlib.Path('/home/ubuntu/DCDLP-main/L3_RESP_SET_COLLAB100_20261021');f=json.loads((r/'SOURCE_FREEZE.json').read_text());assert all(hashlib.sha256((r/k).read_bytes()).hexdigest()==v for k,v in f['task_source_hashes'].items());assert not (r/'controller.pid').exists();assert json.loads((r.parent/'PAPER_OGBL_COLLAB_20261019/STATUS.json').read_text())['state']=='COMPLETE';env=os.environ.copy();env.update(OMP_NUM_THREADS='4',MKL_NUM_THREADS='4',OPENBLAS_NUM_THREADS='4',NUMBA_NUM_THREADS='32',PYTHONUNBUFFERED='1',CUBLAS_WORKSPACE_CONFIG=':4096:8');log=open(r/'controller.log','ab',buffering=0);p=subprocess.Popen(['/home/ubuntu/anaconda3/envs/mei_env/bin/python','-u',str(r/'controller.py')],cwd=str(r.parent),env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True,close_fds=True);(r/'controller.pid').write_text(str(p.pid));print(json.dumps(dict(state='LAUNCHED',pid=p.pid,task=str(r),new_fits=9,epochs=100,test_opened=False)))""")
        (ARCHIVE/'LAUNCH.json').write_text(json.dumps(d,indent=2));return d
    finally:c.close()

def repair():
    c=connect();rev=ARCHIVE/'startup_revision_01';rev.mkdir(parents=True,exist_ok=True)
    try:
        assert c.get_transport().getpeername()[0]=='10.16.126.245'
        src="""import pathlib,json,shutil,os,subprocess
r=pathlib.Path('/home/ubuntu/DCDLP-main/L3_RESP_SET_COLLAB100_20261021');status=json.loads((r/'STATUS.json').read_text());assert status['state']=='FAILED';assert not list(r.glob('results/*/seed[0-2]/result.json'));pids=[]
for f in ['controller.pid','ACTIVE.json']:
 q=r/f
 if q.exists():
  try:pids.append(int((q.read_text() if f.endswith('.pid') else json.loads(q.read_text())['pid']).strip()))
  except Exception:pass
for pid in pids:
 try:os.kill(pid,0)
 except ProcessLookupError:continue
 else:raise RuntimeError('STALE_CONTROLLER_STILL_ALIVE '+str(pid))
assert json.loads((pathlib.Path('/dev/shm/RESP_SET_COLLAB_20261021/READY.json')).read_text())['state']=='COMPLETE';b=r/'infrastructure_revisions/revision_01';b.mkdir(parents=True,exist_ok=True)
for name in ['runner.py','controller.py','event_ops.py','server.py','SOURCE_FREEZE.json','STATUS.json','ACTIVE.json','controller.log']:
 q=r/name
 if q.is_file():shutil.copy2(q,b/name)
for q in (r/'logs').glob('*.log'):shutil.copy2(q,b/q.name)
print(json.dumps(dict(state='BACKUP_PASS',pids_checked=pids,results_exist=False,ram_cache_preserved=True,backup=str(b),failed_status=status)))"""
        backup=remote_py(c,src)
        sftp=c.open_sftp();remote=REMOTE+'/infrastructure_revisions/revision_01';rev.mkdir(exist_ok=True)
        for name in ['runner.py','controller.py','event_ops.py','server.py','SOURCE_FREEZE.json','STATUS.json','ACTIVE.json','controller.log','logs/exactness.log','logs/prepare.log','logs/smoke_M0.log','logs/smoke_RESP_SET.log']:
            try:sftp.get(REMOTE+'/'+name,str(rev/name.replace('/','_')))
            except IOError:pass
        sftp.close()
        freeze=json.loads((HERE/'SOURCE_FREEZE.json').read_text());old_hashes=freeze['task_source_hashes'];new_hashes={name:sha(HERE/name) for name in TASK_FILES}
        assert old_hashes['runner.py']!=new_hashes['runner.py']
        freeze['task_source_hashes']=new_hashes;freeze['startup_revision']=dict(number=1,reason='corrected candidate tensor orientation when mapping (2,B) endpoints to canonical keys; no completed model fit or result existed',previous_task_source_hashes=old_hashes)
        freeze['workspace_verification']['remote']['disk_free']=backup.get('disk_free',freeze['workspace_verification']['remote'].get('disk_free'))
        (HERE/'SOURCE_FREEZE.json').write_text(json.dumps(freeze,indent=2));shutil.copy2(HERE/'runner.py',rev/'runner.py.fixed');shutil.copy2(HERE/'SOURCE_FREEZE.json',ARCHIVE/'SOURCE_FREEZE.json')
        sftp=c.open_sftp()
        for name in ['runner.py','server.py','SOURCE_FREEZE.json']:sftp.put(str(HERE/name),REMOTE+'/'+name)
        sftp.close()
        check=remote_py(c,"""import pathlib,json,hashlib
r=pathlib.Path('/home/ubuntu/DCDLP-main/L3_RESP_SET_COLLAB100_20261021');f=json.loads((r/'SOURCE_FREEZE.json').read_text());actual={k:hashlib.sha256((r/k).read_bytes()).hexdigest() for k in f['task_source_hashes']};assert actual==f['task_source_hashes'];assert json.loads((r/'STATUS.json').read_text())['state']=='FAILED';print(json.dumps(dict(state='PASS',source_hashes_match=True,no_results=True,prepared_ram_cache_preserved=True)))""")
        (rev/'REPAIR_AUDIT.json').write_text(json.dumps(dict(backup=backup,post_upload=check,previous_hashes=old_hashes,new_hashes=new_hashes),indent=2));return check
    finally:c.close()

def status():
    c=connect()
    try:
        d=remote_py(c,"""import pathlib,json,subprocess,shutil
r=pathlib.Path('/home/ubuntu/DCDLP-main/L3_RESP_SET_COLLAB100_20261021');d={'status':json.loads((r/'STATUS.json').read_text()) if (r/'STATUS.json').is_file() else None,'active':json.loads((r/'ACTIVE.json').read_text()) if (r/'ACTIVE.json').is_file() else None,'preparation':json.loads((r/'reports/PREPARE_PROGRESS.json').read_text()) if (r/'reports/PREPARE_PROGRESS.json').is_file() else None,'preflight':json.loads((r/'reports/PREFLIGHT_COMPLETE.json').read_text()) if (r/'reports/PREFLIGHT_COMPLETE.json').is_file() else None,'progress':{str(p.relative_to(r)):json.loads(p.read_text()) for p in r.glob('results/*/seed[0-2]/progress.json')},'gpu':subprocess.getoutput('nvidia-smi --query-gpu=utilization.gpu,memory.used,memory.free --format=csv,noheader,nounits'),'gpu_apps':subprocess.getoutput('nvidia-smi --query-compute-apps=pid,process_name --format=csv,noheader'),'disk_free':shutil.disk_usage(r).free,'shm_free':shutil.disk_usage('/dev/shm').free,'logs':{p.name:p.read_text(errors='replace')[-1000:] for p in sorted((r/'logs').glob('*.log'),key=lambda q:q.stat().st_mtime,reverse=True)[:4]}};print(json.dumps(d))""")
        (ARCHIVE/'LATEST_STATUS.json').write_text(json.dumps(d,indent=2));return d
    finally:c.close()

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('cmd',choices=['deploy','exactness','launch','repair','status']);a=ap.parse_args()
    if a.cmd=='deploy':print(json.dumps(deploy(),indent=2))
    elif a.cmd=='exactness':print(json.dumps(exactness(),indent=2))
    elif a.cmd=='launch':print(json.dumps(launch(),indent=2))
    elif a.cmd=='repair':print(json.dumps(repair(),indent=2))
    else:print(json.dumps(status(),indent=2))
