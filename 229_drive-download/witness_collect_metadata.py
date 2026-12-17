import json,sys
from pathlib import Path
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
A=Path('E:/Z/后续实验结果_20261018/30_L3_WITNESS_CONTRAST_20261020');c=connect();assert c.get_transport().getpeername()[0]=='10.16.126.245'
try:
 source='''import pathlib,json,datetime
r=pathlib.Path('/home/ubuntu/DCDLP-main');t=r/'L3_WITNESS_CONTRAST_20261020';d=dict(snapshot_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status=json.loads((t/'STATUS.json').read_text()),records=[],references=[],diagnostics=[])
assert d['status']['state']=='COMPLETE'
for phase in ['screen','confirm']:
 for p in sorted((t/phase).glob('*/*/*/result.json')):
  v=json.loads(p.read_text());assert v['state']=='COMPLETE' and not v['test_opened'];d['records'].append(dict(path=str(p.relative_to(t)),record=v))
  for q in p.parent.glob('diagnostics_epoch*.json'):d['diagnostics'].append(dict(phase=phase,dataset=v['dataset'],arm=v['arm'],seed=v['seed'],epoch=int(q.stem.replace('diagnostics_epoch','')),values=json.loads(q.read_text())))
for ds in ['cora','citeseer']:
 for arm in ['NO_SOC','CAPACITY','SHUFFLED_AXES','FOUR_MOMENT_MLP','VARIANCE_MAG']:
  for seed in range(3):
   p=r/'SOC_ATTRIBUTION100_20261020/results'/ds/arm/('seed%d'%seed)/'result.json';d['references'].append(dict(task='SOC_ATTRIBUTION100_20261020',path=str(p.relative_to(r)),record=json.loads(p.read_text())))
 for arm in ['SOC','NCNC','BUDDY']:
  for seed in range(3):
   p=r/'SOC_EXTERNAL_LONG100_20261020/results'/ds/arm/('seed%d'%seed)/'result.json';d['references'].append(dict(task='SOC_EXTERNAL_LONG100_20261020',path=str(p.relative_to(r)),record=json.loads(p.read_text())))
d['files']=[dict(path=str(p.relative_to(t)),size=p.stat().st_size) for p in t.rglob('*') if p.is_file()]
print(json.dumps(d))
'''
 i,o,e=c.exec_command('/home/ubuntu/anaconda3/envs/mei_env/bin/python -',timeout=60);i.write(source);i.channel.shutdown_write();out=o.read().decode();err=e.read().decode();assert o.channel.recv_exit_status()==0,err
 d=json.loads(out);(A/'reports').mkdir(exist_ok=True);(A/'reports/ALL_RESULTS_AND_REFERENCES.json').write_text(json.dumps(d,indent=2),encoding='utf-8');print(json.dumps(dict(status=d['status'],new_record_files=len(d['records']),reference_records=len(d['references']),diagnostics=len(d['diagnostics']),total_bytes=sum(r['size'] for r in d['files']))))
finally:c.close()
