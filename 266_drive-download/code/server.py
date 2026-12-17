"""Launch/fetch the validation-only SEAL baseline."""
import argparse
import hashlib
import json
import sys
import tarfile
import time
from pathlib import Path

sys.path.insert(0, 'E:/Z')
from v35a_ssh import connect

HERE = Path(__file__).resolve().parent
ROOT = '/home/ubuntu/DCDLP-main'
TASK = 'PAPER_SEAL_BASELINE_20261018'
REMOTE = ROOT + '/' + TASK
PY = '/home/ubuntu/anaconda3/envs/mei_env/bin/python'
BUDDY_REL = 'PAPER_BUDDY_BASELINE_20261018/third_party/BUDDY_official'
UPLOAD = ('seal_baseline.py', 'controller.py', 'PROTOCOL.md', 'SOURCE_FREEZE.json')
SOURCE_FILES = (
    'PAPER_SEAL_BASELINE_20261018/seal_baseline.py',
    'PAPER_SEAL_BASELINE_20261018/controller.py',
    'PAPER_SEAL_BASELINE_20261018/PROTOCOL.md',
    BUDDY_REL + '/src/datasets/seal.py',
    BUDDY_REL + '/src/models/seal.py',
    BUDDY_REL + '/src/labelling_tricks.py',
    BUDDY_REL + '/src/utils.py',
)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_freeze():
    root = Path('E:/我的资料库/Documents/Downloads/DCDLP-main')
    files = {rel: sha(root / rel) for rel in SOURCE_FILES}
    freeze = dict(
        task=TASK, created_local=time.strftime('%Y-%m-%dT%H:%M:%S'),
        source='vendored SEAL from BUDDY_official, commit 3562d94a07d1166faa0949030824bf75ad9bb2c4',
        files=files, epochs=20, seeds=list(range(10)),
        datasets=['cora', 'pubmed', 'citeseer'], validation_only=True,
        test_accessed=False, new_split=False, cache='none (dynamic subgraphs)',
    )
    (HERE / 'SOURCE_FREEZE.json').write_text(json.dumps(freeze, indent=2), encoding='utf8')
    return freeze


def remote_python(client, source, timeout=120):
    stdin, stdout, stderr = client.exec_command(PY + ' -', timeout=timeout)
    stdin.write(source)
    stdin.channel.shutdown_write()
    out = stdout.read().decode('utf8', 'replace')
    err = stderr.read().decode('utf8', 'replace')
    code = stdout.channel.recv_exit_status()
    if code:
        raise RuntimeError('REMOTE_PYTHON_FAILED ' + str(code) + ': ' + err[-2500:])
    return json.loads(out)


def audit(client):
    source = '''import json,pathlib,shutil,subprocess
r=pathlib.Path('/home/ubuntu/DCDLP-main')
buddy=r/'PAPER_BUDDY_BASELINE_20261018'
budget=r/'BUDGET20_20261017'
seal=r/'PAPER_BUDDY_BASELINE_20261018/third_party/BUDDY_official/src/datasets/seal.py'
gpu=subprocess.check_output(['nvidia-smi','--query-gpu=memory.free,memory.total','--format=csv,noheader,nounits'],text=True).strip()
apps=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name','--format=csv,noheader'],text=True).strip()
print(json.dumps(dict(
  workspace=str(r.resolve()),
  buddy_train=len(list((buddy/'training').glob('*/*/result.json'))),
  buddy_test=len(list((buddy/'test').glob('*/*/*/result.json'))),
  budget_train=len(list((budget/'training').glob('*/*/*/result.json'))),
  seal_source=seal.is_file(),
  gpu=gpu, compute_apps=apps, free_bytes=shutil.disk_usage(r).free,
  task_exists=(r/'PAPER_SEAL_BASELINE_20261018').exists(),
)))
'''
    row = remote_python(client, source)
    row['free_gib'] = row['free_bytes'] / 2**30
    assert row['buddy_train'] == 30 and row['buddy_test'] == 60
    assert row['budget_train'] == 210 and row['seal_source']
    assert not row['compute_apps'], 'GPU_COMPUTE_APP_ACTIVE_STOP'
    assert int(row['gpu'].split(',')[0]) > 4000, 'INSUFFICIENT_GPU_MEMORY'
    assert row['free_bytes'] > 2 * 2**30, 'INSUFFICIENT_DISK'
    assert not row['task_exists'], 'REMOTE_TASK_EXISTS_DO_NOT_OVERWRITE'
    return row


