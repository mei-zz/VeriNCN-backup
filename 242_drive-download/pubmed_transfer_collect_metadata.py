import json,sys
from pathlib import Path
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
A=Path('E:/Z/后续实验结果_20261018/32_L3_WITNESS_PUBMED_TRANSFER_20261020');c=connect();assert c.get_transport().getpeername()[0]=='10.16.126.245'
try:
 source='''import pathlib,json,numpy as np,datetime
r=pathlib.Path('/home/ubuntu/DCDLP-main');t=r/'L3_WITNESS_PUBMED_TRANSFER_20261020';status=json.loads((t/'STATUS.json').read_text());assert status['state']=='COMPLETE' and status['completed']==6
refs=json.loads((t/'reports/REFERENCE_RESULTS.json').read_text())['records'];new=[];diagnostics=[];classloss=[]
for p in sorted((t/'confirm/pubmed').glob('*/*/result.json')):
 d=json.loads(p.read_text());assert d['state']=='COMPLETE' and d['epochs']==100 and not d['test_opened'];new.append(dict(path=str(p.relative_to(t)),record=d))
 for q in p.parent.glob('diagnostics_epoch*.json'):diagnostics.append(dict(arm=d['arm'],seed=d['seed'],epoch=int(q.stem.replace('diagnostics_epoch','')),values=json.loads(q.read_text())))
for item in new+refs:
 d=item['record'];p=(t/item['path']).parent if item in new else pathlib.Path(item['path']).parent
 with np.load(p/'validation_epoch100.npz') as z:ps=z['positive'].astype(np.float64);ns=z['negative'].astype(np.float64)
 cp=float(np.logaddexp(0,-ps).mean());cn=float(np.logaddexp(0,ns).mean());frac=len(ps)/(len(ps)+ns.size);classloss.append(dict(arm=d['arm'],seed=d['seed'],positive_ce=cp,negative_ce=cn,aggregate_ce=frac*cp+(1-frac)*cn,positive_logit_mean=float(ps.mean()),negative_logit_mean=float(ns.mean())))
print(json.dumps(dict(status=status,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),new=new,references=refs,diagnostics=diagnostics,class_ce=classloss,files=[dict(path=str(p.relative_to(t)),size=p.stat().st_size) for p in t.rglob('*') if p.is_file()],test_opened=False,new_model_inference=False)))
'''
 i,o,e=c.exec_command('/home/ubuntu/anaconda3/envs/mei_env/bin/python -',timeout=60);i.write(source);i.channel.shutdown_write();out=o.read().decode();err=e.read().decode();assert o.channel.recv_exit_status()==0,err
 d=json.loads(out);(A/'reports').mkdir(exist_ok=True);(A/'reports/ALL_RESULTS_AND_REFERENCES.json').write_text(json.dumps(d,indent=2),encoding='utf-8')
 rr=[r['record'] for r in d['new']]+[r['record'] for r in d['references']];import statistics
 print(json.dumps(dict(status=d['status'],summary=[dict(arm=arm,**{m:statistics.mean(r['validation']['100'][m] for r in rr if r['arm']==arm) for m in ['mrr','hits10','ce','auc','ap']}) for arm in ['WITNESS','FOUR_LME','NO_SOC','CAPACITY','SOC','NCNC','BUDDY']],total_bytes=sum(f['size'] for f in d['files']))))
finally:c.close()
