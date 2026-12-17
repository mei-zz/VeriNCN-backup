import sys, os, time
import paramiko
from ssh_exec import load_env

def put(s, local, remote):
    total=os.path.getsize(local); t0=time.time(); sent=0
    with open(local,'rb') as f, s.open(remote,'wb') as g:
        while True:
            b=f.read(4<<20)
            if not b: break
            g.write(b); sent+=len(b)
            if sent % (32<<20) < (4<<20):
                el=time.time()-t0; print(f'{sent/2**20:.1f}/{total/2**20:.1f} MiB {sent/2**20/max(el,1e-6):.2f} MiB/s',flush=True)
    print('DONE',remote,total,flush=True)

def main():
    env=load_env(); c=paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(env['ip'],username=env['user'],password=env['psw'],timeout=20)
    s=c.open_sftp()
    for local,remote in zip(sys.argv[1::2],sys.argv[2::2]): put(s,local,remote)
    s.close(); c.close()
if __name__=='__main__': main()
