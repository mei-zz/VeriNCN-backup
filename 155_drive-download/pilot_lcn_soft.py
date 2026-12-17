"""Soft diversity-weighted LCN: lambda_q = 1 - max bucket fraction."""
import os, json
import numpy as np, scipy.sparse as sp
HERE=os.path.dirname(os.path.abspath(__file__)); SNAP=os.path.dirname(HERE)
DATA=os.path.join(SNAP,'DATASETS','citation'); RUNS=os.path.join(HERE,'resp_hn_runs')
def load(ds):
    z=np.load(os.path.join(DATA,ds+'.npz')); return {k:z[k] for k in ('x','train','valid_pos','valid_neg')}
def cn_of(pairs,ds):
    a=load(ds); n=len(a['x']); tr=np.asarray(a['train'])
    g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; g.sort_indices()
    CN=(g@g).tocsr(); p=np.asarray(pairs).reshape(-1,2); return np.asarray(CN[p[:,0],p[:,1]]).ravel()
def metrics(pos,neg):
    ranks=1+(neg>pos[:,None]).sum(1)+0.5*(neg==pos[:,None]).sum(1)
    s=np.r_[pos,neg.ravel()].astype(np.float64); y=np.r_[np.ones(len(pos)),np.zeros(neg.size)]
    o=np.argsort(s); sl=y[o][::-1]; tp=np.cumsum(sl); ap=float((tp/np.arange(1,len(s)+1)*sl).sum()/y.sum())
    srt=np.argsort(s); rk=np.empty(len(s)); rk[srt]=np.arange(1,len(s)+1); auc=float((rk[y==1].sum()-len(pos)*(len(pos)+1)/2)/(len(pos)*neg.size))
    return dict(mrr=float((1/ranks).mean()),ap=ap,auc=auc)
def apply(pos,neg,cn_pos,cn_neg,power,gate):
    q,k=neg.shape; pp=pos.copy(); nn=neg.copy(); ds_=[]
    for i in range(q):
        s=np.r_[pos[i],neg[i]]; c=np.r_[cn_pos[i],cn_neg[i]]
        counts=[]
        for b in [0,1,2]:
            m=(c>=2) if b==2 else (c==b); counts.append(int(m.sum()))
        d=1.0-max(counts)/len(c) if len(c) else 0.0
        lam=(d**power) if gate else 1.0
        if lam<1e-6: continue
        for b in [0,1,2]:
            m=(c>=2) if b==2 else (c==b)
            if m.sum()<2: continue
            s[m]=s[m]-lam*s[m].mean()
        pp[i]=s[0]; nn[i]=s[1:]
    return pp,nn
def run(ds,arm,seed,pool,power,gate):
    z=np.load(os.path.join(RUNS,ds,arm+'_a3','seed%d'%seed,'scores.npz'))
    pos=z['random_pos' if pool=='random' else ('hard_pos' if pool=='hard' else 'strata_pos')].astype(np.float64)
    neg=z['random_neg' if pool=='random' else ('hard_neg' if pool=='hard' else 'strata_neg')].astype(np.float64)
    a=load(ds); vp=np.asarray(a['valid_pos']).reshape(-1,2)
    if pool=='random': npairs=np.asarray(a['valid_neg']).reshape(-1,2)
    elif pool=='hard': npairs=np.load(os.path.join(HERE,'hard_pool_%s.npz'%ds),allow_pickle=True)['negative'].reshape(-1,2)
    else: npairs=np.load(os.path.join(HERE,'strata_pool_%s.npz'%ds),allow_pickle=True)['negative'].reshape(-1,2)
    q,k=neg.shape; cp=cn_of(vp,ds); cn=cn_of(npairs,ds).reshape(q,k)
    raw=metrics(pos,neg); pp,nn=apply(pos,neg,cp,cn,power,gate); adj=metrics(pp,nn)
    return raw,adj
for power in [0.5,1.0,2.0]:
  for gate in [True,False]:
    print('\nPOWER',power,'GATE',gate)
    for ds in ['citeseer','cora']:
      for pool in ['random','hard','strata']:
        for arm in ['M0','RESP_SET','RAW_SET']:
          raws=[]; adjs=[]
          for s in [0,1,2]:
            r,a=run(ds,arm,s,pool,power,gate); raws.append(r); adjs.append(a)
          print(ds,pool,arm,'raw %.4f adj %.4f dMRR %+.4f dAP %+.4f dAUC %+.4f'%(
            np.mean([x['mrr'] for x in raws]),np.mean([x['mrr'] for x in adjs]),
            np.mean([a['mrr']-r['mrr'] for a,r in zip(adjs,raws)]),
            np.mean([a['ap']-r['ap'] for a,r in zip(adjs,raws)]),
            np.mean([a['auc']-r['auc'] for a,r in zip(adjs,raws)])))
