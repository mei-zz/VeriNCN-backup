"""Local-only credential-silent SSH bridge using the authorized project helper."""
import sys,json
from pathlib import Path
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
TASK=Path(__file__).resolve().parent
REMOTE='/home/ubuntu/DCDLP-main/PAPER_FAST_TRACK_20261016'

def mkdir(s,path):
    parts=path.strip('/').split('/');current=''
    for part in parts:
        current+='/'+part
        try:s.stat(current)
        except IOError:s.mkdir(current)

if __name__=='__main__':
    c=connect();s=c.open_sftp()
    try:
        if sys.argv[1]=='upload':
            count=0
            for p in TASK.rglob('*'):
                if not p.is_file() or any(q in ('runtime','__pycache__','.git','common_inputs') for q in p.relative_to(TASK).parts):continue
                if p.name=='ssh_io.py':continue
                dest=REMOTE+'/'+p.relative_to(TASK).as_posix();mkdir(s,dest.rsplit('/',1)[0]);s.put(str(p),dest);count+=1
            print(json.dumps({'uploaded':count}))
        elif sys.argv[1]=='exec':
            p=Path(sys.argv[2]);cmd=p.read_text(encoding='utf-8-sig') if p.is_file() else sys.argv[2]
            i,o,e=c.exec_command(cmd,timeout=900)
            print(o.read().decode('utf8','replace'));print(e.read().decode('utf8','replace'));print('EXIT',o.channel.recv_exit_status())
        elif sys.argv[1]=='get':
            name=sys.argv[2];dest=TASK/name;dest.parent.mkdir(parents=True,exist_ok=True);s.get(REMOTE+'/'+name,str(dest));print('FETCHED',name)
    finally:s.close();c.close()
