import json
import sys
import time
from pathlib import Path

sys.path.insert(0, 'E:/Z')
from v35a_ssh import connect
import server as srv

client = connect()
try:
    audit = srv.remote_python(client, '''import json,pathlib,shutil,subprocess
r=pathlib.Path('/home/ubuntu/DCDLP-main')
p=r/'BUDGET20_20261017'
gpu=subprocess.check_output(['nvidia-smi','--query-gpu=memory.free,memory.total','--format=csv,noheader,nounits'],text=True).strip()
apps=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name','--format=csv,noheader'],text=True).strip()
print(json.dumps(dict(task_exists=p.exists(),completed=len(list((p/'training').glob('*/*/*/result.json'))),
                      gpu=gpu,compute_apps=apps,free_bytes=shutil.disk_usage(r).free,
                      status=json.loads((p/'STATUS.json').read_text()) if (p/'STATUS.json').exists() else None)))
''')
    print('AUDIT', json.dumps({k: audit[k] for k in ('task_exists', 'completed', 'gpu', 'compute_apps', 'free_bytes')}))
    assert audit['task_exists'], 'TASK_MISSING'
    assert audit['completed'] >= 50, 'UNEXPECTED_COMPLETED_COUNT'
    assert not audit['compute_apps'], 'GPU_BUSY'
    assert int(audit['gpu'].split(',')[0]) > 4000, 'INSUFFICIENT_GPU'
    assert audit['free_bytes'] > 2 * 2**30, 'INSUFFICIENT_DISK'
    freeze = srv.write_freeze()
    sftp = client.open_sftp()
    try:
        for name in srv.UPLOAD:
            sftp.put(str(srv.HERE / name), srv.REMOTE + '/' + name)
    finally:
        sftp.close()
    cmd = (
        f'cd {srv.ROOT} && OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 '
        f'NUMBA_NUM_THREADS=8 nohup {srv.PY} -u {srv.TASK}/controller.py > {srv.TASK}/controller.log 2>&1 < /dev/null &'
    )
    _, stdout, stderr = client.exec_command(cmd, timeout=15)
    assert stdout.channel.recv_exit_status() == 0
    state = None
    for _ in range(12):
        time.sleep(5)
        try:
            state = srv.remote_python(client, f'''import json,pathlib
p=pathlib.Path('{srv.REMOTE}/STATUS.json')
print(json.dumps(json.loads(p.read_text()) if p.exists() else dict(state='STARTING')))''')
        except Exception as error:
            state = dict(state='STATUS_READ_ERROR', error=str(error))
        if state.get('state') in ('PREPARING', 'RUNNING', 'COMPLETE', 'FAILED'):
            break
    if state.get('state') == 'FAILED':
        _, log_out, _ = client.exec_command(f'tail -80 {srv.REMOTE}/controller.log', timeout=15)
        state['controller_log_tail'] = log_out.read().decode('utf8', 'replace')
    print(json.dumps(dict(resumed=True, freeze=freeze['files'], state=state), indent=2))
finally:
    client.close()
