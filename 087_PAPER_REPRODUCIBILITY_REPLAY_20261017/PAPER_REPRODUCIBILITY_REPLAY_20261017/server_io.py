"""Use the already authorized SSH helper without displaying its credentials."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REMOTE = '/home/ubuntu/DCDLP-main'
TASK = HERE.name
sys.path.insert(0, 'E:/Z')
from v35a_ssh import connect


def remote_python(client, source):
    stdin, stdout, stderr = client.exec_command('/home/ubuntu/anaconda3/envs/mei_env/bin/python -', timeout=40)
    stdin.write(source)
    stdin.channel.shutdown_write()
    content = stdout.read().decode('utf8', 'replace')
    err = stderr.read().decode('utf8', 'replace')
    code = stdout.channel.recv_exit_status()
    if code:
        raise RuntimeError(f'Remote diagnostic failed: {code}: {err[-1500:]}')
    return json.loads(content)


def launch(client):
    old = ROOT / 'PAPER_FAST_TRACK_20261016/lpformer'
    paths = [ROOT / 'pyproject.toml', old / 'run.py', old / 'compatibility.py']
    paths += list((old / 'third_party/LPFormer_official/src').rglob('*.py'))
    expected = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    source = '''import hashlib,json,pathlib,shutil,subprocess
r=pathlib.Path('/home/ubuntu/DCDLP-main')
expected=EXPECTED
actual={p:hashlib.sha256((r/p).read_bytes()).hexdigest() for p in expected}
g=subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,memory.total','--format=csv,noheader,nounits'],text=True).strip()
fits=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name','--format=csv,noheader'],text=True).strip()
print(json.dumps(dict(remote_root=str(r.resolve()),source_hashes_match=actual==expected,source_files=len(expected),gpu=g,compute_apps=fits,free_bytes=shutil.disk_usage(r).free,task_exists=(r/'TASK_NAME').exists(),remote_git_metadata=(r/'.git').exists())))
'''.replace('EXPECTED', repr(expected)).replace('TASK_NAME', TASK)
    audit = remote_python(client, source)
    audit['workspace'] = 'DCDLP-main'
    audit['local_git_root'] = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=str(ROOT)).decode('utf8').strip()
    audit['local_git_commit'] = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=str(ROOT)).decode('ascii').strip()
    assert Path(audit['local_git_root']).resolve() == ROOT.resolve()
    assert ROOT.name == 'DCDLP-main'
    assert audit['remote_root'] == REMOTE and audit['source_hashes_match']
    assert not audit['task_exists'], 'REMOTE_TASK_ALREADY_EXISTS_DO_NOT_OVERWRITE'
    assert not audit['compute_apps'], 'OTHER_GPU_COMPUTE_ACTIVE_STOP'
    assert audit['free_bytes'] > 2 * 2**30
    out = ROOT / 'result/innovation_strengthening' / TASK
    out.mkdir(parents=True, exist_ok=True)
    (out / 'WORKSPACE_AND_SOURCE_VERIFICATION.json').write_text(json.dumps(audit, indent=2), encoding='utf8')
    sftp = client.open_sftp()
    sftp.mkdir(REMOTE + '/' + TASK)
    sftp.mkdir(REMOTE + '/' + TASK + '/runtime')
    sftp.put(str(HERE / 'replay.py'), REMOTE + '/' + TASK + '/replay.py')
    sftp.put(str(out / 'PROTOCOL.md'), REMOTE + '/' + TASK + '/PROTOCOL.md')
    sftp.close()
    command = f'cd {REMOTE} && OMP_NUM_THREADS=2 NUMBA_NUM_THREADS=16 nohup /home/ubuntu/anaconda3/envs/mei_env/bin/python -u {TASK}/replay.py > {TASK}/runtime/controller.log 2>&1 < /dev/null &'
    _, stdout, stderr = client.exec_command(command, timeout=10)
    code = stdout.channel.recv_exit_status()
    assert code == 0, stderr.read().decode()
    print(json.dumps(dict(launched=True, verification=audit)))


def fetch(client):
    source = '''import json,pathlib,subprocess
p=pathlib.Path('/home/ubuntu/DCDLP-main/TASK_NAME/runtime')
s=json.loads((p/'STATUS.json').read_text()) if (p/'STATUS.json').exists() else dict(state='STARTING')
g=subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,memory.total','--format=csv,noheader,nounits'],text=True).strip()
logs={x.name:x.read_text()[-1600:] for x in p.glob('*.log')}
print(json.dumps(dict(status=s,gpu=g,logs=logs)))
'''.replace('TASK_NAME', TASK)
    status = remote_python(client, source)
    out = ROOT / 'result/innovation_strengthening' / TASK
    sftp = client.open_sftp()
    for name in ('STATUS.json', 'RESULT.json'):
        try:
            sftp.get(REMOTE + '/' + TASK + '/runtime/' + name, str(out / name))
        except FileNotFoundError:
            pass
    for repeat in (0, 1):
        remote_folder = REMOTE + '/' + TASK + f'/runtime/replay_{repeat}'
        for remote_file, local_file in [('REPLAY_AUDIT.json', f'REPLAY_{repeat}_AUDIT.json'),
                                        ('runtime/training/cora/seed_0/result.json', f'REPLAY_{repeat}_TRAINING.json')]:
            try:
                sftp.get(remote_folder + '/' + remote_file, str(out / local_file))
            except FileNotFoundError:
                pass
    sftp.close()
    (out / 'LATEST_SERVER_STATUS.json').write_text(json.dumps(status, indent=2), encoding='utf8')
    print(json.dumps(status))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=('launch', 'fetch'))
    args = parser.parse_args()
    client = connect()
    try:
        launch(client) if args.command == 'launch' else fetch(client)
    finally:
        client.close()
