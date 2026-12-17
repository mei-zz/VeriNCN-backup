import csv,json,statistics,math
from pathlib import Path
A=Path('E:/Z/后续实验结果_20261018/32_L3_WITNESS_PUBMED_TRANSFER_20261020');O=A/'analysis';O.mkdir(exist_ok=True);d=json.loads((A/'reports/ALL_RESULTS_AND_REFERENCES.json').read_text());new=[x['record'] for x in d['new']];refs=[x['record'] for x in d['references']];records=new+refs;MET=['mrr','hits10','hits20','ce','auc','ap'];ARMS=['WITNESS','FOUR_LME','NO_SOC','CAPACITY','SOC','NCNC','BUDDY']
def save(name,rows):
 fields=list(rows[0])+sorted(set().union(*(r.keys() for r in rows))-set(rows[0]))
 with (O/name).open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
rows=[];checks=[]
assert len(new)==6 and len(refs)==15
for r in records:
 for ep,m in r['validation'].items():rows.append(dict(dataset='pubmed',arm=r['arm'],seed=r['seed'],epoch=int(ep),**m))
for r in new:
 ref=next(x for x in refs if x['arm']=='NO_SOC' and x['seed']==r['seed']);assert r['state']=='COMPLETE' and r['epochs']==100 and r['training_from_initialization'] and not r['test_opened'] and not r['new_split']
 assert len(r['history'])==len(r['trace'])==100
 assert r['input_hashes']==ref['input_hashes'] and [x['negative_hash'] for x in r['trace']]==[x['negative_hash'] for x in ref['trace']]
 assert r['parameter_audit']['total_parameters']==ref['parameter_audit']['total_parameters']+33
 assert r['parameter_audit']['initial_full_state_sha256']==ref['parameter_audit']['initial_full_state_sha256']
 assert all(math.isfinite(float(v)) for m in r['validation'].values() for v in m.values())
 checks.append(dict(arm=r['arm'],seed=r['seed'],input_hashes_match=True,training_negative_hashes_all100_match=True,initial_host_match=True,total_parameters=r['parameter_audit']['total_parameters'],supplement_parameters=33))
def export(ep,best=False):
 rr=[]
 for r in records:
  epoch=max(sorted(map(int,r['validation'])),key=lambda e:r['validation'][str(e)]['mrr']) if best else ep
  rr.append(dict(dataset='pubmed',arm=r['arm'],seed=r['seed'],epoch=epoch,**r['validation'][str(epoch)]))
 means=[];pairs=[];aa={r['seed']:r for r in rr if r['arm']=='WITNESS'}
 for arm in ARMS:
  bb={r['seed']:r for r in rr if r['arm']==arm};assert sorted(bb)==[0,1,2]
  v=dict(dataset='pubmed',arm=arm,n=3)
  for m in MET:v[m+'_mean']=statistics.mean(bb[s][m] for s in range(3));v[m+'_sd']=statistics.stdev(bb[s][m] for s in range(3))
  means.append(v)
  if arm=='WITNESS':continue
  for m in MET:
   dd=[aa[s][m]-bb[s][m] for s in range(3)];pairs.append(dict(control=arm,metric=m,n=3,mean_delta=statistics.mean(dd),sd_delta=statistics.stdev(dd),wins=sum(x<0 if m=='ce' else x>0 for x in dd),ties=sum(x==0 for x in dd),seed0_delta=dd[0],seed1_delta=dd[1],seed2_delta=dd[2]))
 prefix='BEST_VALIDATION' if best else 'FIXED%d'%ep
 for name,table in [('PER_SEED',rr),('MEAN_SD',means),('PAIRED',pairs)]:save(prefix+'_'+name+'.csv',table)
 return rr,means,pairs
fixed,means,pairs=export(100);_,_,p20=export(20);best,bm,bp=export(100,True);save('ALL_EPOCH_PER_SEED.csv',rows);save('CLASS_CE_PER_SEED.csv',d['class_ce'])
classmeans=[]
for arm in ARMS:
 rr=[r for r in d['class_ce'] if r['arm']==arm];v=dict(arm=arm,n=3)
 for m in ['positive_ce','negative_ce','aggregate_ce']:v[m+'_mean']=statistics.mean(r[m] for r in rr);v[m+'_sd']=statistics.stdev(r[m] for r in rr)
 classmeans.append(v)
save('CLASS_CE_MEAN_SD.csv',classmeans)
degree=[];probe=[];grouppairs=[]
for r in d['diagnostics']:
 for name,v in r['values'].items():
  if name in ['degree_lt4','degree_ge4']:degree.append(dict(arm=r['arm'],seed=r['seed'],epoch=r['epoch'],group=name,**v))
  elif name=='supplement_probe':probe.append(dict(arm=r['arm'],seed=r['seed'],epoch=r['epoch'],**v))
for group in ['degree_lt4','degree_ge4']:
 aa={r['seed']:r for r in degree if r['arm']=='WITNESS' and r['epoch']==100 and r['group']==group};bb={r['seed']:r for r in degree if r['arm']=='FOUR_LME' and r['epoch']==100 and r['group']==group}
 for m in MET:
  dd=[aa[s][m]-bb[s][m] for s in range(3)];grouppairs.append(dict(group=group,metric=m,n_queries=aa[0]['n'],mean_delta=statistics.mean(dd),wins=sum(x<0 if m=='ce' else x>0 for x in dd),deltas=dd))
save('DEGREE_GROUP_PER_SEED.csv',degree);save('WITNESS_VS_FOUR_DEGREE_FIXED100.csv',grouppairs);save('BRANCH_PROBES.csv',probe)
cost=[]
for arm in ['WITNESS','FOUR_LME']:
 rr=[r for r in new if r['arm']==arm];cost.append(dict(arm=arm,n=3,parameters=rr[0]['parameter_audit']['total_parameters'],wall_seconds_mean=statistics.mean(r['seconds'] for r in rr),wall_seconds_sd=statistics.stdev(r['seconds'] for r in rr),peak_gpu_allocated_mib=max(r['peak_gpu_mib'] for r in rr)))
save('EFFICIENCY.csv',cost)
# Three-dataset frozen100comparison. All are matching existing-split validation, no test.
past=Path('E:/Z/后续实验结果_20261018/30_L3_WITNESS_CONTRAST_20261020/analysis');three=[];threepairs=[]
for name,target in [('FIXED100_MEAN_SD.csv',three),('FIXED100_PAIRED.csv',threepairs)]:
 with (past/name).open(encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):
   if ('arm' in r and r['arm'] in ARMS) or ('control' in r and r['control'] in ARMS):target.append(r)
three.extend(means);threepairs.extend(dict(dataset='pubmed',**r) for r in pairs);save('THREE_DATASET_FIXED100_MEAN_SD.csv',three);save('THREE_DATASET_FIXED100_PAIRED.csv',threepairs)
audit=dict(state='PASS',new_runs=6,reused_primary=6,reused_context=9,epochs=100,from_initialization=True,checks=checks,test_opened=False,new_model_inference=False,new_training_after_collection=False)
(O/'RESULT_INTEGRITY.json').write_text(json.dumps(audit,indent=2))
print(json.dumps(dict(fixed_primary=[r for r in pairs if r['metric']=='mrr'],fixed_hits=[r for r in pairs if r['metric']=='hits10'],best_primary=[r for r in bp if r['metric']=='mrr'],classloss=classmeans,cost=cost)))
