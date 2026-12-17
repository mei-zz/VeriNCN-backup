import sys,json
from pathlib import Path
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
A=Path('E:/Z/后续实验结果_20261018/28_SOC_EXTERNAL_LONG100_20261020');R='/home/ubuntu/DCDLP-main/SOC_EXTERNAL_LONG100_20261020'
c=connect();assert c.get_transport().getpeername()[0]=='10.16.126.245'
try:
 source='''import pathlib,json
r=pathlib.Path('REMOTE');records=[];diagnostics=[]
for p in sorted((r/'results').glob('*/*/*/result.json')):
 d=json.loads(p.read_text());assert d['state']=='COMPLETE' and d['epochs']==100 and not d['test_opened'];records.append(dict(path=str(p.relative_to(r)),result=d))
 for q in p.parent.glob('diagnostics_epoch*.json'):diagnostics.append(dict(dataset=d['dataset'],arm=d['arm'],seed=d['seed'],epoch=int(q.stem.replace('diagnostics_epoch','')),values=json.loads(q.read_text())))
assert len(records)==36
print(json.dumps(dict(records=records,diagnostics=diagnostics,files=[dict(path=str(p.relative_to(r)),size=p.stat().st_size) for p in r.rglob('*') if p.is_file()])))
'''.replace('REMOTE',R)
 i,o,e=c.exec_command('/home/ubuntu/anaconda3/envs/mei_env/bin/python -',timeout=60);i.write(source);i.channel.shutdown_write();out=o.read().decode();err=e.read().decode();assert o.channel.recv_exit_status()==0,err
 d=json.loads(out);(A/'reports/ALL_RESULTS_AND_DIAGNOSTICS.json').write_text(json.dumps(d,indent=2),encoding='utf-8')
 print(json.dumps(dict(records=len(d['records']),diagnostics=len(d['diagnostics']),files=len(d['files']),total_bytes=sum(x['size'] for x in d['files']))))
finally:c.close()
