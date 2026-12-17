import sys, os
import paramiko

def load_env(path=r"E:/Z/PAPER_INNOVATION_SNAPSHOT-3/.env"):
    d={}
    with open(path) as f:
        for line in f:
            line=line.strip()
            if not line or line.startswith('#') or '=' not in line: continue
            k,v=line.split('=',1); d[k.strip()]=v.strip()
    return d

def main():
    env=load_env()
    host=env['ip']; user=env['user']; pwd=env['psw']
    cmd=sys.argv[1] if len(sys.argv)>1 else 'hostname; nvidia-smi'
    timeout=int(sys.argv[2]) if len(sys.argv)>2 else 120
    c=paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(host, username=user, password=pwd, timeout=20, banner_timeout=20, auth_timeout=20)
    stdin,stdout,stderr=c.exec_command(cmd, timeout=timeout, get_pty=False)
    out=stdout.read().decode('utf-8','replace'); err=stderr.read().decode('utf-8','replace')
    print(out, end='')
    if err.strip(): print('[stderr]', err, file=sys.stderr)
    rc=stdout.channel.recv_exit_status()
    c.close(); sys.exit(rc)

if __name__=='__main__': main()
