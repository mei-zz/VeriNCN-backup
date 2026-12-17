import sys,json
from pathlib import Path
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
A=Path('E:/Z/后续实验结果_20261018/29_SOC_ATTRIBUTION100_20261020');c=connect();assert c.get_transport().getpeername()[0]=='10.16.126.245'
try:
 source='''import pathlib,json,datetime,hashlib
r=pathlib.Path('/home/ubuntu/DCDLP-main');t=r/'SOC_ATTRIBUTION100_20261020'
assert r.name=='DCDLP-main' and (r/'src/dcdlp').is_dir()
lock=json.loads((t/'SOURCE_FREEZE.json').read_text());assert all(hashlib.sha256((r/p).read_bytes()).hexdigest()==v for p,v in lock['parent_hashes'].items())
records=[];diag=[]
for p in sorted((t/'results').glob('*/*/*/result.json')):
 d=json.loads(p.read_text());assert d['state']=='COMPLETE' and d['epochs']==100 and not d['test_opened'];records.append(dict(path=str(p.relative_to(t)),result=d))
 q=p.parent/'diagnostics_epoch100.json'
 if q.is_file():diag.append(dict(dataset=d['dataset'],arm=d['arm'],seed=d['seed'],values=json.loads(q.read_text())))
progress={str(p.relative_to(t)):json.loads(p.read_text()) for p in t.glob('results/*/*/*/progress.json')}
print(json.dumps(dict(snapshot_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status=json.loads((t/'STATUS.json').read_text()),records=records,diagnostics100=diag,progress=progress)))
'''
 i,o,e=c.exec_command('/home/ubuntu/anaconda3/envs/mei_env/bin/python -',timeout=60);i.write(source);i.channel.shutdown_write();out=o.read().decode();err=e.read().decode();assert o.channel.recv_exit_status()==0,err
 d=json.loads(out);tag=d['snapshot_utc'][:19].replace(':','').replace('-','').replace('T','_')+'_UTC';folder=A/'interim'/tag;folder.mkdir(parents=True,exist_ok=True)
 (folder/'SNAPSHOT.json').write_text(json.dumps(d,indent=2),encoding='utf-8');(A/'interim/LATEST.json').write_text(json.dumps(dict(folder=str(folder),snapshot_utc=d['snapshot_utc']),indent=2),encoding='utf-8')
 print(json.dumps(dict(folder=str(folder),snapshot_utc=d['snapshot_utc'],status=d['status'],completed=len(d['records']))))
finally:c.close()
