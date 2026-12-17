import json,csv,statistics,hashlib
from pathlib import Path
import numpy as np
A=Path('E:/Z/后续实验结果_20261018/31_L3_FROZEN_BRANCH_INTERVENTION_20261020');O=A/'analysis';O.mkdir(exist_ok=True);records=[json.loads(p.read_text()) for p in (A/'results').glob('*/*/*/result.json')];assert len(records)==12
def save(name,rr):
 fields=list(rr[0])+sorted(set().union(*(r.keys() for r in rr))-set(rr[0]))
 with (O/name).open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rr)
rows=[];decomp=[];classrows=[];groups=[];shuffle=[];replay=[]
for r in records:
 assert r['state']=='COMPLETE' and r['new_optimizer_steps']==0 and not r['test_opened'] and r['frozen_state_unchanged']
 assert r['full_replay_max_error']==0 and all(v==0 for v in r['full_replay_metric_difference'].values())
 base=dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'])
 for mode,m in r['metrics'].items():
  rows.append(dict(base,mode=mode,**m));classrows.append(dict(base,mode=mode,**r['class_ce'][mode]))
  for g,mv in r['subgroups'][mode].items():groups.append(dict(base,mode=mode,group=g,**mv))
 for m,d in r['decomposition'].items():decomp.append(dict(base,metric=m,**d))
 shuffle.append(dict(base,train_mean=r['train_mean_branch_delta'],**r['shuffle']))
 path=A/'results'/r['dataset']/r['arm']/('seed%d'%r['seed'])
 for mode in ['FULL','BRANCH_OFF','TRAIN_MEAN','CONDITIONAL_SHUFFLE']:
  with np.load(path/(mode+'_validation.npz')) as z:ps=z['positive'];ns=z['negative']
  rank=1+.5*((ns>=ps[:,None]).sum(1)+(ns>ps[:,None]).sum(1));metric=dict(mrr=float((1/rank).mean()),hits10=float((rank<=10).mean()),hits20=float((rank<=20).mean()));ss=np.r_[ps,ns.ravel()].astype(np.float64);labels=np.r_[np.ones(len(ps)),np.zeros(ns.size)];metric['ce']=float((np.logaddexp(0,ss)-labels*ss).mean());assert max(abs(v-r['metrics'][mode][k]) for k,v in metric.items())<1e-12
 for m in ['mrr','hits10','hits20','auc','ap']:assert r['metrics']['BRANCH_OFF'][m]==r['metrics']['TRAIN_MEAN'][m]
 replay.append(dict(base,max_score_error=r['full_replay_max_error'],model_unchanged=True,constant_rank_invariance=True))
summary=json.loads((A/'reports/SUMMARY.json').read_text());means=summary['mean_sd'];paired=summary['paired'];dm=[];gm=[]
for ds in ['cora','citeseer']:
 for arm in ['WITNESS','FOUR_LME']:
  for m in ['mrr','hits10','hits20','ce','auc','ap']:
   rr=[r for r in decomp if r['dataset']==ds and r['arm']==arm and r['metric']==m];z=dict(dataset=ds,arm=arm,metric=m,n=3)
   for col in ['direct_branch_difference','trained_host_difference','total_vs_historical_NO_SOC','full_minus_constant','full_minus_shuffle']:
    z[col]=statistics.mean(r[col] for r in rr);z[col+'_wins']=sum(r[col]<0 if m=='ce' else r[col]>0 for r in rr)
   dm.append(z)
  for g in ['degree_lt4','degree_ge4']:
   for mode in ['BRANCH_OFF','TRAIN_MEAN','CONDITIONAL_SHUFFLE']:
    aa={r['seed']:r for r in groups if r['dataset']==ds and r['arm']==arm and r['group']==g and r['mode']=='FULL'};bb={r['seed']:r for r in groups if r['dataset']==ds and r['arm']==arm and r['group']==g and r['mode']==mode}
    for m in ['mrr','ce','auc','ap']:
     dd=[aa[s][m]-bb[s][m] for s in range(3)];gm.append(dict(dataset=ds,arm=arm,group=g,control=mode,metric=m,n_queries=aa[0]['n'],n=3,mean_delta=statistics.mean(dd),wins=sum(x<0 if m=='ce' else x>0 for x in dd),deltas=dd))
for name,rr in [('ALL_PER_SEED.csv',rows),('MEAN_SD.csv',means),('PAIRED_CONTRASTS.csv',paired),('DECOMPOSITION_PER_SEED.csv',decomp),('DECOMPOSITION_MEAN.csv',dm),('CLASS_CE_PER_SEED.csv',classrows),('DEGREE_GROUP_PER_SEED.csv',groups),('DEGREE_GROUP_PAIRED.csv',gm),('SHUFFLE_AND_MEAN_CONTROL.csv',shuffle)]:save(name,rr)
lock=json.loads((A/'SOURCE_FREEZE.json').read_text())
for p,h in lock['files'].items():assert hashlib.sha256((A/p).read_bytes()).hexdigest()==h
integrity=dict(state='PASS',checkpoint_loads=12,score_sets=48,branch_source_files=12,full_replay_exact=12,score_recomputation_pass=48,constant_ranking_invariance=True,source_freeze_matches=True,new_optimizer_steps=0,test_opened=False,checks=replay)
(O/'INTEGRITY.json').write_text(json.dumps(integrity,indent=2));print(json.dumps(dict(integrity={k:v for k,v in integrity.items() if k!='checks'},main=[r for r in dm if r['metric'] in ['mrr','ce']],high_degree=[r for r in gm if r['group']=='degree_ge4' and r['control']=='BRANCH_OFF' and r['metric']=='mrr'])))
