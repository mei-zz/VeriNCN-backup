"""LAN cache transfer and helper launch, without routing large arrays via desktop."""
import os,sys,time,json,shlex,subprocess,concurrent.futures,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE/'relay_runtime'))
import paramiko
def write(p,j):
    t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(j,indent=2));os.replace(t,p)
def push(peer):
    started=time.time();suffix=peer['host'].split('.')[-1];assert suffix in ['66','78'];base=peer['root'];c=paramiko.SSHClient();c.set_missing_host_key_policy(paramiko.AutoAddPolicy());c.connect(peer['host'],username=peer['user'],password=peer['password'],timeout=20,auth_timeout=20,look_for_keys=False,allow_agent=False);s=c.open_sftp()
    def mkdir(path):
        try:s.stat(path)
        except IOError:mkdir(str(Path(path).parent));s.mkdir(path)
    try:
        names=['datasets/hgb_pubmed/PROTOCOL_RELEASE.json','datasets/hgb_pubmed/VISIBLE_TYPED.npz']
        names+=['datasets/hgb_pubmed/host/cache/'+v for v in ['keys.npy','raw.npy','offsets.npy','tokens.npy','weights.npy','ptr.npy','ix.npy','PROPOSED_READY.json','x.npy','train.npy','valid_pos.npy','valid_neg.npy']+['norm_seed%d.json'%i for i in range(3)]+['negative_seed%d.npy'%i for i in range(3)]]
        total=0
        for rel in names:
            source=HERE/rel;dest=base+'/'+rel;mkdir(str(Path(dest).parent))
            try:same=s.stat(dest).st_size==source.stat().st_size
            except IOError:same=False
            if not same:s.put(str(source),dest+'.server_copy_partial');s.posix_rename(dest+'.server_copy_partial',dest)
            total+=source.stat().st_size;write(HERE/('CACHE_PUSH_'+suffix+'.json'),dict(state='COPYING',last_file=rel,bytes_accounted=total,seconds=time.time()-started))
        for name in ['runner64.py','relay64.py']:s.put(str(HERE/name),base+'/'+name)
        code=(HERE/'controller64.py').read_text().replace('LOCAL_QUEUE.json','HELPER_QUEUE.json').replace('STATUS64.json','HELPER_STATUS64.json').replace('CONTROLLER_ERROR.json','HELPER_CONTROLLER_ERROR.json')
        with s.open(base+'/helper_controller64.py','w') as f:f.write(code)
        queue=dict(max_workers=1,jobs=[dict(dataset='hgb_pubmed',arm=j['arm'],seed=j['seed'],admission_mib=7000 if suffix=='66' else 6500) for j in peer['jobs']])
        with s.open(base+'/HELPER_QUEUE.json','w') as f:f.write(json.dumps(queue))
        payload="from pathlib import Path;import subprocess,sys,json;P=Path("+repr(base)+");f=(P/'helper_controller64.log').open('a');p=subprocess.Popen([sys.executable,str(P/'helper_controller64.py')],cwd=str(P),stdout=f,stderr=subprocess.STDOUT,start_new_session=True);print(json.dumps(dict(pid=p.pid)))"
        py='/home/'+peer['user']+'/anaconda3/envs/mei_env/bin/python';_,o,e=c.exec_command(py+' -c '+shlex.quote(payload));raw=o.read().decode();err=e.read().decode();assert o.channel.recv_exit_status()==0,err
        result=dict(state='HELPER_DETACHED',suffix=suffix,pid=json.loads(raw)['pid'],bytes=total,seconds=time.time()-started,jobs=queue['jobs']);write(HERE/('CACHE_PUSH_'+suffix+'.json'),result);return result
    finally:s.close();c.close()
def main():
    peers=json.loads((HERE/'private/relay_credentials.json').read_text())
    with concurrent.futures.ThreadPoolExecutor(2) as p:results=list(p.map(push,peers))
    with (HERE/'relay64.log').open('a') as f:proc=subprocess.Popen([sys.executable,str(HERE/'relay64.py')],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
    write(HERE/'PARALLEL_HGB_LAN_HANDOFF.json',dict(state='HELPERS_AND_RELAY_DETACHED',owners=results,relay_pid=proc.pid,forbidden_server_connections=0,desktop_not_required=True))
if __name__=='__main__':
    try:main()
    except BaseException:write(HERE/'CACHE_PUSH_ERROR.json',dict(traceback=traceback.format_exc()));raise
