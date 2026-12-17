import sys, os
import paramiko
from ssh_exec import load_env
def main():
    env=load_env(); host=env['ip']; user=env['user']; pwd=env['psw']
    local=sys.argv[1]; remote=sys.argv[2]
    c=paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(host, username=user, password=pwd, timeout=20, banner_timeout=20, auth_timeout=20)
    s=c.open_sftp()
    s.put(local, remote, confirm=True)
    print('uploaded', local, '->', remote, os.path.getsize(local))
    s.close(); c.close()
if __name__=='__main__': main()
