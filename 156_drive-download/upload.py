import sys, os, paramiko, time
ENV=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'.env')
cfg={}
for line in open(ENV,encoding='utf-8'):
    if '=' in line and not line.strip().startswith('#'):
        k,v=line.strip().split('=',1);cfg[k.strip()]=v.strip()
c=paramiko.SSHClient();c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(cfg['ip'],username=cfg['user'],password=cfg['psw'],timeout=30,banner_timeout=30,auth_timeout=30)
s=c.open_sftp();local,remote=sys.argv[1],sys.argv[2]
size=os.path.getsize(local);t=time.time();sent=0
with open(local,'rb') as src, s.open(remote,'wb') as dst:
    while True:
        b=src.read(8*1024*1024)
        if not b: break
        dst.write(b);sent+=len(b)
        print('%.1f%% %d/%d'%(100*sent/size,sent,size),flush=True)
s.close();c.close();print('DONE',remote,'%.1fs'%(time.time()-t))
