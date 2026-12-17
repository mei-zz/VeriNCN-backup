import os, json, numpy as np
from ablate_final_6ds import graph, vals, pq
HERE=os.path.dirname(os.path.abspath(__file__)); RUNS=os.path.join(HERE,'resp_hn_runs')
def rd(ds):
    for s in ['M0_mix','M0_mix6']:
        d=os.path.join(RUNS,ds,s)
        if os.path.isdir(d): return d
alphas=[0,.005,.01,.02,.05,.1,.2,.5]
out=[]
for ds in ['citeseer','cora','pubmed','amazon_photo','amazon_computers']:
    a,CN=graph(ds); cp=vals(CN,np.asarray(a['valid_pos']).reshape(-1,2)); d0=rd(ds)
    if not d0: continue
    for pool in ['A_10_6_4','B_5_5_10','D_random2hop']:
        p=os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool)); 
        if not os.path.exists(p): continue
        cn=vals(CN,np.load(p,allow_pickle=True)['negative'].reshape(-1,2)).reshape(len(cp),20)
        for seed in [0,1,2]:
            sp=os.path.join(d0,'seed%d'%seed,'scores.npz')
            if not os.path.exists(sp): continue
            z=np.load(sp); pos=z['mix_%s_pos'%pool].astype(float); neg=z['mix_%s_neg'%pool].astype(float)
            raw=pq(pos,neg)['mrr']; best=None
            for only2 in [False,True]:
                for al in alphas:
                    add=al*np.log1p(cn.astype(float))
                    if only2: add=add*(cn>=2)
                    pp=pos+al*np.log1p(cp.astype(float)) if not only2 else pos+al*np.log1p(cp.astype(float))*(cp>=2)
                    nn=neg+add; m=pq(pp,nn)['mrr']
                    if best is None or m>best[0]: best=(m,al,only2)
            out.append(dict(dataset=ds,pool=pool,seed=seed,raw=raw,best=best[0],alpha=best[1],only2=best[2]))
            print('%-17s %-12s s%d raw %.4f best %.4f a=%.3f only2=%s'%(ds,pool,seed,raw,best[0],best[1],best[2]),flush=True)
json.dump(out,open(os.path.join(HERE,'CN_REFINE_DIAG.json'),'w'),indent=2)
