import json
import sys
import time
from pathlib import Path

sys.path.insert(0, 'E:/Z')
from v35a_ssh import connect

HERE = Path(__file__).resolve().parent
ROOT = '/home/ubuntu/DCDLP-main'
TASK = 'BUDGET20_PREFLIGHT_20261017'
REMOTE = ROOT + '/' + TASK
PY = '/home/ubuntu/anaconda3/envs/mei_env/bin/python'

client = connect()
try:
    stdin, stdout, stderr = client.exec_command(
        "nvidia-smi --query-gpu=memory.free,memory.total --format=csv,noheader,nounits; "
        "nvidia-smi --query-compute-apps=pid,process_name --format=csv,noheader; "
        "df -h /home/ubuntu | tail -1", timeout=30)
    print(stdout.read().decode('utf8', 'replace'))
    print(stderr.read().decode('utf8', 'replace'))
    sftp = client.open_sftp()
    try:
        try:
            sftp.stat(REMOTE)
        except IOError:
            sftp.mkdir(REMOTE)
        sftp.put(str(HERE / 'budget20_common.py'), REMOTE + '/budget20_common.py')
        sftp.put(str(HERE / 'preflight.py'), REMOTE + '/preflight.py')
    finally:
        sftp.close()
    command = (
        f'cd {ROOT} && OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 '
        f'NUMBA_NUM_THREADS=8 {PY} -u {TASK}/preflight.py '
        f'> {TASK}/preflight.log 2>&1'
    )
    _, stdout, stderr = client.exec_command(command, timeout=900)
    code = stdout.channel.recv_exit_status()
    print('EXIT', code)
    if code:
        _, log, _ = client.exec_command(f'tail -100 {ROOT}/{TASK}/preflight.log', timeout=30)
        print(log.read().decode('utf8', 'replace'))
    else:
        _, log, _ = client.exec_command(f'tail -20 {ROOT}/{TASK}/preflight.log', timeout=30)
        print(log.read().decode('utf8', 'replace'))
finally:
    client.close()
