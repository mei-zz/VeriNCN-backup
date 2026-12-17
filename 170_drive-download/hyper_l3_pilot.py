"""Zero-training HYPER-L3 pilot on ScHoLP temporal hypergraphs.

For each test hyperedge, hold out one member; rank the true member against
uniform negatives using set-level context contrast vs raw/structural controls.
All embeddings and contexts are fit on the training prefix only.
"""
import argparse, gzip, json, os, time
from pathlib import Path
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import svds

HERE=Path(__file__).resolve().parent;DATA=HERE/'data'

def load_ints(path):
    with gzip.open(path,'rt') as f:return np.array([int(x) for x in f],np.int64)

def load_events(name):
    nv=load_ints(DATA/f'{name}-nverts.txt.gz');flat=load_ints(DATA/f'{name}-simplices.txt.gz');tm=load_ints(DATA/f'{name}-times.txt.gz')
    off=np.r_[0,np.cumsum(nv)];ev=[flat[off[i]:off[i+1]] for i in range(len(nv))]
    assert len(ev)==len(tm)
    nodes=np.unique(flat);mp={int(v):i for i,v in enumerate(nodes)}
    ev=[np.array([mp[int(v)] for v in e],np.int64) for e in ev]
    # stable chronological order
    order=np.argsort(tm,kind='stable');ev=[ev[i] for i in order];tm=tm[order]
    return ev,tm,len(nodes)

def build(name,seed,dim,neg,split):
    ev,tm,N=load_events(name)
    keep=np.array([len(e)>=2 for e in ev]);ev=[e for e,k in zip(ev,keep) if k];tm=tm[keep]
    q1,q2=np.quantile(tm,[split[0],split[1]])
    train=[e for e,t in zip(ev,tm) if t<=q1];test=[e for e,t in zip(ev,tm) if t>q2]
    # training incidence
    rows=[];cols=[]
    for j,e in enumerate(train):
        for v in e:rows.append(v);cols.append(j)
    B=sp.csr_matrix((np.ones(len(rows),np.float32),(rows,cols)),shape=(N,len(train)))
    deg=np.asarray(B.sum(1)).ravel();sizes=np.array([len(e) for e in train],np.float32)
    good=deg>0
    # SVD node embeddings from incidence
    k=min(dim,min(B.shape)-1)
    if k<2:
        X=np.zeros((N,2),np.float32)
    else:
        U,S,Vt=svds(B,k=k,which='LM');X=(U*np.sqrt(np.maximum(S,1e-12))).astype(np.float32)
    X/=np.maximum(np.linalg.norm(X,axis=1,keepdims=True),1e-12)
    # hypergraph context m_i = mean of other members in training hyperedges
    Binv=sp.diags((1.0/np.maximum(sizes-1,1)).astype(np.float32))
    S_h=B.T@X                       # M x d member sums
    ctx=B@S_h                       # N x d sum over hyperedges containing i
    ctx=ctx-deg[:,None]*X          # subtract self
    den=np.asarray(B@((sizes-1)[:,None])).ravel()
    m=np.divide(ctx,np.maximum(den,1)[:,None]).astype(np.float32)
    m/=np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-12)
    # structural matrices
    A=(B@B.T).toarray()             # co-membership counts
    W=(B@Binv@B.T).toarray()        # HPRA-like resource allocation
    rng=np.random.RandomState(20261023+seed)
    queries=[]
    for qi,e in enumerate(test):
        if not np.all(good[e]):continue
        kk=len(e);hold=int(rng.randint(kk));v=int(e[hold]);S=np.delete(e,hold)
        cand=[v];seen=set(int(x) for x in e)
        tries=0
        while len(cand)<neg+1 and tries<10000:
            x=int(rng.randint(N));tries+=1
            if good[x] and x not in seen and x not in cand:cand.append(x)
        if len(cand)<neg+1:continue
        queries.append((S,np.array(cand,np.int64),kk))
    # scores per candidate
    def l3(e):
        xs=X[e];tot=xs.sum(0);vals=[]
        for j,i in enumerate(e):
            mb=(tot-xs[j])/max(len(e)-1,1);mb=mb/max(np.linalg.norm(mb),1e-12)
            vals.append(float(xs[j]@(mb-m[i])))
        return float(np.mean(vals))
    def scores(S,cand,perm=None):
        mm=m if perm is None else m[perm]
        out={q:[] for q in ['L3','PAIR','CN','HPRA','RAND']}
        for v in cand:
            e=np.r_[S,v];xs=X[e];tot=xs.sum(0);vals=[]
            for j,i in enumerate(e):
                mb=(tot-xs[j])/max(len(e)-1,1);mb=mb/max(np.linalg.norm(mb),1e-12)
                vals.append(float(xs[j]@(mb-mm[i])))
            out['L3'].append(float(np.mean(vals)))
            out['PAIR'].append(float(np.mean(X[v]@X[S].T)))
            cn=[];hp=[]
            for i in S:
                cn.append(float(A[v,i])/np.sqrt(max(deg[v]*deg[i],1e-12)));hp.append(float(W[v,i]))
            out['CN'].append(float(np.mean(cn)));out['HPRA'].append(float(np.sum(hp)));out['RAND'].append(float(rng.rand()))
        return {q:np.array(x) for q,x in out.items()}
    perm=rng.permutation(N)
    res={q:[] for q in ['L3','PAIR','CN','HPRA','RAND','L3SHUF']};sizes_q=[]
    for S,cand,kk in queries:
        sc=scores(S,cand);sh=scores(S,cand,perm)['L3']
        for q in ['L3','PAIR','CN','HPRA','RAND']:res[q].append(sc[q])
        res['L3SHUF'].append(sh);sizes_q.append(kk)
    meta=dict(dataset=name,nodes=N,train_events=len(train),test_events=len(test),queries=len(queries),train_cut=float(q1),test_cut=float(q2),dim=int(k),neg=neg,seed=seed,split=list(split))
    return res,np.array(sizes_q),meta

