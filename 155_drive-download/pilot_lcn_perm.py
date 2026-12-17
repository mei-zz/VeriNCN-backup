"""Bucket-permutation control for LCN at tau=0.15."""
import os, json
import numpy as np, scipy.sparse as sp
HERE=os.path.dirname(os.path.abspath(__file__)); SNAP=os.path.dirname(HERE)
DATA=os.path.join(SNAP,'DATASETS','citation'); RUNS=os.path.join(HERE,'resp_hn_runs')
def load(ds):
    z=np.load(os.path.join(DATA,ds+'.npz')); return {k:z[k] for k in ('x','train','valid_pos','valid_neg')}
def graph(ds):
    a=load(ds); n=len(a['x']); tr=np.asarray(a['train'])
    g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; g.sort_indices()
    return a,(g@g).tocsr()
def vals(M,p):
    p=np.asarray(p).reshape(-1,2); return np.asarray(M[p[:,0],p[:,1]]).ravel().astype(np.float64)
def metrics(pos,neg):
    ranks=1+(neg>pos[:,None]).sum(1)+0.5*(neg==pos[:,None]).sum(1)
    return dict(mrr=float((1/ranks).mean()))
def lcn(pos,neg,cp,cn,tau,perm=False,seed=0):
    q,k=neg.shape; pp=pos.copy(); nn=neg.copy(); rng=np.random.RandomState(seed)
    for i in range(q):
        s=np.r_[pos[i],neg[i]]; c=np.r_[cp[i],cn[i]]
        if perm: c=rng.permutation(c)
        counts=[int(((c>=2) if b==2 else (c==b)).sum()) for b in [0,1,2]]
        d=1-max(counts)/len(c); lam=d if d>=tau else 0
        if lam<1e-8: continue
        for b in [0,1,2]:
            m=(c>=2) if b==2 else (c==b)
            if m.sum()<2: continue
            s[m]=s[m]-lam*s[m].mean()
        pp[i]=s[0]; nn[i]=s[1:]
    return pp,nn
for ds in ['citeseer','cora']:
    a,CN=graph(ds); vp=np.asarray(a['valid_pos']).reshape(-1,2)
    for arm in ['M0','RAW_SET']:
        for pool in ['A_10_6_4','D_random2hop']:
            raw=[]; adj=[]; perm=[]
            for seed in [0,1,2]:
                z=np.load(os.path.join(RUNS,ds,arm+'_mix','seed%d'%seed,'scores.npz'))
                pos=z['mix_%s_pos'%pool].astype(np.float64); neg=z['mix_%s_neg'%pool].astype(np.float64)
                npairs=np.load(os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool)),allow_pickle=True)['negative'].reshape(-1,2)
                cp=vals(CN,vp); cn=vals(CN,npairs).reshape(len(vp),20)
                raw.append(metrics(pos,neg)['mrr'])
                pp,nn=lcn(pos,neg,cp,cn,.15); adj.append(metrics(pp,nn)['mrr'])
                pp,nn=lcn(pos,neg,cp,cn,.15,True,20261022+seed); perm.append(metrics(pp,nn)['mrr'])
            print(ds,arm,pool,'raw %.4f lcn %.4f perm %.4f'%(np.mean(raw),np.mean(adj),np.mean(perm)))
