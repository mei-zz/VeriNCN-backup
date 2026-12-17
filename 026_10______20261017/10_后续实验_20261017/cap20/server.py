"""Launch/fetch the BUDGET20_20261017 validation-only experiment.

Credentials are read by the existing v35a_ssh helper and are never printed.
"""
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
TASK = 'CAP20_20261017'
REMOTE = ROOT + '/' + TASK
PY = '/home/ubuntu/anaconda3/envs/mei_env/bin/python'
UPLOAD = ('cap20_common.py', 'runner.py', 'controller.py', 'PROTOCOL.md', 'SOURCE_FREEZE.json')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_freeze():
    files = [p for p in UPLOAD if p != 'SOURCE_FREEZE.json']
    freeze = dict(
        task=TASK, created_local=time.strftime('%Y-%m-%dT%H:%M:%S'),
        files={p: sha(HERE / p) for p in files},
        epochs=20, arms=['ROUTER_SHUFFLE_CONTEXT', 'GLOBAL_CAP_CONTEXT'],
        datasets=['cora', 'pubmed', 'citeseer'], seeds=list(range(10)),
        test_access=False, new_split=False,
        reference='ROUTER_SHUFFLE_CONTEXT uses the mechanism ROUTER_SHUFFLE 5-epoch ref; '
                  'GLOBAL_CAP_CONTEXT uses the formal D_CONTEXT 5-epoch ref for init/trace only; '
                  '20-epoch full and BUDGET20 controls are read-only references',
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
        raise RuntimeError('REMOTE_PYTHON_FAILED ' + str(code) + ': ' + err[-2000:])
    return json.loads(out)


def audit(client):
    source = '''import json,pathlib,shutil,subprocess
r=pathlib.Path('/home/ubuntu/DCDLP-main')
base=r/'PAPER_THREE_INNOVATIONS_FINAL_20261017'
mech=r/'PAPER_MECHANISM_120_20261017'
budget=r/'BUDGET20_20261017'
gpu=subprocess.check_output(['nvidia-smi','--query-gpu=memory.free,memory.total','--format=csv,noheader,nounits'],text=True).strip()
apps=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name','--format=csv,noheader'],text=True).strip()
print(json.dumps(dict(
  workspace=str(r.resolve()),
  base_common=(base/'common.py').is_file(),
  base_context_cache=(base/'context_cache').is_dir(),
  base_source_freeze=(r/'result/PAPER_THREE_INNOVATIONS_FINAL_20261017/SOURCE_FREEZE.json').is_file(),
  formal_train=len(list((base/'training').glob('*/*/*/*/result.json'))),
  formal_checkpoints=len(list((base/'training').glob('*/*/*/*/final.pt'))),
  formal_test=len(list((base/'test').glob('*/*/*/result.json'))),
  mechanism_train=len(list((mech/'training').glob('*/*/*/result.json'))),
  mechanism_checkpoints=len(list((mech/'training').glob('*/*/*/final.pt'))),
  budget_train=len(list((budget/'training').glob('*/*/*/result.json'))),
  budget_schedules=len(list((budget/'schedules').glob('*/negatives_seed*.npy'))),
  budget_design=json.loads((budget/'schedules'/'READY.json').read_text())['design'],
  budget_test_accessed=json.loads((budget/'STATUS.json').read_text()).get('test_accessed'),
  gpu=gpu, compute_apps=apps,
  free_bytes=shutil.disk_usage(r).free,
  task_exists=(r/'CAP20_20261017').exists(),
)))
'''
    row = remote_python(client, source)
    row['local_git_root'] = subprocess.check_output(
        ['git', 'rev-parse', '--show-toplevel'], cwd=str(HERE)
    ).decode('utf8', 'replace').strip() if (HERE / '.git').exists() else None
    row['free_gib'] = row['free_bytes'] / 2**30
    assert row['base_common'] and row['base_context_cache'] and row['base_source_freeze']
    assert row['formal_train'] == 600 and row['formal_checkpoints'] == 600 and row['formal_test'] == 510
    assert row['mechanism_train'] == 120 and row['mechanism_checkpoints'] == 120
    assert row['budget_train'] == 210 and row['budget_schedules'] == 30
    assert row['budget_design'] == 'FROZEN_POOL_RESAMPLE_V1'
    assert row['budget_test_accessed'] is False
    assert not row['compute_apps'], 'GPU_COMPUTE_APP_ACTIVE_STOP'
    assert int(row['gpu'].split(',')[0]) > 4000, 'INSUFFICIENT_GPU_MEMORY'
    assert row['free_bytes'] > 3 * 2**30, 'INSUFFICIENT_DISK'
    assert not row['task_exists'], 'REMOTE_TASK_EXISTS_DO_NOT_OVERWRITE'
    return row


def launch(client):
    audit_row = audit(client)
    write_freeze()
    sftp = client.open_sftp()
    try:
        for folder in ('', 'logs', 'training', 'smoke', 'schedules', 'references', 'reports'):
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
        _, log_out, _ = client.exec_command(f'tail -80 {REMOTE}/controller.log', timeout=15)
        state['controller_log_tail'] = log_out.read().decode('utf8', 'replace')
    print(json.dumps(dict(launched=True, audit=audit_row, state=state), indent=2))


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
        for name in ('reports/RESULTS.json', 'reports/ALL_PER_SEED_METRICS.csv',
                     'reports/FINAL_REPORT.md', 'reports/C2C_HANDOFF.md',
                     'schedules/READY.json', 'references/REFERENCE_MANIFEST.json'):
            try:
                target = local / name
                target.parent.mkdir(parents=True, exist_ok=True)
                sftp.get(REMOTE + '/' + name, str(target))
            except IOError:
                pass
    finally:
        sftp.close()
    tar_path = REMOTE + '/export_results.tar.gz'
    cmd = (f'cd {REMOTE} && tar -czf export_results.tar.gz '
           f"--exclude='final.pt' --exclude='*.npy' training reports schedules references STATUS.json")
    _, stdout, stderr = client.exec_command(cmd, timeout=300)
    code = stdout.channel.recv_exit_status()
    if code:
        raise RuntimeError('EXPORT_TAR_FAILED ' + stderr.read().decode('utf8', 'replace')[-2000:])
    local_tar = local / 'export_results.tar.gz'
    sftp = client.open_sftp()
    try:
        sftp.get(str(tar_path), str(local_tar))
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
