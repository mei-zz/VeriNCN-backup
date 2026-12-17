import csv,json,statistics,math
from pathlib import Path
A=Path('E:/Z/后续实验结果_20261018/30_L3_WITNESS_CONTRAST_20261020');O=A/'analysis';O.mkdir(exist_ok=True)
d=json.loads((A/'reports/ALL_RESULTS_AND_REFERENCES.json').read_text());MET=['mrr','hits10','hits20','ce','auc','ap'];DS=['cora','citeseer'];NEW=['WITNESS','LINEAR_PAIR','FOUR_LME','SHUFFLED_AXES'];CONTROLS=['NO_SOC','CAPACITY','LINEAR_PAIR','FOUR_LME','SHUFFLED_AXES','SOC','FOUR_MOMENT_MLP','VARIANCE_MAG','SOC_AXES','NCNC','BUDDY']
records=[x['record'] for x in d['records']];references=[]
for x in d['references']:
 r=dict(x['record'])
 if r['arm']=='SHUFFLED_AXES':r['arm']='SOC_AXES'
 references.append(r)
index={(r['phase'],r['dataset'],r['arm'],r['seed']):r for r in records};assert len(index)==48
def save(name,rows):
 fields=list(rows[0])+sorted(set().union(*(r.keys() for r in rows))-set(rows[0]))
 with (O/name).open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def comparison(ep,best=False):
 source=[r for r in records if r['phase']==('screen' if ep==20 else 'confirm')]+references;rows=[]
 for r in source:
  epoch=max([int(e) for e in r['validation']],key=lambda e:r['validation'][str(e)]['mrr']) if best else ep
  # Best is only called for100epoch records.
  rows.append(dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'],epoch=epoch,**r['validation'][str(epoch)]))
 means=[];pairs=[]
 for ds in DS:
  aa={r['seed']:r for r in rows if r['dataset']==ds and r['arm']=='WITNESS'}
  for arm in ['WITNESS']+CONTROLS:
   bb={r['seed']:r for r in rows if r['dataset']==ds and r['arm']==arm};assert sorted(bb)==[0,1,2],(ds,arm)
   z=dict(dataset=ds,arm=arm,n=3)
   for m in MET:z[m+'_mean']=statistics.mean(bb[s][m] for s in range(3));z[m+'_sd']=statistics.stdev(bb[s][m] for s in range(3))
   means.append(z)
   if arm=='WITNESS':continue
   for m in MET:
    delta=[aa[s][m]-bb[s][m] for s in range(3)];pairs.append(dict(dataset=ds,control=arm,metric=m,n=3,mean_delta=statistics.mean(delta),sd_delta=statistics.stdev(delta),wins=sum(x<0 if m=='ce' else x>0 for x in delta),ties=sum(x==0 for x in delta),seed0_delta=delta[0],seed1_delta=delta[1],seed2_delta=delta[2]))
 tag='BEST_VALIDATION' if best else 'FIXED%d'%ep
 for name,rr in [('PER_SEED',rows),('MEAN_SD',means),('PAIRED',pairs)]:save(tag+'_'+name+'.csv',rr)
 return rows,means,pairs
screen,screenm,screenp=comparison(20);fixed,fixedm,fixedp=comparison(100);best,bestm,bestp=comparison(100,True)
checks=[];curve=[];cost=[]
for ds in DS:
 for arm in NEW:
  rr=[index['confirm',ds,arm,s] for s in range(3)]
  cost.append(dict(dataset=ds,arm=arm,n=3,parameters=rr[0]['parameter_audit']['total_parameters'],continuation_wall_seconds_mean=statistics.mean(r['seconds'] for r in rr),total_train_epoch_seconds_mean=statistics.mean(h['seconds'] for r in rr for h in r['history']),peak_gpu_mib=max(r['peak_gpu_mib'] for r in rr)))
  for seed in range(3):
   sc=index['screen',ds,arm,seed];co=index['confirm',ds,arm,seed];ref=next(r for r in references if r['dataset']==ds and r['arm']=='NO_SOC' and r['seed']==seed)
   assert sc['epochs']==20 and co['epochs']==100 and co['resumed_same_optimizer_rng'] and not co['test_opened'] and not co['new_split']
   assert len(sc['history'])==20 and len(co['history'])==100 and co['history'][:20]==sc['history'] and co['trace'][:20]==sc['trace']
   assert co['input_hashes']==ref['input_hashes'] and [t['negative_hash'] for t in co['trace']]==[t['negative_hash'] for t in ref['trace']]
   assert co['parameter_audit']['total_parameters']==ref['parameter_audit']['total_parameters']+33
   for ep in ['5','10','20']:assert sc['validation'][ep]==co['validation'][ep]
   assert all(math.isfinite(float(v)) for m in co['validation'].values() for v in m.values())
   checks.append(dict(dataset=ds,arm=arm,seed=seed,first20_history_trace_metrics_equal=True,identical_training_input_and100negative_hashes=True,parameters_matched=True))
  for ep in [5,10,20,30,40,50,60,70,80,90,100]:
   for m in MET:curve.append(dict(dataset=ds,arm=arm,epoch=ep,metric=m,mean=statistics.mean(r['validation'][str(ep)][m] for r in rr),sd=statistics.stdev(r['validation'][str(ep)][m] for r in rr)))
save('NEW_METHOD_LEARNING_CURVES.csv',curve);save('EFFICIENCY.csv',cost)
diag=[];gp=[];probes=[]
for r in d['diagnostics']:
 if r['phase']!='confirm':continue
 for name,v in r['values'].items():
  if name in ['degree_lt4','degree_ge4']:diag.append(dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'],epoch=r['epoch'],group=name,**v))
  elif name=='supplement_probe':probes.append(dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'],epoch=r['epoch'],**v))
for ds in DS:
 for group in ['degree_lt4','degree_ge4']:
  aa={r['seed']:r for r in diag if r['dataset']==ds and r['arm']=='WITNESS' and r['group']==group and r['epoch']==100}
  for arm in ['LINEAR_PAIR','FOUR_LME','SHUFFLED_AXES']:
   bb={r['seed']:r for r in diag if r['dataset']==ds and r['arm']==arm and r['group']==group and r['epoch']==100}
   for m in MET:
    delta=[aa[s][m]-bb[s][m] for s in range(3)];gp.append(dict(dataset=ds,group=group,control=arm,metric=m,n=3,n_queries=aa[0]['n'],mean_delta=statistics.mean(delta),wins=sum(x<0 if m=='ce' else x>0 for x in delta),deltas=delta))
save('DEGREE_GROUP_PER_SEED.csv',diag);save('DEGREE_GROUP_FIXED100_PAIRED.csv',gp);save('BRANCH_PROBE_METADATA.csv',probes)
audit=dict(state='PASS',distinct_new_trajectories=24,screen_stage_records=24,continued_stage_records=24,not_independent_repetitions=True,checks=checks,test_opened=False,new_training=False)
(O/'RESULT_INTEGRITY.json').write_text(json.dumps(audit,indent=2))
print(json.dumps(dict(fixed_primary=[r for r in fixedp if r['metric']=='mrr'],core_secondary=[r for r in fixedp if r['control'] in ['NO_SOC','CAPACITY','LINEAR_PAIR','FOUR_LME','SHUFFLED_AXES'] and r['metric'] in ['ce','auc']],best_main=[r for r in bestp if r['metric']=='mrr' and r['control'] in ['NO_SOC','CAPACITY','LINEAR_PAIR','FOUR_LME','SHUFFLED_AXES']],screen_main=[r for r in screenp if r['metric']=='mrr' and r['control'] in ['NO_SOC','CAPACITY']],cost=cost)))
