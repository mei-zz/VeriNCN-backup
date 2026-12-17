"""Silent use of the project's existing SSH authentication helper."""
from pathlib import Path
import sys,json,hashlib,subprocess,argparse,stat
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
OUT=ROOT/'result/PAPER_BUDDY_BASELINE_20261018'
sys.path.insert(0,str(ROOT/'PAPER_REPRODUCIBILITY_REPLAY_20261017'))
from server_io import connect,remote_python

def preflight(client):
    expected={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ('pyproject.toml','PAPER_THREE_INNOVATIONS_FINAL_20261017/common.py')}
    code='''import pathlib,json,hashlib,subprocess,shutil,importlib.util,torch,os
r=pathlib.Path('/home/ubuntu/DCDLP-main');expected=EXPECTED
versions={k:bool(importlib.util.find_spec(k)) for k in ['torch_geometric','torch_sparse','torch_scatter','datasketch','pandas','scipy','numba','ogb','wandb']}
gpu=subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,memory.total','--format=csv,noheader,nounits'],text=True).strip()
apps=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name','--format=csv,noheader'],text=True).strip()
print(json.dumps(dict(remote_root=str(r.resolve()),remote_git=(r/'.git').exists(),torch=torch.__version__,python=sys.version if False else __import__('sys').version,packages=versions,gpu=gpu,compute_apps=apps,cpu_count=os.cpu_count(),free_bytes=shutil.disk_usage(r).free,source_match={p:hashlib.sha256((r/p).read_bytes()).hexdigest()==v for p,v in expected.items()},task_exists=(r/'PAPER_BUDDY_BASELINE_20261018').exists(),budget20_exists=(r/'BUDGET20_20261017').exists())))
'''.replace('EXPECTED',repr(expected))
    audit=remote_python(client,code)
    audit['local_git_root']=subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=str(ROOT)).decode().strip()
    audit['local_git_commit']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=str(ROOT)).decode().strip()
    assert Path(audit['local_git_root']).resolve()==ROOT.resolve() and ROOT.name=='DCDLP-main'
    assert audit['remote_root']=='/home/ubuntu/DCDLP-main' and all(audit['source_match'].values())
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'PREFLIGHT.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
    print(json.dumps(audit))

def deploy(client):
    preflight(client);audit=json.loads((OUT/'PREFLIGHT.json').read_text())
    assert not audit['task_exists'] and not audit['compute_apps'] and audit['free_bytes']>3*2**30
    upstream=HERE/'third_party/BUDDY_official'
    files=list(HERE.glob('*.py'))+[HERE/'protocol.json']+list((upstream/'src').rglob('*.py'))+[upstream/'LICENSE',upstream/'README.md']
    locked=files+[ROOT/'pyproject.toml',ROOT/'PAPER_THREE_INNOVATIONS_FINAL_20261017/common.py',OUT/'PROTOCOL.md']
    lock=dict(files={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in locked},test_authorized=False,architecture_frozen=True,training_runs=30)
    (OUT/'SOURCE_FREEZE.json').write_text(json.dumps(lock,indent=2),encoding='utf8')
    s=client.open_sftp();created=set()
    def mkdir(path):
        if path in created:return
        try:s.stat(path)
        except FileNotFoundError:
            mkdir(path.rsplit('/',1)[0]);s.mkdir(path)
        created.add(path)
    for p in files+list((HERE/'wheels').glob('*.whl'))+list(OUT.glob('*.json'))+[OUT/'PROTOCOL.md']:
        remote='/home/ubuntu/DCDLP-main/'+p.relative_to(ROOT).as_posix();mkdir(remote.rsplit('/',1)[0]);s.put(str(p),remote)
    s.close()
    cmd='/home/ubuntu/anaconda3/envs/mei_env/bin/python -m pip install --no-deps --no-index /home/ubuntu/DCDLP-main/PAPER_BUDDY_BASELINE_20261018/wheels/datasketch-1.6.5-py3-none-any.whl'
    _,o,e=client.exec_command(cmd,timeout=60);stdout=o.read().decode();err=e.read().decode();assert o.channel.recv_exit_status()==0,err[-1500:]
    print(json.dumps(dict(deployed=len(files),datasketch_installed=True)))

def smoke(client):
    cmd='cd /home/ubuntu/DCDLP-main && NUMBA_NUM_THREADS=12 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 /home/ubuntu/anaconda3/envs/mei_env/bin/python -u PAPER_BUDDY_BASELINE_20261018/runner.py sanity > PAPER_BUDDY_BASELINE_20261018/sanity_prelaunch.log 2>&1'
    _,o,e=client.exec_command(cmd,timeout=180);code=o.channel.recv_exit_status()
    d=remote_python(client,"""import pathlib,json
r=pathlib.Path('/home/ubuntu/DCDLP-main');p=r/'result/PAPER_BUDDY_BASELINE_20261018/SANITY.json';log=r/'PAPER_BUDDY_BASELINE_20261018/sanity_prelaunch.log'
print(json.dumps(dict(sanity=json.loads(p.read_text()) if p.exists() else None,log_tail=log.read_text()[-2500:])))
""")
    print(json.dumps(d));assert code==0,'PRELAUNCH_SANITY_FAILED'
    (OUT/'LOCAL_SANITY_OBSERVATION.json').write_text(json.dumps(d,indent=2),encoding='utf8')

