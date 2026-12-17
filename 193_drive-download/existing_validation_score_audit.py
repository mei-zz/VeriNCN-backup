"""Saved validation-only scores. Observational, no training or test access."""
import json,csv
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score,average_precision_score
B=Path('E:/Z/后续实验结果_20261018');O=Path(__file__).resolve().parent
def path(stage,ds,arm,s):return B/stage/ds/'results'/arm/('seed%d'%s)
S45='45_L3_RESP_SET_CORA_PUBMED100_20261022';S46='46_L3_RESPONSE_ROLE_COALITION100_20261022'
def load(stage,ds,arm,s):
 p=path(stage,ds,arm,s)
 with np.load(p/'validation_epoch100.npz') as z:ps=z['positive'];ns=z['negative']
 assert ps.ndim==1 and ns.shape==(len(ps),20)
 r=1+.5*((ns>=ps[:,None]).sum(1)+(ns>ps[:,None]).sum(1));score=np.r_[ps,ns.ravel()];y=np.r_[np.ones(len(ps)),np.zeros(ns.size)]
 meta=json.loads((p/'result.json').read_text(encoding='utf8'))
 return dict(rank=r,score=score,auc=roc_auc_score(y,score),ap=average_precision_score(y,score),meta=meta)
rows=[]
for ds in ['cora','pubmed']:
 for new,ref in [((S45,'RESP_SET'),(S45,'M0')),((S45,'RESP_SET'),(S45,'RAW_SET')),((S46,'COALITION'),(S45,'RESP_SET')),((S46,'COALITION'),(S46,'FULL_EVENT'))]:
  for s in range(3):
   a=load(new[0],ds,new[1],s);b=load(ref[0],ds,ref[1],s);assert a['meta']['input_hashes']==b['meta']['input_hashes']
   rows.append(dict(dataset=ds,new_arm=new[1],reference=ref[1],seed=s,queries=len(a['rank']),rank_improved_fraction=float((a['rank']<b['rank']).mean()),rank_worsened_fraction=float((a['rank']>b['rank']).mean()),rank_tied_fraction=float((a['rank']==b['rank']).mean()),reference_rank1_fraction=float((b['rank']==1).mean()),new_rank1_fraction=float((a['rank']==1).mean()),score_spearman=float(spearmanr(a['score'],b['score'])[0]),delta_mrr=float((1/a['rank']-1/b['rank']).mean()),delta_auc=float(a['auc']-b['auc']),reference_auc_error=float(1-b['auc']),auc_pair_error_relative_reduction=float((a['auc']-b['auc'])/(1-b['auc'])),delta_ap=float(a['ap']-b['ap'])))
with (O/'SAVED_VALIDATION_QUERY_AUDIT.csv').open('w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
summary=[]
for ds in ['cora','pubmed']:
 for a,b in [('RESP_SET','M0'),('RESP_SET','RAW_SET'),('COALITION','RESP_SET'),('COALITION','FULL_EVENT')]:
  rr=[r for r in rows if r['dataset']==ds and r['new_arm']==a and r['reference']==b];v=dict(dataset=ds,new_arm=a,reference=b,**{k:float(np.mean([r[k] for r in rr])) for k in rr[0] if k not in ['dataset','new_arm','reference','seed','queries']});summary.append(v);print(json.dumps(v))
(O/'SAVED_VALIDATION_QUERY_AUDIT.json').write_text(json.dumps(dict(state='COMPLETE',summary=summary,scope='45/46 fixed epoch100 existing scores only; no48 results used',new_training=False,test_opened=False),indent=2),encoding='utf8')
