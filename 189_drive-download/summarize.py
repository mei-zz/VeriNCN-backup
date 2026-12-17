import json,csv
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent
DS=['cora','pubmed'];V=['NCNC','M0','RESP_SET','COALITION','MEMBER_K','REMAINDER_COS'];rates=[0.,.1,.2,.3]
records=[];aggregates=[];contrasts=[];areas={}
for ds in DS:
 for version in V:
  for seed in range(3):
   root=H/'results'/ds/version/('seed%d'%seed);assert json.loads((root/'COMPLETE.json').read_text())['state']=='COMPLETE';data={}
   for file in root.glob('*.json'):
    r=json.loads(file.read_text())
    if 'metrics' not in r:continue
    assert r['test_opened']==False;data[r['rate'],r['perturb_seed']]=r
    numeric={k:v for k,v in r['metrics'].items() if isinstance(v,(float,int))};records.append(dict(dataset=ds,version=version,model_seed=seed,rate=r['rate'],perturb_seed=r['perturb_seed'],**numeric))
   assert len(data)==10
   vals=[]
   for corrupt in range(3):
    curve=[data[0.,0]]+[data[rate,corrupt] for rate in rates[1:]];ap=[r['metrics']['ap'] for r in curve]
    vals.append(dict(ap_area_mean=float(np.trapz(ap,rates)/.3),ap_at30=ap[-1],recall_fpr1_at30=curve[-1]['metrics']['recall_at_fpr001_exploratory'],fixed_threshold_recall_at30=curve[-1]['metrics']['fixed_clean_threshold_recall'],fixed_threshold_fpr_at30=curve[-1]['metrics']['fixed_clean_threshold_fpr'],ap_drop_at30=ap[0]-ap[-1],worst_ap=min(ap)))
   a=dict(dataset=ds,version=version,model_seed=seed,clean_ap=data[0.,0]['metrics']['ap'],**{k:float(np.mean([r[k] for r in vals])) for k in vals[0]});areas[ds,version,seed]=a;aggregates.append(a)
for ds in DS:
 for candidate in ['RESP_SET','COALITION','MEMBER_K']:
  for ref in ['M0','REMAINDER_COS','NCNC']:
   for metric in ['ap_area_mean','recall_fpr1_at30','ap_at30','worst_ap','fixed_threshold_recall_at30','fixed_threshold_fpr_at30','clean_ap']:
    delta=np.array([areas[ds,candidate,s][metric]-areas[ds,ref,s][metric] for s in range(3)]);contrasts.append(dict(dataset=ds,candidate=candidate,reference=ref,metric=metric,mean_difference=float(delta.mean()),wins=int((delta<0 if metric=='fixed_threshold_fpr_at30' else delta>0).sum()),seed0=float(delta[0]),seed1=float(delta[1]),seed2=float(delta[2]),target_1pp=(bool(delta.mean()>=.01) if metric in ['ap_area_mean','recall_fpr1_at30'] else None)))
assert len(records)==360
for name,rows in [('ALL_VIEW_METRICS.csv',records),('ROBUSTNESS_PER_MODEL_SEED.csv',aggregates),('PAIRED_ROBUSTNESS_CONTRASTS.csv',contrasts)]:
 with (H/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
targets=[r for r in contrasts if r['reference']=='REMAINDER_COS' and r['metric'] in ['ap_area_mean','recall_fpr1_at30']]
(H/'SUMMARY.json').write_text(json.dumps(dict(state='COMPLETE',unique_evaluations=360,primary='ap_area_mean_0_to30',secondary='recall_fpr1_at30',one_percentage_point_target=.01,target_checks_against_matched_ordinary_context=targets,model_seed_is_pairing_unit=True,perturbation_seeds_not_independent_model_replicates=True,observation_loss_stress_test_not_natural_OOD=True,test_opened=False,new_training=False),indent=2));print('COMPLETE360',targets,flush=True)