def sync(client):
    state=remote_python(client,"""import pathlib,json,time,shutil
p=pathlib.Path('/home/ubuntu/DCDLP-main/PAPER_BUDDY_BASELINE_20261018')
assert not list(p.glob('training/*/seed_*/result.json'))
if (p/'STATUS.json').exists():
 assert json.loads((p/'STATUS.json').read_text())['state']=='FAILED'
 archive=p/'prelaunch_failures'/str(int(time.time()));archive.mkdir(parents=True)
 (p/'STATUS.json').rename(archive/'STATUS.json')
 if (p/'controller.log').exists():shutil.copy2(p/'controller.log',archive/'controller.log')
 if (p/'logs').exists():shutil.copytree(p/'logs',archive/'logs')
print(json.dumps(dict(no_formal_training=True)))
""")
    lockpath=OUT/'SOURCE_FREEZE.json';old=json.loads(lockpath.read_text());new=dict(old)
    new['files']={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in old['files']}
    version=len(list(OUT.glob('SOURCE_FREEZE_PRELAUNCH_*.json')))
    (OUT/('SOURCE_FREEZE_PRELAUNCH_'+str(version)+'.json')).write_text(json.dumps(old,indent=2),encoding='utf8')
    lockpath.write_text(json.dumps(new,indent=2),encoding='utf8')
    s=client.open_sftp()
    for rel in new['files']:
        if old['files'][rel]!=new['files'][rel]:s.put(str(ROOT/rel),'/home/ubuntu/DCDLP-main/'+rel)
    s.put(str(lockpath),'/home/ubuntu/DCDLP-main/result/PAPER_BUDDY_BASELINE_20261018/SOURCE_FREEZE.json')
    s.close();print(json.dumps(dict(prelaunch_only_update=True,changed=[p for p in old['files'] if old['files'][p]!=new['files'][p]])))

def launch(client):
    source="""import pathlib,json,subprocess
r=pathlib.Path('/home/ubuntu/DCDLP-main');p=r/'PAPER_BUDDY_BASELINE_20261018'
assert not (p/'STATUS.json').exists()
assert json.loads((r/'result/PAPER_BUDDY_BASELINE_20261018/SANITY.json').read_text())['state']=='PASS'
f=(p/'controller.log').open('w');env=__import__('os').environ.copy();env.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',NUMBA_NUM_THREADS='12')
proc=subprocess.Popen(['/home/ubuntu/anaconda3/envs/mei_env/bin/python','-u',str(p/'controller.py')],cwd=str(r),env=env,stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True)
print(json.dumps(dict(launched=True,pid=proc.pid,test_accessed=False,planned_training=30,epochs=100)))
"""
    d=remote_python(client,source);print(json.dumps(d));(OUT/'LAUNCH.json').write_text(json.dumps(d,indent=2),encoding='utf8')

def fetch(client):
    d=remote_python(client,"""import pathlib,json,subprocess
r=pathlib.Path('/home/ubuntu/DCDLP-main');p=r/'PAPER_BUDDY_BASELINE_20261018'
s=json.loads((p/'STATUS.json').read_text()) if (p/'STATUS.json').exists() else dict(state='STARTING')
progress={str(x.relative_to(p)):json.loads(x.read_text()) for x in p.glob('training/*/seed_*/progress.json')}
cache={str(x.relative_to(p)):json.loads(x.read_text()) for x in p.glob('cache/*/progress.json')}
logs={x.name:x.read_text()[-1800:] for x in (p/'logs').glob('*.log') if 'Traceback' in x.read_text()}
if (p/'controller.log').exists() and 'Traceback' in (p/'controller.log').read_text():logs['controller']=(p/'controller.log').read_text()[-2000:]
gpu=subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,memory.total','--format=csv,noheader,nounits'],text=True).strip()
print(json.dumps(dict(status=s,training_progress=progress,cache_progress=cache,errors=logs,gpu=gpu,new_test_accessed=False)))
""")
    s=client.open_sftp()
    remote='/home/ubuntu/DCDLP-main/result/PAPER_BUDDY_BASELINE_20261018'
    for p in s.listdir_attr(remote):
        if p.filename.endswith(('.json','.csv','.md')):s.get(remote+'/'+p.filename,str(OUT/p.filename))
    s.close();(OUT/'LATEST_SERVER_STATUS.json').write_text(json.dumps(d,indent=2),encoding='utf8')
    copy=Path('E:/Z/后续实验结果_20261018/09_BUDDY_BASELINE_20261018');copy.mkdir(parents=True,exist_ok=True)
    import shutil
    for p in OUT.iterdir():
        if p.is_file():shutil.copy2(str(p),str(copy/p.name))
    compact=dict(state=d['status'].get('state'),completed=d['status'].get('completed'),prepared=d['status'].get('prepared'),preparing=d['status'].get('preparing'),gpu=d['gpu'],cache_progress=d['cache_progress'],errors=d['errors'],runs=[dict(path=k,epoch=v.get('epoch'),seconds=v.get('seconds')) for k,v in d['training_progress'].items()])
    print(json.dumps(compact))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',nargs='?',default='preflight',choices=['preflight','deploy','smoke','sync','launch','fetch']);args=p.parse_args();client=connect()
    try:globals()[args.command](client)
    finally:client.close()
