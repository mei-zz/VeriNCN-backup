import os, numpy as np
from ablate_final_6ds import graph, vals, pq, buckets
HERE=os.path.dirname(os.path.abspath(__file__)); EXT=os.path.join(HERE,'external_runs'); RUNS=os.path.join(HERE,'resp_hn_runs')
def cdf(s,c,refs):
    u=np.empty_like(s,dtype=float)
    for b in [0,1,2]:
        m=(c>=2) if b==2 else (c==b)
        arr=refs.get(b); x=s[m]
        if arr is None or len(arr)==0: u[m]=x; continue
        lo=np.searchsorted(arr,x,'left'); hi=np.searchsorted(arr,x,'right'); u[m]=(lo+hi)/2/len(arr)
    return u
def logit(u):
    u=np.clip(u,1e-4,1-1e-4); return np.log(u/(1-u))
def lr(pos,neg,cp,cn):
    q=neg.shape[0]; pp=pos.copy(); nn=neg.copy(); fold=np.arange(q)%5
    for f in range(5):
        cal=np.where(fold!=f)[0]; te=np.where(fold==f)[0]
        pref={b:[] for b in [0,1,2]}; nref={b:[] for b in [0,1,2]}
        for i in cal:
            c=buckets(np.r_[cp[i],cn[i]]); s=np.r_[pos[i],neg[i]]
            for b in [0,1,2]:
                m=(c>=2) if b==2 else (c==b)
                if m.any(): pref[b].extend(s[m][:1].tolist()); nref[b].extend(s[m][1:].tolist())
        pref={b:np.sort(v) for b,v in pref.items()}; nref={b:np.sort(v) for b,v in nref.items()}
        for i in te:
            c=buckets(np.r_[cp[i],cn[i]]); s=np.r_[pos[i],neg[i]]
            u=logit(cdf(s,c,pref))-logit(cdf(s,c,nref)); pp[i]=u[0]; nn[i]=u[1:]
    return pq(pp,nn)
for ds in ['coauthor_physics','amazon_photo','citeseer']:
    a,CN=graph(ds); cp=vals(CN,np.asarray(a['valid_pos']).reshape(-1,2)); 
    d0=os.path.join(EXT,ds,'GCN_DOT') if os.path.isdir(os.path.join(EXT,ds,'GCN_DOT')) else None
    for pool in ['A_10_6_4','B_5_5_10','D_random2hop']:
        p=os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool));
        if not os.path.exists(p): continue
        cn=vals(CN,np.load(p,allow_pickle=True)['negative'].reshape(-1,2)).reshape(len(cp),20)
        sp=os.path.join(d0,'seed0','scores.npz') if d0 else None
        if sp and os.path.exists(sp):
            z=np.load(sp); pos=z['mix_%s_pos'%pool].astype(float); neg=z['mix_%s_neg'%pool].astype(float)
            print(ds,pool,'GCN raw %.4f LR %.4f'%(pq(pos,neg)['mrr'],lr(pos,neg,cp,cn)['mrr']),flush=True)
