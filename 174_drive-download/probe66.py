"""CPU-only diagnostic cross-fitting on frozen scores and train-visible states."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[k]='2'
import argparse,json,time,warnings
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression,Ridge
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss
P=Path(__file__).resolve().parent
METHODS=['HEAD_ONLY','FULL','FIXED_MEAN','PLAIN_LOGISTIC','ADDITIVE_STATE','CONDITIONAL_DELTA_X_STATE','PERMUTED_STATE_CONTROL']

def write(path,j):
 t=path.with_name(path.name+'.tmp');t.write_text(json.dumps(j,indent=2));os.replace(t,path)
def fold_ids(pairs,n,heads=None):
 k=np.asarray(heads,dtype=np.uint64) if heads is not None else (np.asarray(pairs).min(1).astype(np.uint64)*np.uint64(n)+np.asarray(pairs).max(1).astype(np.uint64))
 return (((k^(k>>np.uint64(17)))*np.uint64(2654435761))%np.uint64(3)).astype(int)
def normalize(tr,va):
 mu=tr.mean(0);sd=tr.std(0);sd[sd<1e-6]=1
 return (tr-mu)/sd,(va-mu)/sd
def features(scores,state,kind):
 if kind=='PLAIN_LOGISTIC':return scores
 if kind=='ADDITIVE_STATE':return np.c_[scores,state]
 return np.c_[scores,state,(scores[:,1]-scores[:,0])[:,None]*state]
def permute_state(x,ids,seed):
 _,first,inv=np.unique(ids,return_index=True,return_inverse=True);rng=np.random.RandomState(seed)
 return x[first[rng.permutation(len(first))]][inv]
def metric(p,n,ds,h=None,hn=None):
 p=np.asarray(p).reshape(-1);n=np.asarray(n);y=np.r_[np.ones(len(p)),np.zeros(n.size)];s=np.r_[p,n.ravel()]
 out=dict(ap=float(average_precision_score(y,s)),auc=float(roc_auc_score(y,s)))
 if ds in ['hgb_pubmed','lastfm']:
  heads=np.r_[h,hn];ids=np.unique(heads);order=np.argsort(heads,kind='stable');cuts=np.r_[0,np.flatnonzero(np.diff(heads[order]))+1,len(heads)];rr=[];hits=[]
  for lo,hi in zip(cuts[:-1],cuts[1:]):
   ix=order[lo:hi];ix=ix[np.argsort(-s[ix])];rank=int(np.flatnonzero(y[ix]==1)[0])+1;rr.append(1/rank);hits.append(rank==1)
  out.update(mrr=float(np.mean(rr)),hits1=float(np.mean(hits)));return out,np.array(rr),ids
 if n.ndim==1:
  sn=np.sort(n);rank=1+len(n)-.5*(np.searchsorted(sn,p,'left')+np.searchsorted(sn,p,'right'))
  out['mrr']=float(np.mean(1/rank))
  primary=(p>np.partition(n,-50)[-50]).astype(float) if ds=='collab' else 1/rank
  if ds=='collab':out['hits50']=float(primary.mean())
 else:
  rank=1+.5*((n>p[:,None]).sum(1)+(n>=p[:,None]).sum(1));primary=1/rank;out['mrr']=float(primary.mean())
 out['hits1']=float((rank==1).mean());return out,primary,np.arange(len(p))

def query_x(p,n,zp,zn,ds,h=None,hn=None):
 # Query states are ordered by the reference model score, never true labels.
 if ds in ['hgb_pubmed','lastfm']:
  heads=np.r_[h,hn];scores=np.r_[p,n.ravel()];z=np.r_[zp,zn.reshape(-1,zp.shape[1])];ids=np.unique(heads);out=[]
  order=np.argsort(heads,kind='stable');cuts=np.r_[0,np.flatnonzero(np.diff(heads[order]))+1,len(heads)]
  for lo,hi in zip(cuts[:-1],cuts[1:]):
   ix=order[lo:hi];ix=ix[np.lexsort((z[ix,10],z[ix,0],-scores[ix]))];gap=scores[ix[0]]-scores[ix[1]] if len(ix)>1 else 0
   out.append(np.r_[z[ix[0]],z[ix].mean(0),gap])
  return np.array(out),ids
 if ds=='collab':
  # The evaluation query itself is an edge candidate versus a fixed global pool.
  high=np.argpartition(n,-50)[-50:];ref=zn[high].mean(0);threshold=np.partition(n,-50)[-50]
  return np.c_[zp,np.repeat(ref[None,:],len(p),axis=0),p-threshold],np.arange(len(p))
 if n.ndim==1:n=n[:,None];zn=zn[:,None,:]
 scores=np.c_[p,n];z=np.concatenate((zp[:,None,:],zn),1);best=np.lexsort((z[:,:,10],z[:,:,0],-scores),axis=1)[:,0];q=np.arange(len(p));top=np.sort(scores,axis=1)[:,-2:]
 return np.c_[z[q,best],z.mean(1),top[:,1]-top[:,0]],q

def run(ds,seed):
 start=time.time();D=P/'data'/ds/('seed%d'%seed);dest=D/'CPU_PROBE';dest.mkdir(exist_ok=True)
 if (dest/'READY.json').exists():return
 with np.load(D/'DESCRIPTORS.npz',allow_pickle=False) as z:d={k:z[k] for k in z.files}
 # The legacy citation schedule stores2N negative edges, while vendor train
 # indexes only columns0..N-1 with its N-positive permutation. Frozen inference
 # used that same consumed prefix; retain the full descriptor as source evidence.
 consumed=len(d['train_positive'])
 if len(d['train_negative'])>consumed:
  d['train_negative']=d['train_negative'][:consumed]
  d['train_negative_features']=d['train_negative_features'][:consumed]
 tp,tn=d['train_positive'],d['train_negative'];vp,vn=d['valid_positive'],d['valid_negative'];nnode=int(max(tp.max(),tn.max(),vp.max(),vn.max()))+1
 # Use a fixed large node radix, shared across all seeds; canonical duplicate
 # candidate IDs cannot cross folds even when repeated in the schedule.
 radix=1000000000
 train_ids=np.r_[tp.min(1).astype(np.int64)*radix+tp.max(1),tn.min(1).astype(np.int64)*radix+tn.max(1)]
 valid_ids=np.r_[vp.reshape(-1,2).min(1).astype(np.int64)*radix+vp.reshape(-1,2).max(1),vn.reshape(-1,2).min(1).astype(np.int64)*radix+vn.reshape(-1,2).max(1)]
 heads=d.get('train_heads');nh=d.get('train_negative_heads');vh=d.get('valid_heads');vnh=d.get('valid_negative_heads')
 # Symmetric HGB r2 contains both orientations of a training fact. Head-only
 # folds would put identical undirected candidates in different folds. Use
 # canonical fact identity there; LastFM's directed single-head queries remain
 # source-grouped without splitting a repeated candidate.
 group_heads=np.r_[heads,nh] if heads is not None and ds!='hgb_pubmed' else None
 folds=fold_ids(np.r_[tp,tn],radix,group_heads)
 identity_order=np.argsort(train_ids,kind='stable');duplicate=np.diff(train_ids[identity_order])==0
 assert np.all(np.diff(folds[identity_order])[duplicate]==0),'Repeated candidate crossed probe folds'
 ztrain=np.r_[d['train_positive_features'].reshape(-1,12)[:,:11],d['train_negative_features'].reshape(-1,12)[:,:11]].astype(np.float64)
 zvalid=np.r_[d['valid_positive_features'].reshape(-1,12)[:,:11],d['valid_negative_features'].reshape(-1,12)[:,:11]].astype(np.float64)
 ts=[];vs=[]
 for arm in ['M01','M11']:
  with np.load(D/(arm+'_TRAIN_SCORES.npz'),allow_pickle=False) as z:ts.append(np.r_[z['positive'],z['negative']])
  with np.load(D/(arm+'_VALID_ORIGINAL.npz'),allow_pickle=False) as z:vs.append(np.r_[z['positive'].reshape(-1),z['negative'].ravel()])
 scores=np.stack(ts,1).astype(np.float64);valid=np.stack(vs,1).astype(np.float64);y=np.r_[np.ones(len(tp)),np.zeros(len(tn))]
 learned=METHODS[3:];oof={k:np.empty(len(y)) for k in learned};oof['FIXED_MEAN']=np.empty(len(y));pred={};models=[];warnings_seen=[]
 for fold in list(range(3))+['all']:
  fit=np.ones(len(y),bool) if fold=='all' else folds!=fold;hold=np.zeros(len(y),bool) if fold=='all' else folds==fold
  test_scores=valid if fold=='all' else scores[hold];test_z=zvalid if fold=='all' else ztrain[hold]
  sx,sv=normalize(scores[fit],test_scores);zx,zv=normalize(ztrain[fit],test_z)
  idsfit=train_ids[fit];idstest=valid_ids if fold=='all' else train_ids[hold]
  if fold=='all':pred['FIXED_MEAN']=sv.mean(1)
  else:oof['FIXED_MEAN'][hold]=sv.mean(1)
  for kind in learned:
   za,zb=zx,zv
   if kind=='PERMUTED_STATE_CONTROL':za=permute_state(zx,idsfit,20261066+seed);zb=permute_state(zv,idstest,20261166+seed)
   X=features(sx,za,kind);V=features(sv,zb,kind)
   estimator=LogisticRegression(C=1.,solver='lbfgs',max_iter=100,tol=1e-4)
   with warnings.catch_warnings(record=True) as ws:
    warnings.simplefilter('always');estimator.fit(X,y[fit])
   warnings_seen.extend(str(w.message) for w in ws)
   values=estimator.decision_function(V)
   if fold=='all':pred[kind]=values
   else:oof[kind][hold]=values
   models.append(dict(method=kind,fold=fold,n_train=int(fit.sum()),parameters=int(X.shape[1]+1),iterations=estimator.n_iter_.tolist(),coefficients=estimator.coef_.tolist(),intercept=estimator.intercept_.tolist()))
  write(dest/'PROGRESS.json',dict(state='CPU_DIAGNOSTIC_FIT',completed_fold=fold,seconds=time.time()-start,neural_training=0,test_opened=False))
 pred['HEAD_ONLY']=valid[:,0];pred['FULL']=valid[:,1];oof['HEAD_ONLY']=scores[:,0];oof['FULL']=scores[:,1]
 metrics={};valid_q={};ids=None
 train_metrics={}
 for name in METHODS:
  p=pred[name][:len(vp)];n=pred[name][len(vp):].reshape(vn.shape[:-1]);mm,qq,ids=metric(p,n,ds,vh,vnh);metrics[name]=mm;valid_q[name]=qq
  # Citation training follows its original one-negative-per-positive epoch20
  # fitting schedule, not a newly sampled validation-style candidate set.
  ntr=oof[name][len(tp):];ntr=ntr[:,None] if ds not in ['collab','hgb_pubmed','lastfm'] else ntr
  tm,_,_=metric(oof[name][:len(tp)],ntr,ds,heads,nh);train_metrics[name]=tm
 np.savez_compressed(dest/'VALID_SCORES.npz',**pred)
 np.savez_compressed(dest/'VALID_QUERY_CONTRIBUTIONS.npz',query_ids=ids,**valid_q)
 # Can label-blind observable query states predict which model helps? Only
 # CPU diagnostic is OOF. This classifier never sets validation fusion weights.
 ntr=scores[len(tp):,0];ntr=ntr[:,None] if ds in ['cora','citeseer','pubmed'] else ntr
 nz=d['train_negative_features'][:,:11];nz=nz[:,None,:] if ds in ['cora','citeseer','pubmed'] else nz
 qx,qids=query_x(scores[:len(tp),0],ntr,d['train_positive_features'][:,:11],nz,ds,heads,nh)
 _,a,qid0=metric(scores[:len(tp),0],ntr,ds,heads,nh)
 nt1=scores[len(tp):,1];nt1=nt1[:,None] if ds in ['cora','citeseer','pubmed'] else nt1
 _,b,_=metric(scores[:len(tp),1],nt1,ds,heads,nh);delta=b-a;active=np.abs(delta)>1e-12;target=(delta>0).astype(int)
 qfold=fold_ids(tp,radix) if heads is None else fold_ids(tp[:len(qids)],radix,heads=qids)
 nv=valid[len(vp):,0].reshape(vn.shape[:-1]);vx,vid=query_x(valid[:len(vp),0],nv,d['valid_positive_features'][:,:11],d['valid_negative_features'][...,:11],ds,vh,vnh)
 vd=valid_q['FULL']-valid_q['HEAD_ONLY'];va=np.abs(vd)>1e-12;vt=(vd>0).astype(int)
 diagnostics=dict(train_active=int(active.sum()),train_queries=len(delta),valid_active=int(va.sum()),valid_queries=len(vd),input='label-blind reference-model top candidate and candidate-state mean; no true-label chosen feature',status='INSUFFICIENT_ACTIVE_TRAIN_QUERIES')
 if active.sum()>=12 and len(np.unique(target[active]))==2:
  qout=np.full(len(delta),np.nan)
  for fold in range(3):
   fit=(qfold!=fold)&active;hold=(qfold==fold)&active
   if len(np.unique(target[fit]))<2:continue
   X,V=normalize(qx[fit],qx[hold]);clf=LogisticRegression(C=1.,solver='lbfgs',max_iter=100,class_weight='balanced');clf.fit(X,target[fit]);qout[hold]=clf.predict_proba(V)[:,1]
  use=active&np.isfinite(qout);X,V=normalize(qx[active],vx);clf=LogisticRegression(C=1.,solver='lbfgs',max_iter=100,class_weight='balanced');clf.fit(X,target[active]);valprob=clf.predict_proba(V)[:,1]
  diagnostics.update(status='FITTED_CPU_ONLY',oof_auc=float(roc_auc_score(target[use],qout[use])) if len(np.unique(target[use]))==2 else None,
   validation_auc=float(roc_auc_score(vt[va],valprob[va])) if len(np.unique(vt[va]))==2 else None,
   validation_accuracy=float(((valprob[va]>=.5)==vt[va]).mean()) if va.any() else None)
 # Response redundancy is an information diagnostic, never a causal assertion.
 response=np.r_[d['train_positive_features'][:,11],d['train_negative_features'][:,11]].astype(float);ridge_oof=np.empty(len(response))
 for fold in range(3):
  f=folds!=fold;h=~f;X,V=normalize(ztrain[f],ztrain[h]);ridge=Ridge(alpha=1.);ridge.fit(X,response[f]);ridge_oof[h]=ridge.predict(V)
 info=dict(response_variance=float(np.var(response)),oof_r2=float(1-((response-ridge_oof)**2).sum()/max(((response-response.mean())**2).sum(),1e-12)),
  residual_variance_fraction=float(np.var(response-ridge_oof)/max(np.var(response),1e-12)),fit='train-only ridge,3candidate/source grouped folds, common structural features+cosine')
 write(dest/'RESULT.json',dict(dataset=ds,seed=seed,methods=metrics,training_oof_metrics=train_metrics,benefit_predictability=diagnostics,response_redundancy=info,
  models=models,warnings=sorted(set(warnings_seen)),seconds=time.time()-start,neural_training=0,validation_labels_used_for_fitting=False,
  crossfit_scope='CPU probe only; frozen host was trained on these training labels',fold_identity='canonical candidate/fact for citation,collab,HGB; source-grouped LastFM',test_opened=False))
 write(dest/'READY.json',dict(state='COMPLETE',seconds=time.time()-start,neural_training=0,test_opened=False))

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--dataset');ap.add_argument('--seed',type=int);z=ap.parse_args();run(z.dataset,z.seed)
