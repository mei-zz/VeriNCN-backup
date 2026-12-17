"""Silent SSH deployment / bounded status / results retrieval. No credential output."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TASK = HERE.name
REMOTE = '/home/ubuntu/DCDLP-main'
OUT = ROOT / 'result/innovation_strengthening' / TASK
ARCHIVE = Path('E:/Z/后续实验结果_20261018/19_L2_COMPONENT_ABLATION_20261019')
sys.path.insert(0, 'E:/Z')
from v35a_ssh import connect


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def remote_python(client, source):
    i, o, e = client.exec_command('/home/ubuntu/anaconda3/envs/mei_env/bin/python -', timeout=45)
    i.write(source)
    i.channel.shutdown_write()
    output = o.read().decode('utf8', 'replace')
    err = e.read().decode('utf8', 'replace')
    assert o.channel.recv_exit_status() == 0, err[-2500:]
    return json.loads(output)


def launch(client):
    audit = json.loads((OUT/'WORKSPACE_VERIFICATION.json').read_text())
    assert audit['source_match'] and ROOT.name == 'DCDLP-main'
    assert subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=str(ROOT)).decode().strip().replace('\\','/') == ROOT.as_posix()
    expected = audit['expected_hashes']
    snapshot = remote_python(client, '''import pathlib,json,shutil,hashlib,subprocess
r=pathlib.Path('/home/ubuntu/DCDLP-main');expected=EXPECTED
print(json.dumps(dict(root=str(r.resolve()),source_match=all(hashlib.sha256((r/k).read_bytes()).hexdigest()==v for k,v in expected.items()),free_bytes=shutil.disk_usage(r).free,task_exists=(r/'TASK').exists(),apps=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name','--format=csv,noheader'],text=True).strip())))
'''.replace('EXPECTED',repr(expected)).replace("'TASK'",repr(TASK)))
    assert snapshot['root'] == REMOTE and snapshot['source_match']
    assert not snapshot['task_exists'], 'TASK_EXISTS: inspect; never overwrite a deployed study'
    assert not snapshot['apps'], 'GPU already active; inspect before launch'
    assert snapshot['free_bytes'] > 2*2**30 + 150*2**20, 'Insufficient disk reserve for this batch'
    files = {p.relative_to(ROOT).as_posix():sha(p) for p in (HERE/'runner.py',HERE/'controller.py',HERE/'PROTOCOL.md')}
    files.update(expected)
    lock = dict(task=TASK,date='2026-10-19',files=files,test_opened=False)
    (HERE/'SOURCE_FREEZE.json').write_text(json.dumps(lock,indent=2),encoding='utf8')
    sftp = client.open_sftp()
    remote_dir = REMOTE+'/'+TASK
    sftp.mkdir(remote_dir)
    for child in ('logs','reports','results'):
        sftp.mkdir(remote_dir+'/'+child)
    for name in ('runner.py','controller.py','PROTOCOL.md','NOVELTY_AND_DECISION.md','SOURCE_FREEZE.json'):
        sftp.put(str(HERE/name),remote_dir+'/'+name)
    sftp.close()
    result = remote_python(client, '''import json,subprocess,pathlib,os
r=pathlib.Path('/home/ubuntu/DCDLP-main/TASK')
shared=r.parent/'L2_JOINT_OPTIMIZATION_20261019/cache'
assert shared.resolve()==pathlib.Path('/dev/shm/DCDLP_L2_JOINT_20261019_cache')
assert all((shared/d/'READY.json').is_file() for d in ('cora','pubmed','citeseer'))
(r/'cache').symlink_to(shared,target_is_directory=True)
log=open(r/'controller.log','ab',buffering=0)
env=os.environ.copy();env.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',NUMBA_NUM_THREADS='4',PYTHONUNBUFFERED='1')
p=subprocess.Popen(['/home/ubuntu/anaconda3/envs/mei_env/bin/python','-u',str(r/'controller.py')],cwd=str(r.parent),env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True,close_fds=True)
(r/'controller.pid').write_text(str(p.pid))
print(json.dumps(dict(pid=p.pid,task=str(r),detached=True)))
'''.replace('/TASK', '/'+TASK))
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'LAUNCH.json').write_text(json.dumps(dict(preflight=snapshot,launch=result),indent=2),encoding='utf8')
    ARCHIVE.mkdir(parents=True,exist_ok=True)
    for name in ('PROTOCOL.md','NOVELTY_AND_DECISION.md','SOURCE_FREEZE.json','runner.py','controller.py','server.py'):
        import shutil
        shutil.copy2(str(HERE/name),str(ARCHIVE/name))
    print(json.dumps(result))


def status(client):
    result = remote_python(client, '''import json,pathlib,subprocess,shutil,os
r=pathlib.Path('/home/ubuntu/DCDLP-main/TASK')
state=json.loads((r/'STATUS.json').read_text()) if (r/'STATUS.json').is_file() else dict(state='STARTING')
progress={str(p.relative_to(r)):json.loads(p.read_text()) for p in r.glob('results/*/*/*/progress.json')}
errors={p.name:p.read_text(errors='replace')[-1500:] for p in (r/'logs').glob('*.log') if 'Traceback' in p.read_text(errors='replace')}
try:os.kill(int((r/'controller.pid').read_text()),0);alive=True
except (OSError,FileNotFoundError):alive=False
print(json.dumps(dict(state=state,controller_alive=alive,progress=progress,errors=errors,controller_tail=(r/'controller.log').read_text(errors='replace')[-1800:],gpu=subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,memory.total','--format=csv,noheader,nounits'],text=True).strip(),apps=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name,used_memory','--format=csv,noheader,nounits'],text=True).strip(),free_bytes=shutil.disk_usage(r).free)))
'''.replace('/TASK','/'+TASK))
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'LATEST_SERVER_STATUS.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(json.dumps(result))


def fetch(client):
    sftp=client.open_sftp()
    import stat
    def walk(remote, local):
        local.mkdir(parents=True,exist_ok=True)
        for attr in sftp.listdir_attr(remote):
            source=remote+'/'+attr.filename
            if stat.S_ISDIR(attr.st_mode):
                walk(source,local/attr.filename)
            elif attr.filename.endswith(('.json','.csv','.md','.npz','.pt','.log','.pid')):
                sftp.get(source,str(local/attr.filename))
    walk(REMOTE+'/'+TASK,ARCHIVE)
    sftp.close()
    print(json.dumps(dict(archive=str(ARCHIVE),files=sum(p.is_file() for p in ARCHIVE.rglob('*')))))


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('command',choices=('launch','status','fetch'))
    args=ap.parse_args()
    client=connect()
    try:
        {'launch':launch,'status':status,'fetch':fetch}[args.command](client)
    finally:
        client.close()
