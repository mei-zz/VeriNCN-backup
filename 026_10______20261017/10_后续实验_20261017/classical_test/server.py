"""Run the deterministic CN/AA/RA test pass and fetch its outputs."""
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
TASK = 'CLASSICAL_TEST_20261018'
REMOTE = ROOT + '/' + TASK
PY = '/home/ubuntu/anaconda3/envs/mei_env/bin/python'
METHODS = ['CN', 'AA', 'RA']
UPLOAD = ('classical_test_common.py', 'runner.py', 'PROTOCOL.md',
          'TEST_AUTHORIZATION_CLASSICAL_20261018.md',
          'TEST_OPEN_STARTED_CLASSICAL_20261018.json', 'SOURCE_FREEZE.json')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_marker():
    marker = dict(state='OPEN', authorized_on='2026-10-18',
                  authorization_file='TEST_AUTHORIZATION_CLASSICAL_20261018.md',
                  scope='deterministic CN/AA/RA test scoring', methods=METHODS,
                  datasets=['cora', 'pubmed', 'citeseer'], one_pass=True,
                  no_tuning=True, no_selection=True, test_reuse=True)
    (HERE / 'TEST_OPEN_STARTED_CLASSICAL_20261018.json').write_text(json.dumps(marker, indent=2), encoding='utf8')
    return marker


def write_freeze():
    files = [p for p in UPLOAD if p != 'SOURCE_FREEZE.json']
    freeze = dict(task=TASK, created_local=time.strftime('%Y-%m-%dT%H:%M:%S'),
                  files={p: sha(HERE / p) for p in files},
                  methods=METHODS, test_reuse=True, no_tuning=True,
                  authorization='TEST_AUTHORIZATION_CLASSICAL_20261018.md')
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
gpu=subprocess.check_output(['nvidia-smi','--query-gpu=memory.free,memory.total','--format=csv,noheader,nounits'],text=True).strip()
apps=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name','--format=csv,noheader'],text=True).strip()
print(json.dumps(dict(
  workspace=str(r.resolve()),
  formal_test=len(list((base/'test').glob('*/*/*/result.json'))),
  formal_test_marker=(r/'result/PAPER_THREE_INNOVATIONS_FINAL_20261017/TEST_OPEN_STARTED.json').is_file(),
  test_cache=all((base/'context_cache'/ds/'test.npz').is_file() for ds in ('cora','pubmed','citeseer')),
  test20=(r/'TEST20_20261018'/'reports'/'RESULTS.json').is_file(),
  gpu=gpu, compute_apps=apps, free_bytes=shutil.disk_usage(r).free,
  task_exists=(r/'CLASSICAL_TEST_20261018').exists(),
)))
'''
    row = remote_python(client, source)
    row['free_gib'] = row['free_bytes'] / 2**30
    assert row['formal_test'] == 510 and row['formal_test_marker'] and row['test_cache']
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
        for folder in ('', 'results', 'reports'):
            path = REMOTE + (('/' + folder) if folder else '')
            try:
                sftp.stat(path)
            except IOError:
                sftp.mkdir(path)
        for name in UPLOAD:
            sftp.put(str(HERE / name), REMOTE + '/' + name)
    finally:
        sftp.close()
    command = (
        f'cd {ROOT} && OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 '
        f'NUMBA_NUM_THREADS=8 {PY} -u {TASK}/runner.py > {TASK}/runner.log 2>&1'
    )
    _, stdout, stderr = client.exec_command(command, timeout=600)
    code = stdout.channel.recv_exit_status()
    if code:
        _, log, _ = client.exec_command(f'tail -100 {REMOTE}/runner.log', timeout=30)
        raise RuntimeError('CLASSICAL_RUN_FAILED ' + log.read().decode('utf8', 'replace'))
    local = HERE / 'server_results'
    local.mkdir(parents=True, exist_ok=True)
    sftp = client.open_sftp()
    try:
        for name in ('results/RESULTS.json', 'reports/CLASSICAL_TEST_METRICS.csv',
                     'reports/FINAL_REPORT.md', 'reports/C2C_HANDOFF.md', 'runner.log'):
            try:
                target = local / name
                target.parent.mkdir(parents=True, exist_ok=True)
                sftp.get(REMOTE + '/' + name, str(target))
            except IOError:
                pass
    finally:
        sftp.close()
    cmd = f'cd {REMOTE} && tar -czf export_classical.tar.gz results reports'
    _, stdout, stderr = client.exec_command(cmd, timeout=120)
    if stdout.channel.recv_exit_status():
        raise RuntimeError('EXPORT_TAR_FAILED')
    local_tar = local / 'export_classical.tar.gz'
    sftp = client.open_sftp()
    try:
        sftp.get(REMOTE + '/export_classical.tar.gz', str(local_tar))
    finally:
        sftp.close()
    with tarfile.open(local_tar, 'r:gz') as archive:
        archive.extractall(local)
    print(json.dumps(dict(launched=True, audit=audit_row, freeze=freeze['files'],
                          local_tar=str(local_tar), bytes=local_tar.stat().st_size), indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=('launch', 'status'))
    args = parser.parse_args()
    client = connect()
    try:
        if args.command == 'launch':
            launch(client)
        else:
            print(json.dumps(audit(client), indent=2))
    finally:
        client.close()
