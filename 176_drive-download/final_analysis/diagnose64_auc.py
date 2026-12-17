# coding: utf-8
from pathlib import Path
import csv,json
import numpy as np
from sklearn.metrics import roc_auc_score,average_precision_score
from converge64_inventory import OUT
P=OUT/'final_analysis'
if __name__=='__main__':
 index=list(csv.DictReader((P/'RESULT_SOURCE_INDEX.csv').open(encoding='utf-8-sig')));out=[]
 for e in index:
  if e['dataset']!='hgb_pubmed':continue
  with np.load(e['score_path'],allow_pickle=False) as z:p=z['positive'];n=z['negative'];h=z['query_heads'];hn=z['negative_heads']
  y=np.r_[np.ones(len(p)),np.zeros(len(n))];s=np.r_[p,n];heads=np.r_[h,hn];ids=np.unique(heads);auc=[];ap=[];weights=[]
  for u in ids:
   mask=heads==u;yy=y[mask];ss=s[mask];auc.append(roc_auc_score(yy,ss));ap.append(average_precision_score(yy,ss));weights.append(yy.sum()*(len(yy)-yy.sum()))
  auc=np.asarray(auc);ap=np.asarray(ap);weights=np.asarray(weights);total=len(p)*len(n);global_auc=roc_auc_score(y,s);within=float(np.sum(auc*weights));cross=(global_auc*total-within)/(total-weights.sum())
  out.append(dict(dataset='hgb_pubmed',arm=e['arm'],seed=int(e['seed']),global_auc=float(global_auc),within_head_macro_auc=float(auc.mean()),within_head_pair_weighted_auc=float(within/weights.sum()),within_head_macro_ap=float(ap.mean()),cross_head_auc=float(cross),within_head_pair_fraction=float(weights.sum()/total),groups=len(ids),positive_rows=len(p),negative_rows=len(n)))
  np.savez_compressed(str(P/('HGB_WITHIN_QUERY_DIAGNOSTIC_'+e['arm']+'_seed'+e['seed']+'.npz')),query_ids=ids,auc=auc,ap=ap)
 with (P/'HGB_GLOBAL_AND_WITHIN_QUERY_DIAGNOSTIC.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
 means={a:{k:float(np.mean([r[k] for r in out if r['arm']==a])) for k in ['global_auc','within_head_macro_auc','within_head_pair_weighted_auc','within_head_macro_ap','cross_head_auc','within_head_pair_fraction']} for a in ['FULL','COUNT','COS_CONTEXT','NCNC','HGNN_STAR']}
 (P/'HGB_AUC_DECOMPOSITION_MEANS.json').write_text(json.dumps(means,indent=2),encoding='utf8');print(json.dumps(means))
