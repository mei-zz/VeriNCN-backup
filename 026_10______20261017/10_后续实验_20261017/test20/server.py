"""Launch/fetch the authorized one-pass 20-epoch test scoring."""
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
TASK = 'TEST20_20261018'
REMOTE = ROOT + '/' + TASK
PY = '/home/ubuntu/anaconda3/envs/mei_env/bin/python'
ARMS = ['B0', 'B3', 'D_CONTEXT', 'D_COS', 'N_CONTEXT',
        'FIXED_CONTEXT', 'COUNT_CONTEXT', 'ROUTER_SHUFFLE_CONTEXT', 'GLOBAL_CAP_CONTEXT']
UPLOAD = ('test20_common.py', 'runner.py', 'controller.py', 'PROTOCOL.md',
          'TEST_AUTHORIZATION_20EPOCH_20261018.md', 'TEST_OPEN_STARTED_20EPOCH.json',
          'SOURCE_FREEZE.json')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_marker():
    marker = dict(
        state='OPEN', authorized_on='2026-10-18',
        authorization_file='TEST_AUTHORIZATION_20EPOCH_20261018.md',
        scope='one-pass scoring of the 270 predeclared 20-epoch final checkpoints',
        arms=ARMS, datasets=['cora', 'pubmed', 'citeseer'], seeds=list(range(10)),
        checkpoints=270, one_pass=True, no_selection=True, test_reuse=True,
    )
    (HERE / 'TEST_OPEN_STARTED_20EPOCH.json').write_text(json.dumps(marker, indent=2), encoding='utf8')
    return marker


def write_freeze():
    files = [p for p in UPLOAD if p != 'SOURCE_FREEZE.json']
    freeze = dict(task=TASK, created_local=time.strftime('%Y-%m-%dT%H:%M:%S'),
                  files={p: sha(HERE / p) for p in files},
                  checkpoints=270, epochs=20, arms=ARMS,
                  test_reuse=True, no_selection=True,
                  authorization='TEST_AUTHORIZATION_20EPOCH_20261018.md')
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
base=r/'PAPER_THREE_INNOVATIONS_FINAL_20261017'
budget=r/'BUDGET20_20261017'
cap=r/'CAP20_20261017'
gpu=subprocess.check_output(['nvidia-smi','--query-gpu=memory.free,memory.total','--format=csv,noheader,nounits'],text=True).strip()
apps=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name','--format=csv,noheader'],text=True).strip()
print(json.dumps(dict(
  workspace=str(r.resolve()),
  formal_test=len(list((base/'test').glob('*/*/*/result.json'))),
  formal_test_marker=(r/'result/PAPER_THREE_INNOVATIONS_FINAL_20261017/TEST_OPEN_STARTED.json').is_file(),
  budget_train=len(list((budget/'training').glob('*/*/*/result.json'))),
  budget_checkpoints=len(list((budget/'training').glob('*/*/*/final.pt'))),
  cap_train=len(list((cap/'training').glob('*/*/*/result.json'))),
  cap_checkpoints=len(list((cap/'training').glob('*/*/*/final.pt'))),
  test_cache=all((base/'context_cache'/ds/'test.npz').is_file() for ds in ('cora','pubmed','citeseer')),
  test_cache_marker=all((base/'context_cache'/ds/'TEST_READY.json').is_file() for ds in ('cora','pubmed','citeseer')),
  gpu=gpu, compute_apps=apps, free_bytes=shutil.disk_usage(r).free,
  task_exists=(r/'TEST20_20261018').exists(),
)))
'''
    row = remote_python(client, source)
    row['free_gib'] = row['free_bytes'] / 2**30
    assert row['formal_test'] == 510 and row['formal_test_marker']
    assert row['budget_train'] == 210 and row['budget_checkpoints'] == 210
    assert row['cap_train'] == 60 and row['cap_checkpoints'] == 60
    assert row['test_cache'] and row['test_cache_marker']
    assert not row['compute_apps'], 'GPU_COMPUTE_APP_ACTIVE_STOP'
    assert int(row['gpu'].split(',')[0]) > 4000, 'INSUFFICIENT_GPU_MEMORY'
    assert row['free_bytes'] > 3 * 2**30, 'INSUFFICIENT_DISK'
    assert not row['task_exists'], 'REMOTE_TASK_EXISTS_DO_NOT_OVERWRITE'
    return row


def launch(client):
    audit_row = audit(client)
    write_marker()
    freeze = write_freeze()
    sftp = client.open_sftp()
    try:
        for folder in ('', 'logs', 'test', 'smoke', 'reports'):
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
    for _ in range(12):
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
        _, log_out, _ = client.exec_command(f'tail -100 {REMOTE}/controller.log', timeout=15)
        state['controller_log_tail'] = log_out.read().decode('utf8', 'replace')
    print(json.dumps(dict(launched=True, audit=audit_row, freeze=freeze['files'], state=state), indent=2))


def fetch(client):
    state = remote_python(client, f'''import json,pathlib,subprocess,shutil
p=pathlib.Path('{REMOTE}')
s=json.loads((p/'STATUS.json').read_text()) if (p/'STATUS.json').exists() else dict(state='MISSING')
log=(p/'controller.log').read_text()[-4000:] if (p/'controller.log').exists() else ''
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
        for name in ('reports/RESULTS.json', 'reports/ALL_PER_SEED_TEST_METRICS.csv',
                     'reports/FINAL_REPORT.md', 'reports/C2C_HANDOFF.md',
                     'CHECKPOINT_MANIFEST.json'):
            try:
                target = local / name
                target.parent.mkdir(parents=True, exist_ok=True)
                sftp.get(REMOTE + '/' + name, str(target))
            except IOError:
                pass
    finally:
        sftp.close()
    cmd = (f'cd {REMOTE} && tar -czf export_test_scores.tar.gz test reports STATUS.json CHECKPOINT_MANIFEST.json')
    _, stdout, stderr = client.exec_command(cmd, timeout=300)
    if stdout.channel.recv_exit_status():
        raise RuntimeError('EXPORT_TAR_FAILED ' + stderr.read().decode('utf8', 'replace')[-2000:])
    local_tar = local / 'export_test_scores.tar.gz'
    sftp = client.open_sftp()
    try:
        sftp.get(REMOTE + '/export_test_scores.tar.gz', str(local_tar))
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
