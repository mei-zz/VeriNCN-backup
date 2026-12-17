"""Final analysis: query-paired bootstrap, common draws across methods and seeds."""
from pathlib import Path
import json,csv
import numpy as np
H=Path(__file__).resolve().parent;OUT=H/'complete_analysis';OUT.mkdir(exist_ok=True)
ARMS=['M0','RAW_SET','COS','FULL_EVENT','COALITION','ROLE_RANDOM'];rows=[];contrasts=[];costs=[];decisions=[];replay=[]
def writecsv(name,values):
 keys=list(dict.fromkeys(k for r in values for k in r))
 with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(values)
for ds in ['chameleon','amazon_photo']:
 ranks={};lookup={};qids=None;inputhash=None
 for arm in ARMS:
  ranks[arm]=[]
  for seed in range(3):
   p=H/ds/'results'/arm/('seed%d'%seed);r=json.loads((p/'result.json').read_text());assert r['state']=='COMPLETE' and r['epochs']==100 and not r['test_opened'];assert len(r['history'])==100
   if inputhash is None:inputhash=r['input_hashes']
   assert r['input_hashes']==inputhash
   with np.load(p/'validation_epoch100.npz') as z:ps=z['positive'];ns=z['negative'];qp=z['query_pairs']
   if qids is None:qids=qp.copy()
   assert np.array_equal(qp,qids) and ns.shape==(len(ps),20)
   rank=1+.5*((ns>=ps[:,None]).sum(1)+(ns>ps[:,None]).sum(1));rr=1/rank;assert abs(rr.mean()-r['metrics']['mrr'])<1e-12;ranks[arm].append(rr)
   row=dict(dataset=ds,arm=arm,seed=seed,queries=len(ps),**r['metrics']);rows.append(row);lookup[arm,seed]=r
   costs.append(dict(dataset=ds,arm=arm,seed=seed,seconds=r['seconds'],peak_gpu_mib=r['peak_gpu_mib'],gpu=r['software']['gpu'],torch=r['software']['torch']))
 for seed in range(3):
  assert len(set(lookup[a,seed]['initial_host'] for a in ARMS))==1
  assert len(set(lookup[a,seed]['negative_hash'] for a in ARMS))==1
 arr={a:np.array(v) for a,v in ranks.items()};refs=[a for a in ARMS if a!='COALITION'];diffs=np.array([(arr['COALITION']-arr[a]).mean(0) for a in refs]);boot=[];rng=np.random.RandomState(20261057)
 for lo in range(0,2000,32):
  ix=rng.randint(len(qids),size=(min(32,2000-lo),len(qids)));boot.append(diffs[:,ix].mean(2))
 boot=np.concatenate(boot,axis=1);passes=[]
 for i,ref in enumerate(refs):
  sd=(arr['COALITION']-arr[ref]).mean(1);mean=float(sd.mean());ci=np.percentile(boot[i],[2.5,97.5]);refmean=float(arr[ref].mean());row=dict(dataset=ds,reference=ref,metric='mrr',mean_difference=mean,relative_difference=mean/refmean if refmean else None,seed0=float(sd[0]),seed1=float(sd[1]),seed2=float(sd[2]),wins=int((sd>0).sum()),ci95_low=float(ci[0]),ci95_high=float(ci[1]),queries=len(qids),bootstrap_unit='query; same query indices across all models and3seed predictions',resamples=2000)
  contrasts.append(row)
  if ref!='M0':passes.append(mean>=.005 and (sd>0).sum()>=2)
 decisions.append(dict(dataset=ds,all_four_controls_pass=bool(all(passes))))
means=[]
for ds in ['chameleon','amazon_photo']:
 for arm in ARMS:
  rr=[r for r in rows if r['dataset']==ds and r['arm']==arm];m=dict(dataset=ds,arm=arm)
  for k in ['mrr','hits1','hits10','ap','auc','ce']:
   v=[r[k] for r in rr];m[k+'_mean']=float(np.mean(v));m[k+'_sd']=float(np.std(v,ddof=1))
  means.append(m)
decision='GO' if all(r['all_four_controls_pass'] for r in decisions) else 'LIMITED GO' if any(r['all_four_controls_pass'] for r in decisions) else 'NO-GO'
writecsv('ALL36_PER_SEED.csv',rows);writecsv('MEAN_SD.csv',means);writecsv('PAIRED_MRR_QUERY_BOOTSTRAP.csv',contrasts);writecsv('COST_PER_SEED.csv',costs)
record=dict(state='COMPLETE',fits=36,decision=decision,per_dataset=decisions,primary='fixed_epoch100_validation_mrr',practical_absolute_mrr_target=.005,query_bootstrap_repeats=2000,query_count_not_multiplied_by_seed_count=True,ci_scope='conditional on this graph, designated split and these3trained seeds, not independent graph replication',test_opened=False,automatic_new_training=False)
(OUT/'DECISION.json').write_text(json.dumps(record,indent=2));(H/'GLOBAL_COMPLETE57.json').write_text(json.dumps(record,indent=2))
note=['# Fixed COALITION/J final validation',json.dumps(record,indent=2),'','All36 result/checkpoint paths: DATASET/results/ARM/seedN. Definitions, new-data split approval and fixed training protocol: PROTOCOL.md. All adverse seeds retained. See MEAN_SD.csv and PAIRED_MRR_QUERY_BOOTSTRAP.csv for complete effects and uncertainty. No test scoring. GO is empirical validation, not evidence of literature novelty; LIMITED GO requires narrowed claims/independent confirmation. NO-GO ends this branch; no extra gates/residual/distribution modules are scheduled.','', 'Resource CSV sums model recorded walltime, not elapsed queue time or pureGPU time; preprocessing cost is separately retained in host/cache/PROPOSED_READY.json and events/READY.json at each execution host. Recovery and failure logs remain in the task root. Original feature cache paths are retained on each remote node and needed to reconstruct nonpersistent feature tensors.']
(OUT/'FINAL_REPORT.md').write_text('\n'.join(note),encoding='utf-8');print(json.dumps(record))
