import json,hashlib
from pathlib import Path
import numpy as np
A=Path('E:/Z/后续实验结果_20261018/32_L3_WITNESS_PUBMED_TRANSFER_20261020');d=json.loads((A/'reports/ALL_RESULTS_AND_REFERENCES.json').read_text());missing=[];bad=[];checked=0
for r in d['files']:
 if not r['path'].endswith(('.json','.csv','.npz','.pt.gz','.log','.py','.md')):continue
 p=A/r['path']
 if not p.is_file():missing.append(r['path'])
 elif p.stat().st_size!=r['size']:bad.append(r['path'])
 else:checked+=1
assert not missing and not bad,(missing,bad)
lock=json.loads((A/'SOURCE_FREEZE.json').read_text())
for name,h in lock['files'].items():assert hashlib.sha256((A/name).read_bytes()).hexdigest()==h,name
replay=[]
for item in d['new']:
 r=item['record'];p=(A/item['path']).parent/'validation_epoch100.npz'
 with np.load(p) as z:ps=z['positive'];ns=z['negative']
 assert ps.shape==(2216,) and ns.shape==(2216,20);rank=1+.5*((ns>=ps[:,None]).sum(1)+(ns>ps[:,None]).sum(1));scores=np.r_[ps,ns.ravel()].astype(np.float64);labels=np.r_[np.ones(len(ps)),np.zeros(ns.size)]
 m=dict(mrr=float((1/rank).mean()),hits10=float((rank<=10).mean()),hits20=float((rank<=20).mean()),ce=float((np.logaddexp(0,scores)-labels*scores).mean()));err=max(abs(v-r['validation']['100'][k]) for k,v in m.items());assert err<1e-10;replay.append(dict(arm=r['arm'],seed=r['seed'],max_metric_error=err))
out=dict(state='PASS',new_runs=6,epochs=100,files_checked=checked,missing=[],size_mismatch=[],checkpoint_count=len(list(A.glob('confirm/pubmed/*/*/*.pt.gz'))),score_count=len(list(A.glob('confirm/pubmed/*/*/validation_epoch*.npz'))),probe_count=len(list(A.glob('confirm/pubmed/*/*/branch_probe_epoch*.npz'))),source_freeze_match=True,rank_ce_replay=replay,test_opened=False,new_model_inference=False)
assert out['checkpoint_count']==24 and out['score_count']==out['probe_count']==66
(A/'analysis/FILE_RETRIEVAL_CHECK.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='rank_ce_replay'}))
