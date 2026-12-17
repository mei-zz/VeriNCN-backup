import json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import paramiko
from ssh_exec import load_env
BASE='/home/ubuntu2/DCDLP_RESP/L3_RESP_SET_COLLAB100_20261021/results'
env=load_env(); c=paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(env['ip'],username=env['user'],password=env['psw'],timeout=20)
s=c.open_sftp()
def read(path):
    try:
        with s.open(path,'rb') as f:return json.loads(f.read())
    except IOError:return None
for arm in ['M0','RESP_SET','RAW_SET','MIX_SET','MIX_RAND','RG_SET','RG_RAND']:
    for seed in range(3):
        p=read(f'{BASE}/{arm}/seed{seed}/progress.json');r=read(f'{BASE}/{arm}/seed{seed}/result.json')
        if not p and not r:continue
        d=r or p;v=d.get('validation',{})
        last=max(v,key=lambda x:int(x)) if v else None
        print(arm,seed,'state',d.get('state'),'epoch',d.get('epoch'),'last_eval',last,v.get(last) if last else None)
s.close();c.close()
