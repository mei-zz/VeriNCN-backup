"""HYPER-L3 pilot with validation-fitted HPRA+lambda*L3 fusion."""
import argparse, gzip, json, time
from pathlib import Path
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import svds
HERE=Path(__file__).resolve().parent;DATA=HERE/'data'
def load_ints(p):
    with gzip.open(p,'rt') as f:return np.array([int(x) for x in f],np.int64)
def load_events(name):
    nv=load_ints(DATA/f'{name}-nverts.txt.gz');flat=load_ints(DATA/f'{name}-simplices.txt.gz');tm=load_ints(DATA/f'{name}-times.txt.gz')
    off=np.r_[0,np.cumsum(nv)];ev=[flat[off[i]:off[i+1]] for i in range(len(nv))];nodes=np.unique(flat);mp={int(v):i for i,v in enumerate(nodes)}
    ev=[np.array([mp[int(v)] for v in e],np.int64) for e in ev];order=np.argsort(tm,kind='stable');return [ev[i] for i in order],tm[order],len(nodes)
def make_queries(events,good,rng,neg):
    qs=[]
    for e in events:
        if not np.all(good[e]):continue
        kk=len(e);hold=int(rng.randint(kk));v=int(e[hold]);S=np.delete(e,hold);cand=[v];seen=set(int(x) for x in e)
        while len(cand)<neg+1:
            x=int(rng.randint(len(good)))
            if good[x] and x not in seen and x not in cand:cand.append(x)
        qs.append((S,np.array(cand,np.int64),kk))
    return qs
def score_queries(qs,X,m,A,W,deg):
    out={q:[] for q in ['L3','PAIR','CN','HPRA']};sizes=[]
    for S,cand,kk in qs:
        sc={q:[] for q in out}
        for v in cand:
            e=np.r_[S,v];xs=X[e];tot=xs.sum(0);vals=[]
            for j,i in enumerate(e):
                mb=(tot-xs[j])/max(len(e)-1,1);mb=mb/max(np.linalg.norm(mb),1e-12);vals.append(float(xs[j]@(mb-m[i])))
            sc['L3'].append(float(np.mean(vals)));sc['PAIR'].append(float(np.mean(X[v]@X[S].T)))
            cn=[];hp=[]
            for i in S:
                cn.append(float(A[v,i])/np.sqrt(max(deg[v]*deg[i],1e-12)));hp.append(float(W[v,i]))
            sc['CN'].append(float(np.mean(cn)));sc['HPRA'].append(float(np.sum(hp)))
        for q in out:out[q].append(np.array(sc[q]))
        sizes.append(kk)
    return out,np.array(sizes)
def mrr_of(scores):
    mr=[]
    for sc in scores:
        t=sc[0];n=sc[1:];r=1+(n>t).sum()+.5*(n==t).sum();mr.append(1/r)
    return float(np.mean(mr)),len(mr)
def z(a):return (a-a.mean())/(a.std()+1e-12)
def fused_mrr(res,base,extra,lam):
    ss=[]
    for b,e in zip(res[base],res[extra]):ss.append(z(b)+lam*z(e))
    return mrr_of(ss)[0]
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--dataset',required=True);ap.add_argument('--seed',type=int,default=0);ap.add_argument('--dim',type=int,default=64);ap.add_argument('--neg',type=int,default=20);ap.add_argument('--out',default='');z0=ap.parse_args();t0=time.time()
    ev,tm,N=load_events(z0.dataset);keep=np.array([len(e)>=2 for e in ev]);ev=[e for e,k in zip(ev,keep) if k];tm=tm[keep]
    q1,q2=np.quantile(tm,[.70,.85]);train=[e for e,t in zip(ev,tm) if t<=q1];val=[e for e,t in zip(ev,tm) if q1<t<=q2];test=[e for e,t in zip(ev,tm) if t>q2]
    rows=[];cols=[]
    for j,e in enumerate(train):
        for v in e:rows.append(v);cols.append(j)
    B=sp.csr_matrix((np.ones(len(rows),np.float32),(rows,cols)),shape=(N,len(train)));deg=np.asarray(B.sum(1)).ravel();sizes=np.array([len(e) for e in train],np.float32);good=deg>0
    k=min(z0.dim,min(B.shape)-1);U,S,Vt=svds(B,k=k,which='LM');X=(U*np.sqrt(np.maximum(S,1e-12))).astype(np.float32);X/=np.maximum(np.linalg.norm(X,axis=1,keepdims=True),1e-12)
    Binv=sp.diags((1.0/np.maximum(sizes-1,1)).astype(np.float32));Sh=B.T@X;ctx=B@Sh-deg[:,None]*X;den=np.asarray(B@((sizes-1)[:,None])).ravel();m=np.divide(ctx,np.maximum(den,1)[:,None]).astype(np.float32);m/=np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-12)
    A=(B@B.T).toarray();W=(B@Binv@B.T).toarray()
    rv=np.random.RandomState(20261023+z0.seed);rt=np.random.RandomState(20261024+z0.seed)
    qv=make_queries(val,good,rv,z0.neg);qt=make_queries(test,good,rt,z0.neg)
    sv,szv=score_queries(qv,X,m,A,W,deg);st,szt=score_queries(qt,X,m,A,W,deg)
    out={'meta':dict(dataset=z0.dataset,nodes=N,train_events=len(train),val_events=len(val),test_events=len(test),val_queries=len(qv),test_queries=len(qt),dim=int(k),neg=z0.neg,seed=z0.seed),'val':{},'test':{},'fusion':{}}
    for q in st:
        out['val'][q]=dict(mrr=mrr_of(sv[q])[0],n=mrr_of(sv[q])[1]);out['test'][q]=dict(mrr=mrr_of(st[q])[0],n=mrr_of(st[q])[1])
    lams=[0,.05,.1,.2,.3,.5,.75,1.,1.5,2.]
    for extra in ['L3','PAIR']:
        vals=[fused_mrr(sv,'HPRA',extra,l) for l in lams];best=lams[int(np.argmax(vals))];out['fusion'][extra]=dict(best_lambda=best,val_mrr=max(vals),test_mrr=fused_mrr(st,'HPRA',extra,best),test_mrr_lambda0=fused_mrr(st,'HPRA',extra,0),grid=dict(zip(map(str,lams),vals)))
    out['seconds']=time.time()-t0;print(json.dumps(out,indent=2));p=Path(z0.out) if z0.out else HERE/'results'/(z0.dataset+'_fusion.json');p.parent.mkdir(exist_ok=True);p.write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
