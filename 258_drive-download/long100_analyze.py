import csv,json,statistics,math
from pathlib import Path
import numpy as np
A=Path('E:/Z/后续实验结果_20261018/28_SOC_EXTERNAL_LONG100_20261020');OUT=A/'analysis';OUT.mkdir(exist_ok=True)
bundle=json.loads((A/'reports/ALL_RESULTS_AND_DIAGNOSTICS.json').read_text())
records=[x['result'] for x in bundle['records']];DS=['cora','pubmed','citeseer','collab'];ARMS=['SOC','NCNC','BUDDY'];EPOCHS=[5,10,20,30,40,50,60,70,80,90,100]
def save(name,rows):
 fields=list(rows[0])+sorted(set().union(*(r.keys() for r in rows))-set(rows[0]))
 with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def metrics(ds):return ['mrr','hits10','hits20','ce','auc','ap'] if ds!='collab' else ['hits50','hits10','hits20','hits100','global_pool_mrr','ce','auc','ap']
def primary(ds):return 'hits50' if ds=='collab' else 'mrr'
def summaries(rows):
 result=[]
 for ds in DS:
  for arm in ARMS:
   rr=[r for r in rows if r['dataset']==ds and r['arm']==arm];assert len(rr)==3
   d=dict(dataset=ds,arm=arm,n=3)
   for m in metrics(ds):d[m+'_mean']=statistics.mean(r[m] for r in rr);d[m+'_sd']=statistics.stdev(r[m] for r in rr)
   result.append(d)
 return result
def paired(rows):
 result=[]
 for ds in DS:
  aa={r['seed']:r for r in rows if r['dataset']==ds and r['arm']=='SOC'}
  for arm in ['NCNC','BUDDY']:
   bb={r['seed']:r for r in rows if r['dataset']==ds and r['arm']==arm}
   for m in metrics(ds):
    d=[aa[s][m]-bb[s][m] for s in range(3)]
    result.append(dict(dataset=ds,comparison='SOC-'+arm,metric=m,mean_delta=statistics.mean(d),sd_delta=statistics.stdev(d),wins=sum(x<0 if m=='ce' else x>0 for x in d),ties=sum(x==0 for x in d),n=3,seed0_delta=d[0],seed1_delta=d[1],seed2_delta=d[2]))
 return result
assert len(records)==36
index={(r['dataset'],r['arm'],r['seed']):r for r in records};assert len(index)==36
rows=[];fixed=[];best=[];telemetry=[];resource=[]
for ds in DS:
 for arm in ARMS:
  rr=[index[ds,arm,s] for s in range(3)]
  for r in rr:
   assert r['state']=='COMPLETE' and r['epochs']==100 and not r['test_opened'] and not r['new_split']
   assert sorted(map(int,r['validation']))==EPOCHS and len(r['history'])==len(r['trace'])==100
   for ep in EPOCHS:
    mm=r['validation'][str(ep)];assert all(math.isfinite(float(v)) for v in mm.values())
    row=dict(dataset=ds,arm=arm,seed=r['seed'],epoch=ep,**mm);rows.append(row)
    if ep==100:fixed.append(row)
   be=max(EPOCHS,key=lambda ep:r['validation'][str(ep)][primary(ds)])
   assert be==r['best_validation_epoch']
   best.append(dict(dataset=ds,arm=arm,seed=r['seed'],selected_epoch=be,selection_metric=primary(ds),**r['validation'][str(be)]))
  resource.append(dict(dataset=ds,arm=arm,n=3,parameters=rr[0]['parameter_audit']['total_parameters'],wall_seconds_mean=statistics.mean(r['seconds'] for r in rr),wall_seconds_sd=statistics.stdev(r['seconds'] for r in rr),peak_gpu_mib_max=max(r['peak_gpu_mib'] for r in rr),training_epoch_seconds_mean=statistics.mean(h['seconds'] for r in rr for h in r['history']),optimizer_steps100_mean=statistics.mean(sum(h['optimizer_steps'] for h in r['history']) for r in rr)))
paired_checks=[]
for ds in DS:
 for seed in range(3):
  rr=[index[ds,arm,seed] for arm in ARMS]
  assert all(r['input_hashes']==rr[0]['input_hashes'] for r in rr)
  neg=[[t['negative_hash'] for t in r['trace']] for r in rr];assert neg[0]==neg[1]==neg[2]
  def hosthash(r):
   a=r['parameter_audit'];return a.get('initial_host_hash',a.get('initial_backbone_hash'))
  assert hosthash(rr[0])==hosthash(rr[1])
  assert rr[0]['parameter_audit']['total_parameters']-rr[1]['parameter_audit']['total_parameters']==1814
  paired_checks.append(dict(dataset=ds,seed=seed,identical_input_arrays=True,identical_training_negatives_all100=True,identical_initial_NCNC_host=True,soc_full_extra_parameters_over_NCNC=1814,soc_supplement_only_parameters=33))
