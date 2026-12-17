"""Diagnose rank fusion of random-trained M0 and mixed-negative-trained MIX_HN_M0."""
import os, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); RUNS=os.path.join(HERE,'resp_hn_runs')
def rank_rows(a):
    order=np.argsort(-a,axis=1,kind='stable'); r=np.empty_like(order); np.put_along_axis(r,order,np.arange(a.shape[1])[None,:],axis=1); return r+1
def mrr_from_rank(rp, rn):
    # rp shape (q,), rn shape (q,20); rank among 21: 1 + count(rn<rp)
    return float((1/(1+(rn<rp[:,None]).sum(1))).mean())
out=[]
for ds in ['citeseer','cora','pubmed','coauthor_cs']:
    for pool in ['random','A_10_6_4','B_5_5_10','D_random2hop']:
        rows=[]
        for seed in [0,1,2]:
            p0=os.path.join(RUNS,ds,'M0_mix','seed%d'%seed,'scores.npz')
            p1=os.path.join(RUNS,ds,'MIX_HN_M0_mixhn','seed%d'%seed,'scores.npz')
            if not (os.path.exists(p0) and os.path.exists(p1)): continue
            a=np.load(p0); b=np.load(p1)
            if pool=='random': ap,an=a['random_pos'],a['random_neg']; bp,bn=b['random_pos'],b['random_neg']
            else: ap,an=a['mix_%s_pos'%pool],a['mix_%s_neg'%pool]; bp,bn=b['mix_%s_pos'%pool],b['mix_%s_neg'%pool]
            ap,an,bp,bn=[x.astype(float) for x in (ap,an,bp,bn)]
            ra_p=rank_rows(np.c_[ap,an])[:,0]; ra_n=rank_rows(np.c_[ap,an])[:,1:]
            rb_p=rank_rows(np.c_[bp,bn])[:,0]; rb_n=rank_rows(np.c_[bp,bn])[:,1:]
            vals={}
            for al in [0,0.25,0.5,0.75,1.0]:
                fp=al*ra_p+(1-al)*rb_p; fn=al*ra_n+(1-al)*rb_n
                vals[al]=mrr_from_rank(fp,fn)
            rows.append(vals)
        if rows:
            mean={al:float(np.mean([r[al] for r in rows])) for al in rows[0]}
            out.append(dict(dataset=ds,pool=pool,alpha=mean,n=len(rows)))
            print(ds,pool,' '.join('a%.2f %.4f'%(al,v) for al,v in mean.items()),flush=True)
json.dump(out,open(os.path.join(HERE,'FUSION_DIAG.json'),'w'),indent=2)
