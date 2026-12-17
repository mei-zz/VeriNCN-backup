import json,hashlib
from pathlib import Path
import numpy as np
A=Path('E:/Z/后续实验结果_20261018/28_SOC_EXTERNAL_LONG100_20261020');O=A/'analysis'
bundle=json.loads((A/'reports/ALL_RESULTS_AND_DIAGNOSTICS.json').read_text());missing=[];mismatch=[];checked=0
suffix=('.json','.csv','.npz','.pt.gz','.log','.py','.md')
for f in bundle['files']:
 if not f['path'].endswith(suffix):continue
 p=A/f['path']
 if not p.is_file():missing.append(f['path'])
 elif p.stat().st_size!=f['size']:mismatch.append(dict(path=f['path'],local=p.stat().st_size,remote=f['size']))
 else:checked+=1
assert not missing and not mismatch,(len(missing),mismatch[:3],missing[:3])
rank_checks=[]
for x in bundle['records']:
 r=x['result'];p=(A/x['path']).parent/'validation_epoch100.npz'
 with np.load(p) as z:ps=z['positive'];ns=z['negative']
 target=r['validation']['100'];test={}
 if r['dataset']=='collab':
  assert ps.shape==(60084,) and ns.shape==(100000,)
  order=np.sort(ns);rank=1+.5*((len(ns)-np.searchsorted(order,ps,'left'))+(len(ns)-np.searchsorted(order,ps,'right')))
  test['global_pool_mrr']=float((1/rank).mean())
  for k in [10,20,50,100]:test['hits%d'%k]=float((ps>np.partition(ns,-k)[-k]).mean())
 else:
  assert ns.shape==(len(ps),20)
  rank=1+.5*((ns>=ps[:,None]).sum(1)+(ns>ps[:,None]).sum(1));test['mrr']=float((1/rank).mean())
  for k in [10,20]:test['hits%d'%k]=float((rank<=k).mean())
 score=np.r_[ps,ns.ravel()].astype(np.float64);labels=np.r_[np.ones(len(ps)),np.zeros(ns.size)];test['ce']=float((np.logaddexp(0,score)-labels*score).mean())
 err=max(abs(test[m]-target[m]) for m in test);assert err<1e-10,(r['dataset'],r['arm'],r['seed'],err)
 rank_checks.append(dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'],max_recomputed_error=err))
lock=json.loads((A/'SOURCE_FREEZE.json').read_text())
for name,h in lock['files'].items():assert hashlib.sha256((A/name).read_bytes()).hexdigest()==h,name
result=dict(state='PASS',remote_manifest_files=len(bundle['files']),downloaded_manifest_files_checked=checked,missing=[],size_mismatches=[],completed_result_json=len(list((A/'results').glob('*/*/*/result.json'))),model_checkpoints=len(list((A/'results').glob('*/*/*/*.pt.gz'))),validation_score_files=len(list((A/'results').glob('*/*/*/validation_epoch*.npz'))),soc_probe_files=len(list((A/'results').glob('*/*/*/soc_probe_epoch*.npz'))),final_score_checks=rank_checks,source_freeze_matches=True,test_opened=False,new_model_inference=False)
assert result['completed_result_json']==36 and result['model_checkpoints']==144 and result['validation_score_files']==396 and result['soc_probe_files']==132
(O/'FILE_RETRIEVAL_CHECK.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='final_score_checks'}))
