import json,csv,hashlib,statistics
from pathlib import Path
import numpy as np
from sklearn.metrics import roc_auc_score,average_precision_score
A=Path('E:/Z/后续实验结果_20261018/43_L3_RESP_SET_COLLAB100_20261021');S=A/'final_20261022';O=A/'complete_analysis';O.mkdir(exist_ok=True)
METRICS=['hits50','hits10','hits20','hits100','global_pool_mrr','auc','ap','ce'];ARMS=['M0','RESP_SET','RAW_SET'];REFS=['NCNC','BUDDY','SOC']
def write(name,z): (O/name).write_text(json.dumps(z,indent=2,allow_nan=False),encoding='utf8')
def savecsv(name,rows):
 with (O/name).open('w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def metrics(pos,neg):
 assert pos.shape==(60084,) and neg.shape==(100000,) and np.isfinite(pos).all() and np.isfinite(neg).all()
 sortedneg=np.sort(neg);rank=1+.5*((len(neg)-np.searchsorted(sortedneg,pos,side='left'))+(len(neg)-np.searchsorted(sortedneg,pos,side='right')))
 y=np.r_[np.ones(len(pos)),np.zeros(len(neg))];z=np.r_[pos,neg].astype(np.float64)
 d={'hits'+str(k):float((pos>sortedneg[-k]).mean()) for k in [10,20,50,100]};d.update(global_pool_mrr=float((1/rank).mean()),auc=float(roc_auc_score(y,z)),ap=float(average_precision_score(y,z)),ce=float((np.logaddexp(0,z)-y*z).mean()))
 return d,rank,{k:pos>sortedneg[-k] for k in [10,20,50,100]}
def main():
 data={};ranks={};top={};rows=[];replay=[];cost=[]
 for arm in ARMS:
  for seed in range(3):
   q=S/'results'/arm/('seed%d'%seed);record=json.loads((q/'result.json').read_text());assert record['state']=='COMPLETE' and record['epochs']==100 and record['test_opened'] is False and len(record['history'])==100
   if arm=='RESP_SET' and seed==0:q=S/'analysis_20261022/corrected_validation_v1'/arm/'seed0';record=json.loads((q/'result.json').read_text())
   data[(arm,seed)]=record
   for ep in [20,50,100]:
    with np.load(q/('validation_epoch%d.npz'%ep)) as a:d,r,t=metrics(a['positive'],a['negative'])
    errors={m:abs(d[m]-record['validation'][str(ep)][m]) for m in METRICS};assert max(errors.values())<1e-10,errors
    rows.append(dict(arm=arm,seed=seed,epoch=ep,**d));replay.append(dict(arm=arm,seed=seed,epoch=ep,positive_count=60084,negative_count=100000,max_metric_error=max(errors.values())))
    if ep==100:ranks[(arm,seed)]=r;top[(arm,seed)]=t
   cost.append(dict(arm=arm,seed=seed,parameters=record['parameters'],peak_gpu_allocated_mib=record['peak_gpu_mib'],recorded_fit_seconds=record['seconds'],training_seconds=sum(v['seconds'] for v in record['history']),fit_time_contains_invalid_evaluation=(arm=='RESP_SET' and seed==0),exclusive_gpu=False))
 # Pairing and capacity are checked from the recorded metadata, without re-running a model.
 for seed in range(3):
  assert len({data[(a,seed)]['initial_fusion_sha256'] for a in ARMS})==1
  assert len({data[(a,seed)]['negative_pool_sha256'] for a in ARMS})==1
  assert data[('RESP_SET',seed)]['initial_response_sha256']==data[('RAW_SET',seed)]['initial_response_sha256']
  assert data[('RESP_SET',seed)]['parameters']==data[('RAW_SET',seed)]['parameters']==41064
 references=json.loads((S/'REFERENCE_RESULTS.json').read_text())
 for z in references:
  data[(z['arm'],z['seed'])]=z
  for ep in [20,50,100]:rows.append(dict(arm=z['arm'],seed=z['seed'],epoch=ep,**z['validation'][str(ep)]))
 means=[];contrasts=[]
 for ep in [20,50,100]:
  for arm in ARMS+REFS:
   rr=[z for z in rows if z['arm']==arm and z['epoch']==ep];assert len(rr)==3
   means.append(dict(arm=arm,epoch=ep,n=3,**{m:statistics.mean(z[m] for z in rr) for m in METRICS},**{m+'_sd':statistics.stdev(z[m] for z in rr) for m in METRICS}))
  aa={z['seed']:z for z in rows if z['arm']=='RESP_SET' and z['epoch']==ep}
  for control in ['M0','RAW_SET']+REFS:
   bb={z['seed']:z for z in rows if z['arm']==control and z['epoch']==ep}
   for m in METRICS:
    dd=[aa[s][m]-bb[s][m] for s in range(3)];contrasts.append(dict(epoch=ep,control=control,metric=m,mean_delta=statistics.mean(dd),seed0=dd[0],seed1=dd[1],seed2=dd[2],wins=sum(v<0 if m=='ce' else v>0 for v in dd)))
 transitions=[]
 for control in ['M0','RAW_SET']:
  for seed in range(3):
   for k in [10,20,50,100]:
    a=top[('RESP_SET',seed)][k];b=top[(control,seed)][k];transitions.append(dict(control=control,seed=seed,k=k,promoted=int((a&~b).sum()),demoted=int((~a&b).sum()),net_queries=int(a.sum()-b.sum()),total_queries=len(a)))
 savecsv('PER_SEED_ALL_BUDGETS.csv',rows);savecsv('MEAN_SD_ALL_BUDGETS.csv',means);savecsv('PAIRED_ALL_BUDGETS.csv',contrasts);savecsv('QUERY_THRESHOLD_TRANSITIONS.csv',transitions);savecsv('RESOURCE_PER_SEED.csv',cost)
 freeze=json.loads((S/'SOURCE_FREEZE.json').read_text());source_match=all(hashlib.sha256((S/n).read_bytes()).hexdigest()==h for n,h in freeze['task_source_hashes'].items());assert source_match
 audit=dict(state='PASS',completed=9,epochs_per_fit=100,score_files_replayed=27,positive_count_per_file=60084,negative_count_per_file=100000,max_metric_replay_error=max(z['max_metric_error'] for z in replay),paired_host_initialization=True,paired_negative_pool=True,matched_RESP_RAW_parameters=41064,response_head_parameters=1169,M0_parameters=39895,source_freeze_match=True,corrected_RESP_seed0_used=True,OOM_retry_records=len(list((S/'reports').glob('OOM_RETRY*'))),test_opened=False,new_training=False)
 write('FINAL_INTEGRITY.json',audit);write('METRIC_REPLAY.json',replay);write('ANALYSIS_DATA.json',dict(means=means,paired=contrasts,per_seed=rows,query_transitions=transitions,resources=cost,audit=audit))
 print(json.dumps(audit));print(json.dumps([z for z in means if z['epoch']==100],indent=2));print('BUDGET_COMPARISONS',json.dumps([z for z in contrasts if z['control'] in ['M0','RAW_SET'] and z['metric'] in ['hits50','hits20','auc','ap','global_pool_mrr']]))
if __name__=='__main__':main()
