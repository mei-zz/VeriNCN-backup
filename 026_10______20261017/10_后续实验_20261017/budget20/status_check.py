import json
import sys

sys.path.insert(0, 'E:/Z')
from v35a_ssh import connect

REMOTE = '/home/ubuntu/DCDLP-main/BUDGET20_20261017'
client = connect()
try:
    for command in (
        "ps -eo pid,etime,cmd | grep -E 'BUDGET20|controller.py|runner.py' | grep -v grep",
        f"ls -la {REMOTE}",
        f"cat {REMOTE}/STATUS.json 2>/dev/null",
        f"tail -60 {REMOTE}/controller.log 2>/dev/null",
        "nvidia-smi --query-gpu=memory.free,memory.used --format=csv,noheader,nounits",
        "df -h /home/ubuntu | tail -1",
    ):
        _, stdout, stderr = client.exec_command(command, timeout=30)
        print('===== ' + command + ' =====')
        print(stdout.read().decode('utf8', 'replace'))
        err = stderr.read().decode('utf8', 'replace')
        if err.strip():
            print('--- stderr ---')
            print(err)
finally:
    client.close()
