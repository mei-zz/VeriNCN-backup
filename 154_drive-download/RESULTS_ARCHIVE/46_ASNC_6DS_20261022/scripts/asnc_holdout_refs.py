"""Robustness: calibration references disjoint from the evaluated negatives."""
import os, json, numpy as np
from ablate_final_6ds import graph, vals, pq, diversity, buckets, refs_from, cdf_u
HERE=os.path.dirname(os.path.abspath(__file__)); RUNS=os.path.join(HERE,'resp_hn_runs')
def rd(ds):
    for s in ['M0_mix','M0_mix6']:
        d=os.path.join(RUNS,ds,s)
        if os.path.isdir(d): return d
def run(ds,pool,seed):
    a,CN=graph(ds); vp=np.asarray(a['valid_pos']).reshape(-1,2); cp=vals(CN,vp)
    p=os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool)); z=np.load(os.path.join(rd(ds),'seed%d'%seed,'scores.npz'))
    pos=z['mix_%s_pos'%pool].astype(float); neg=z['mix_%s_neg'%pool].astype(float)
    cn=vals(CN,np.load(p,allow_pickle=True)['negative'].reshape(-1,2)).reshape(len(cp),20)
    # structurally matched disjoint halves: random permutation per query
    rng=np.random.RandomState(20261022+seed)
    perm=np.argsort(rng.rand(*neg.shape),axis=1)
    ev=np.take_along_axis(neg,perm[:,:10],1); rf=np.take_along_axis(neg,perm[:,10:],1)
    cev=np.take_along_axis(cn,perm[:,:10],1); crf=np.take_along_axis(cn,perm[:,10:],1)
    q=len(pos); pp=pos.copy(); nn=ev.copy(); fold=np.arange(q)%5; applied=0
    for f in range(5):
        cal=np.where(fold!=f)[0]; te=np.where(fold==f)[0]
        refs=refs_from(pos,rf,cp,crf,cal,True)
        inner=np.arange(len(cal))%4; gains=[]
        for g in range(4):
            itr=cal[np.where(inner!=g)[0]]; ite=cal[np.where(inner==g)[0]]
            r2=refs_from(pos,rf,cp,crf,itr,True); tp=pos[ite].copy(); tn=ev[ite].copy()
            for j,i in enumerate(ite):
                c=np.r_[cp[i],cev[i]]
                if diversity(c)<.2: continue
                s=np.r_[pos[i],ev[i]]; u=cdf_u(s,buckets(c),r2); tp[j]=u[0]; tn[j]=u[1:]
            gains.append(pq(tp,tn)['mrr']-pq(pos[ite],ev[ite])['mrr'])
        if np.mean(gains)>0:
            for i in te:
                c=np.r_[cp[i],cev[i]]
                if diversity(c)<.2: continue
                s=np.r_[pos[i],ev[i]]; u=cdf_u(s,buckets(c),refs); pp[i]=u[0]; nn[i]=u[1:]
            applied+=1
    return pq(pos,ev),pq(pp,nn),applied/5
out=[]
for ds in ['citeseer','cora','pubmed']:
    for pool in ['A_10_6_4','B_5_5_10','D_random2hop']:
        rr=[];cc=[];aa=[]
        for seed in [0,1,2,3,4]:
            r,c,ap=run(ds,pool,seed); rr.append(r['mrr']); cc.append(c['mrr']); aa.append(ap)
        out.append(dict(dataset=ds,pool=pool,raw=float(np.mean(rr)),cal=float(np.mean(cc)),applied=float(np.mean(aa))))
        print('%-10s %-12s raw %.4f cal %.4f d %+.4f app %.2f'%(ds,pool,np.mean(rr),np.mean(cc),np.mean(cc)-np.mean(rr),np.mean(aa)),flush=True)
json.dump(out,open(os.path.join(HERE,'HOLDOUT_REFS.json'),'w'),indent=2)
