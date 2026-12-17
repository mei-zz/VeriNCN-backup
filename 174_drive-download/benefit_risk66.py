"""Full-query help/harm risk diagnostic; removes active-subset tautology.

With binary Hits@50, among changed queries help/harm sign is determined by
reference correctness. High AUC on that subset is not a learned rescue rule.
"""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[k]='2'
from pathlib import Path
import argparse,json,time,numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score,average_precision_score
import probe66 as p
P=Path(__file__).resolve().parent

def safe_metrics(y,s,mask=None):
 if mask is not None:y=y[mask];s=s[mask]
 if not len(y):return dict(queries=0,positives=0,auc=None,ap=None,prevalence=None)
 out=dict(queries=len(y),positives=int(y.sum()),prevalence=float(y.mean()),auc=None,ap=None)
 if len(np.unique(y))==2:out.update(auc=float(roc_auc_score(y,s)),ap=float(average_precision_score(y,s)))
 return out

def main(ds,seed):
 started=time.time();D=P/'data'/ds/('seed%d'%seed)
 with np.load(D/'DESCRIPTORS.npz',allow_pickle=False) as z:d={k:z[k] for k in z.files}
 N=len(d['train_positive']);tn=d['train_negative'][:N];nz=d['train_negative_features'][:N,:11];tp=d['train_positive'];vp=d['valid_positive'];vn=d['valid_negative']
 heads=d.get('train_heads');nh=d.get('train_negative_heads');vh=d.get('valid_heads');vnh=d.get('valid_negative_heads')
 scores={};vscores={}
 for a in ['M01','M11']:
  with np.load(D/(a+'_TRAIN_SCORES.npz'),allow_pickle=False) as z:scores[a]=(z['positive'].copy(),z['negative'].copy())
  with np.load(D/(a+'_VALID_ORIGINAL.npz'),allow_pickle=False) as z:vscores[a]=(z['positive'].copy(),z['negative'].copy())
 nq=scores['M01'][1];nx=nz
 if ds in ['cora','citeseer','pubmed']:nq=nq[:,None];nx=nx[:,None,:]
 X,ids=p.query_x(scores['M01'][0],nq,d['train_positive_features'][:,:11],nx,ds,heads,nh)
 V,vid=p.query_x(vscores['M01'][0],vscores['M01'][1],d['valid_positive_features'][:,:11],d['valid_negative_features'][...,:11],ds,vh,vnh)
 rr={};vr={}
 for a in ['M01','M11']:
  n=scores[a][1];n=n[:,None] if ds in ['cora','citeseer','pubmed'] else n
  _,rr[a],_=p.metric(scores[a][0],n,ds,heads,nh);_,vr[a],_=p.metric(*vscores[a],ds,vh,vnh)
 delta=rr['M11']-rr['M01'];vdelta=vr['M11']-vr['M01']
 folds=p.fold_ids(tp,1000000000) if heads is None else p.fold_ids(tp[:len(ids)],1000000000,heads=ids)
 records=[]
 for target,y,vy in [('help',(delta>1e-12).astype(int),(vdelta>1e-12).astype(int)),('harm',(delta< -1e-12).astype(int),(vdelta< -1e-12).astype(int))]:
  for kind,cols in [('STRUCTURE_ONLY',np.arange(X.shape[1]-1)),('REFERENCE_MARGIN_ONLY',np.array([X.shape[1]-1]))]:
   row=dict(dataset=ds,seed=seed,target=target,model=kind,train_queries=len(y),train_events=int(y.sum()),valid_queries=len(vy),valid_events=int(vy.sum()),status='INSUFFICIENT_TRAIN_EVENTS',neural_training=0,validation_used_for_fit=False)
   if y.sum()>=6 and (len(y)-y.sum())>=6:
    oof=np.full(len(y),np.nan)
    for fold in range(3):
     f=folds!=fold;h=~f
     if len(np.unique(y[f]))!=2:continue
     a,b=p.normalize(X[f][:,cols],X[h][:,cols]);m=LogisticRegression(C=1.,solver='lbfgs',max_iter=100,class_weight='balanced');m.fit(a,y[f]);oof[h]=m.decision_function(b)
    a,b=p.normalize(X[:,cols],V[:,cols]);m=LogisticRegression(C=1.,solver='lbfgs',max_iter=100,class_weight='balanced');m.fit(a,y);val=m.decision_function(b)
    good=np.isfinite(oof);row.update(status='FITTED_FULL_QUERY_CPU_ONLY',oof=safe_metrics(y[good],oof[good]),validation=safe_metrics(vy,val),
     validation_reference_wrong=safe_metrics(vy,val,vr['M01']<1),validation_reference_correct=safe_metrics(vy,val,vr['M01']==1),
     coefficients=m.coef_.tolist(),intercept=m.intercept_.tolist())
   records.append(row)
 p.write(D/'BENEFIT_RISK_COMPLETE.json',dict(records=records,seconds=time.time()-started,
  supersedes='Active-change-subset help/harm AUC in CPU_PROBE/RESULT.json is confounded by reference correctness; do not use as mechanism evidence',
  scope='Diagnostic risk model, never a validation-tuned deployed gate; frozen host not cross-fitted',neural_training=0,test_opened=False))

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--dataset');ap.add_argument('--seed',type=int);a=ap.parse_args();main(a.dataset,a.seed)
