import json,hashlib
from pathlib import Path
import numpy as np
A=Path('E:/Z/后续实验结果_20261018/30_L3_WITNESS_CONTRAST_20261020');d=json.loads((A/'reports/ALL_RESULTS_AND_REFERENCES.json').read_text());checked=0;missing=[];mismatch=[]
for r in d['files']:
 if not r['path'].endswith(('.json','.csv','.npz','.pt.gz','.log','.py','.md')):continue
 p=A/r['path']
 if not p.exists():missing.append(r['path'])
 elif p.stat().st_size!=r['size']:mismatch.append(r['path'])
 else:checked+=1
assert not missing and not mismatch,(missing[:4],mismatch[:4])
lock=json.loads((A/'SOURCE_FREEZE.json').read_text())
for name,h in lock['files'].items():assert hashlib.sha256((A/name).read_bytes()).hexdigest()==h,name
replays=[]
for r in d['records']:
 if r['record']['phase']!='confirm':continue
 rr=r['record'];p=(A/r['path']).parent/'validation_epoch100.npz'
 with np.load(p) as z:ps=z['positive'];ns=z['negative']
 assert ns.shape==(len(ps),20);ranks=1+.5*((ns>=ps[:,None]).sum(1)+(ns>ps[:,None]).sum(1));m=dict(mrr=float((1/ranks).mean()),hits10=float((ranks<=10).mean()),hits20=float((ranks<=20).mean()));score=np.r_[ps,ns.ravel()].astype(np.float64);lab=np.r_[np.ones(len(ps)),np.zeros(ns.size)];m['ce']=float((np.logaddexp(0,score)-lab*score).mean())
 err=max(abs(v-rr['validation']['100'][k]) for k,v in m.items());assert err<1e-10
 replays.append(dict(dataset=rr['dataset'],arm=rr['arm'],seed=rr['seed'],max_error=err))
out=dict(state='PASS',files_checked=checked,missing=[],size_mismatches=[],source_freeze_matches=True,distinct_trajectories=24,screen_records=len(list((A/'screen').glob('*/*/*/result.json'))),continued_records=len(list((A/'confirm').glob('*/*/*/result.json'))),checkpoints=len(list(A.glob('screen/*/*/*/*.pt.gz')))+len(list(A.glob('confirm/*/*/*/*.pt.gz'))),validation_score_files=len(list(A.glob('screen/*/*/*/validation_epoch*.npz')))+len(list(A.glob('confirm/*/*/*/validation_epoch*.npz'))),replay_final_scores=replays,test_opened=False,new_model_inference=False)
assert out['screen_records']==out['continued_records']==24 and out['checkpoints']==120 and out['validation_score_files']==336
(A/'analysis/FILE_RETRIEVAL_CHECK.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='replay_final_scores'}))