def launch(client):
    audit_row = audit(client)
    freeze = write_freeze()
    sftp = client.open_sftp()
    try:
        for folder in ('', 'logs', 'training', 'smoke', 'reports'):
            path = REMOTE + (('/' + folder) if folder else '')
            try:
                sftp.stat(path)
            except IOError:
                sftp.mkdir(path)
        for name in UPLOAD:
            sftp.put(str(HERE / name), REMOTE + '/' + name)
    finally:
        sftp.close()
    cmd = (
        f'cd {ROOT} && OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 '
        f'NUMBA_NUM_THREADS=8 nohup {PY} -u {TASK}/controller.py > {TASK}/controller.log 2>&1 < /dev/null &'
    )
    _, stdout, stderr = client.exec_command(cmd, timeout=15)
    assert stdout.channel.recv_exit_status() == 0
    state = None
    for _ in range(18):
        time.sleep(5)
        try:
            state = remote_python(client, f'''import json,pathlib
p=pathlib.Path('{REMOTE}/STATUS.json')
print(json.dumps(json.loads(p.read_text()) if p.exists() else dict(state='STARTING')))''')
        except Exception as error:
            state = dict(state='STATUS_READ_ERROR', error=str(error))
        if state.get('state') in ('PREPARING', 'RUNNING', 'COMPLETE', 'FAILED'):
            break
    if state.get('state') == 'FAILED':
        _, log_out, _ = client.exec_command(f'tail -120 {REMOTE}/controller.log', timeout=15)
        state['controller_log_tail'] = log_out.read().decode('utf8', 'replace')
    print(json.dumps(dict(launched=True, audit=audit_row, freeze=freeze['files'], state=state), indent=2))


def fetch(client):
    state = remote_python(client, f'''import json,pathlib,subprocess,shutil
p=pathlib.Path('{REMOTE}')
s=json.loads((p/'STATUS.json').read_text()) if (p/'STATUS.json').exists() else dict(state='MISSING')
log=(p/'controller.log').read_text()[-5000:] if (p/'controller.log').exists() else ''
gpu=subprocess.check_output(['nvidia-smi','--query-gpu=memory.free,memory.total','--format=csv,noheader,nounits'],text=True).strip()
print(json.dumps(dict(status=s,controller_log_tail=log,gpu=gpu,free_bytes=shutil.disk_usage('/home/ubuntu').free)))
''')
    local = HERE / 'server_results'
    local.mkdir(parents=True, exist_ok=True)
    sftp = client.open_sftp()
    try:
        for name in ('STATUS.json', 'controller.log'):
            try:
                sftp.get(REMOTE + '/' + name, str(local / name))
            except IOError:
                pass
        for name in ('reports/RESULTS.json', 'reports/SEAL_VALIDATION_PER_SEED.csv',
                     'reports/FINAL_REPORT.md', 'reports/C2C_HANDOFF.md'):
            try:
                target = local / name
                target.parent.mkdir(parents=True, exist_ok=True)
                sftp.get(REMOTE + '/' + name, str(target))
            except IOError:
                pass
    finally:
        sftp.close()
    cmd = (f'cd {REMOTE} && tar -czf export_seal.tar.gz --exclude=final.pt training reports STATUS.json')
    _, stdout, stderr = client.exec_command(cmd, timeout=600)
    if stdout.channel.recv_exit_status():
        raise RuntimeError('EXPORT_TAR_FAILED ' + stderr.read().decode('utf8', 'replace')[-2000:])
    local_tar = local / 'export_seal.tar.gz'
    sftp = client.open_sftp()
    try:
        sftp.get(REMOTE + '/export_seal.tar.gz', str(local_tar))
    finally:
        sftp.close()
    with tarfile.open(local_tar, 'r:gz') as archive:
        archive.extractall(local)
    (local / 'SERVER_STATUS.json').write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding='utf8')
    print(json.dumps(dict(fetched=True, state=state['status'].get('state'),
                          local_tar=str(local_tar), bytes=local_tar.stat().st_size), indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=('launch', 'fetch', 'status'))
    args = parser.parse_args()
    client = connect()
    try:
        if args.command == 'launch':
            launch(client)
        elif args.command == 'fetch':
            fetch(client)
        else:
            print(json.dumps(audit(client), indent=2))
    finally:
        client.close()
