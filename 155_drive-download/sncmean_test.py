import os, numpy as np, sys
sys.path.insert(0,'/home/ubuntu/research/PAPER_INNOVATION_SNAPSHOT-2/experiments')
from ablate_final_6ds import graph, vals, pq, refs_from, cdf_u, crossfit_cdf, crossfit_means, diversity, buckets, DSETS
HERE='/home/ubuntu/research/PAPER_INNOVATION_SNAPSHOT-2/experiments'; RUNS=os.path.join(HERE,'resp_hn_runs')
def rd(ds):
    for s in ['M0_mix','M0_mix6']:
        d=os.path.join(RUNS,ds,s)
        if os.path.isdir(d): return d
def snc_mean(pos,neg,cp,cn):
    q=neg.shape[0]; pp=pos.copy(); nn=neg.copy(); fold=np.arange(q)%5
    for f in range(5):
        cal=np.where(fold!=f)[0]; te=np.where(fold==f)[0]
        acc={b:[] for b in [0,1,2]}
        for i in cal:
            s=neg[i]; c=buckets(cn[i])
            for b in [0,1,2]:
                m=(c>=2) if b==2 else (c==b); acc[b].extend(s[m].tolist())
        off={b:(float(np.mean(v)) if v else 0.0) for b,v in acc.items()}
        for i in te:
            s=np.r_[pos[i],neg[i]]; c=buckets(np.r_[cp[i],cn[i]])
            if diversity(c)<.2: continue
            for b in [0,1,2]:
                m=(c>=2) if b==2 else (c==b); s[m]=s[m]-off[b]
            pp[i]=s[0]; nn[i]=s[1:]
    return pp,nn
for ds in ['citeseer','cora','pubmed','amazon_photo','coauthor_cs']:
    a,CN=graph(ds); vp=np.asarray(a['valid_pos']).reshape(-1,2); cp=vals(CN,vp); d0=rd(ds)
    if not d0: continue
    for pool in ['A_10_6_4','B_5_5_10','D_random2hop']:
        p=os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool))
        if not os.path.exists(p): continue
        cn=vals(CN,np.load(p,allow_pickle=True)['negative'].reshape(-1,2)).reshape(len(vp),20)
        rr=[]; ss=[]; cc=[]; sm=[]
        for seed in [0,1,2,3,4]:
            sp=os.path.join(d0,'seed%d'%seed,'scores.npz')
            if not os.path.exists(sp): continue
            z=np.load(sp); pos=z['mix_%s_pos'%pool].astype(float); neg=z['mix_%s_neg'%pool].astype(float)
            rr.append(pq(pos,neg)['mrr'])
            pp,nn=crossfit_means(pos,neg,cp,cn); ss.append(pq(pp,nn)['mrr'])
            pp,nn=crossfit_cdf(pos,neg,cp,cn,True); cc.append(pq(pp,nn)['mrr'])
            pp,nn=snc_mean(pos,neg,cp,cn); sm.append(pq(pp,nn)['mrr'])
        if rr: print('%-15s %-12s n=%d raw %.4f sgc %.4f cdf %.4f negmean %.4f'%(ds,pool,len(rr),np.mean(rr),np.mean(ss),np.mean(cc),np.mean(sm)))