def rank_metrics(scores,sizes):
    # scores: list of arrays, first is true candidate
    out={}
    mr=[];h1=[];h5=[]
    for sc in scores:
        true=sc[0];neg=sc[1:];rank=1+(neg>true).sum()+.5*(neg==true).sum();mr.append(1/rank);h1.append(rank<=1);h5.append(rank<=5)
    mr=np.array(mr);h1=np.array(h1);h5=np.array(h5)
    out['all']=dict(n=len(mr),mrr=float(mr.mean()),hits1=float(h1.mean()),hits5=float(h5.mean()))
    for lo,hi,label in [(2,2,'k2'),(3,3,'k3'),(4,99,'k4p')]:
        m=(sizes>=lo)&(sizes<=hi)
        if m.any():out[label]=dict(n=int(m.sum()),mrr=float(mr[m].mean()),hits1=float(h1[m].mean()),hits5=float(h5[m].mean()))
    return out

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--dataset',required=True);ap.add_argument('--seed',type=int,default=0);ap.add_argument('--dim',type=int,default=64);ap.add_argument('--neg',type=int,default=20);ap.add_argument('--train-q',type=float,default=.70);ap.add_argument('--test-q',type=float,default=.85);ap.add_argument('--out',default='');z=ap.parse_args()
    start=time.time();res,sizes,meta=build(z.dataset,z.seed,z.dim,z.neg,(z.train_q,z.test_q));print(json.dumps(meta),flush=True)
    summary={q:rank_metrics(res[q],sizes) for q in res}
    out=dict(meta=meta,summary=summary,seconds=time.time()-start)
    print(json.dumps(out,indent=2),flush=True)
    p=Path(z.out) if z.out else HERE/'results'/(z.dataset+'.json');p.parent.mkdir(exist_ok=True);p.write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
