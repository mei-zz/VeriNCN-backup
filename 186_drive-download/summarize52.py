import csv,json
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent;ARMS=['CLEAN_CAP','AUG_CAP','AUG_GEOM','AUG_RESP','AUG_PERM'];records=[];rows=[];lookup={}
for ds in ['cora','pubmed']:
 for arm in ARMS:
  for seed in range(3):
   result=json.loads((H/'results'/ds/arm/('seed%d'%seed)/'result.json').read_text());assert result['state']=='COMPLETE' and result['test_opened']==False
   data={(x['rate'],x['perturb_seed']):x for x in result['views']};assert len(data)==10
   for view in result['views']:records.append(dict(dataset=ds,arm=arm,seed=seed,rate=view['rate'],perturb_seed=view['perturb_seed'],**{k:v for k,v in view['metrics'].items() if isinstance(v,(int,float))}))
   vals=[]
   for s in range(3):
    curve=[data[0.,0]]+[data[r,s] for r in [.1,.2,.3]];ap=[x['metrics']['ap'] for x in curve]
    vals.append(dict(ap_area_mean=float(np.trapz(ap,[0.,.1,.2,.3])/.3),ap_at30=ap[-1],recall_fpr1_at30=curve[-1]['metrics']['recall_at_fpr001_exploratory']))
   row=dict(dataset=ds,arm=arm,seed=seed,**{'clean_'+k:data[0.,0]['metrics'][k] for k in ['ap','mrr','auc']},**{k:float(np.mean([x[k] for x in vals])) for k in vals[0]},total_seconds=result['seconds'],peak_gpu_mib=result['peak_gpu_mib'],peak_gpu_scope=result.get('peak_gpu_scope','training and evaluation'));rows.append(row);lookup[ds,arm,seed]=row
contrasts=[]
for ds in ['cora','pubmed']:
 for candidate,reference in [('AUG_CAP','CLEAN_CAP'),('AUG_RESP','AUG_CAP'),('AUG_RESP','AUG_GEOM'),('AUG_RESP','AUG_PERM')]:
  for metric in ['ap_area_mean','ap_at30','recall_fpr1_at30','clean_ap','clean_mrr','clean_auc']:
   d=np.array([lookup[ds,candidate,s][metric]-lookup[ds,reference,s][metric] for s in range(3)])
   contrasts.append(dict(dataset=ds,candidate=candidate,reference=reference,metric=metric,mean_difference=float(d.mean()),wins=int((d>0).sum()),seed0=float(d[0]),seed1=float(d[1]),seed2=float(d[2])))
for name,values in [('ALL_VIEW_METRICS.csv',records),('ROBUSTNESS_PER_MODEL_SEED.csv',rows),('PAIRED_CONTRASTS.csv',contrasts)]:
 with (H/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(values[0]));w.writeheader();w.writerows(values)
(H/'SUMMARY.json').write_text(json.dumps(dict(state='COMPLETE',fits=30,evaluations=300,contrasts=contrasts,primary='AP area mean 0-30%; paired model seed, perturbation seeds averaged first',one_percentage_point_target=.01,test_opened=False),indent=2))