fixed_summary=summaries(fixed);best_summary=summaries(best);fixed_pairs=paired(fixed);best_pairs=paired(best)
for name,rr in [('ALL_VALIDATION_PER_SEED.csv',rows),('FIXED100_PER_SEED.csv',fixed),('FIXED100_MEAN_SD.csv',fixed_summary),('FIXED100_PAIRED_CONTRASTS.csv',fixed_pairs),('BEST_VALIDATION_PER_SEED.csv',best),('BEST_VALIDATION_MEAN_SD.csv',best_summary),('BEST_VALIDATION_PAIRED_CONTRASTS.csv',best_pairs),('EFFICIENCY_SUMMARY.csv',resource)]:save(name,rr)
curves=[];changes=[]
for ds in DS:
 for arm in ARMS:
  for ep in EPOCHS:
   rr=[r for r in rows if r['dataset']==ds and r['arm']==arm and r['epoch']==ep];m=primary(ds)
   curves.append(dict(dataset=ds,arm=arm,epoch=ep,primary_metric=m,mean=statistics.mean(r[m] for r in rr),sd=statistics.stdev(r[m] for r in rr),seed0=next(r[m] for r in rr if r['seed']==0),seed1=next(r[m] for r in rr if r['seed']==1),seed2=next(r[m] for r in rr if r['seed']==2)))
  for m in metrics(ds):
   delta=[index[ds,arm,s]['validation']['100'][m]-index[ds,arm,s]['validation']['20'][m] for s in range(3)]
   changes.append(dict(dataset=ds,arm=arm,metric=m,mean_delta100_minus20=statistics.mean(delta),wins=sum(x<0 if m=='ce' else x>0 for x in delta),n=3,seed0_delta=delta[0],seed1_delta=delta[1],seed2_delta=delta[2]))
save('PRIMARY_LEARNING_CURVE.csv',curves);save('BUDGET20_TO100_PAIRED.csv',changes)
groups=[];groupmeans=[];grouppairs=[]
for r in bundle['diagnostics']:
 for group,vals in r['values'].items():
  if group=='soc_probe':telemetry.append(dict(dataset=r['dataset'],seed=r['seed'],epoch=r['epoch'],**vals))
  else:groups.append(dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'],epoch=r['epoch'],group=group,**vals))
for ds in DS:
 for group in ['degree_lt4','degree_ge4']:
  m=primary(ds)
  for arm in ARMS:
   rr=[r for r in groups if r['dataset']==ds and r['group']==group and r['epoch']==100 and r['arm']==arm];assert len(rr)==3
   groupmeans.append(dict(dataset=ds,arm=arm,group=group,epoch=100,n_queries=rr[0]['n'],primary_metric=m,mean=statistics.mean(r[m] for r in rr),sd=statistics.stdev(r[m] for r in rr)))
  aa={r['seed']:r for r in groups if r['dataset']==ds and r['group']==group and r['epoch']==100 and r['arm']=='SOC'}
  for arm in ['NCNC','BUDDY']:
   bb={r['seed']:r for r in groups if r['dataset']==ds and r['group']==group and r['epoch']==100 and r['arm']==arm};delta=[aa[s][m]-bb[s][m] for s in range(3)]
   grouppairs.append(dict(dataset=ds,group=group,comparison='SOC-'+arm,metric=m,mean_delta=statistics.mean(delta),wins=sum(x>0 for x in delta),n=3,seed0_delta=delta[0],seed1_delta=delta[1],seed2_delta=delta[2]))
for name,rr in [('DEGREE_GROUP_ALL_PER_SEED.csv',groups),('DEGREE_GROUP_FIXED100_MEAN_SD.csv',groupmeans),('DEGREE_GROUP_FIXED100_PAIRED.csv',grouppairs),('SOC_PROBE_TELEMETRY.csv',telemetry)]:save(name,rr)
audit=dict(state='PASS',complete_runs=36,epochs_per_run=100,seed_set=[0,1,2],validation_checkpoints_per_run=11,validation_rows=len(rows),paired_checks=paired_checks,test_opened=False,new_training=False,notes=['SOC complete model has1814 parameters beyond NCNC, of which33 are the new SOC supplement. Inherited added_parameters1781 refers to the pre-SOC host and is not the final extra-parameter count.','Low-degree groups use unmasked training-graph min(endpoint degrees)<4. Do not silently mix with older target-deleted degree groups.','Concurrent wall times include contention; not isolated single-GPU inference/train speed benchmarks.'])
(OUT/'RESULT_INTEGRITY.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
print(json.dumps(dict(integrity={k:v for k,v in audit.items() if k!='paired_checks'},fixed_primary=[r for r in fixed_pairs if r['metric']==primary(r['dataset'])],collab_secondary=[r for r in fixed_pairs if r['dataset']=='collab' and r['metric'] in ['hits10','global_pool_mrr']],low_degree=[r for r in grouppairs if r['group']=='degree_lt4'],efficiency=resource),ensure_ascii=False))
