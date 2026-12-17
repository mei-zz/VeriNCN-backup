# coding: utf-8
"""Weighted paired query bootstrap for global AP/AUC; no re-fitting."""
from pathlib import Path
import csv,json,time
import numpy as np
from converge64_inventory import OUT
P=OUT/'final_analysis';DS=['cora','citeseer','pubmed','collab','hgb_pubmed'];ARMS=['FULL','COUNT','COS_CONTEXT','NCNC']
def models_for(ds,index):
    models={};N=None
    for a in ARMS:
        models[a]=[]
        for seed in range(3):
            path=next(r['score_path'] for r in index if r['dataset']==ds and r['arm']==a and r['seed']==str(seed))
            with np.load(path,allow_pickle=False) as z:
                ps=z['positive'].reshape(-1);ns=z['negative'];h=z['query_heads'] if 'query_heads' in z.files else None;hn=z['negative_heads'] if 'negative_heads' in z.files else None
            scores=np.r_[ps,ns.ravel()];labels=np.r_[np.ones(len(ps)),np.zeros(ns.size)]
            if ds=='hgb_pubmed':
                ids=np.unique(np.r_[h,hn]);q=np.searchsorted(ids,np.r_[h,hn]);N=len(ids)
            elif ds=='collab':N=len(ps);q=np.r_[np.arange(N),np.full(ns.size,N)]
            else:N=len(ps);q=np.r_[np.arange(N),np.repeat(np.arange(N),ns.shape[1])]
            order=np.argsort(-scores,kind='mergesort');s=scores[order];ends=np.r_[np.flatnonzero(np.diff(s)!=0),len(s)-1]
            models[a].append(dict(q=q[order],labels=labels[order],ends=ends))
    return N,models
def weighted(m,counts):
    w=counts[:,m['q']];positive=w*m['labels'][None,:];negative=w-positive
    pc=np.cumsum(positive,axis=1)[:,m['ends']];nc=np.cumsum(negative,axis=1)[:,m['ends']]
    dp=np.diff(np.c_[np.zeros(len(counts)),pc],axis=1);dn=np.diff(np.c_[np.zeros(len(counts)),nc],axis=1);tp=pc[:,-1];tn=nc[:,-1]
    ap=(dp*pc/np.maximum(pc+nc,1e-15)).sum(1)/tp
    auc=(dp*(tn[:,None]-nc+.5*dn)).sum(1)/(tp*tn)
    return np.stack([auc,ap],axis=1)
if __name__=='__main__':
    started=time.time();index=list(csv.DictReader((P/'RESULT_SOURCE_INDEX.csv').open(encoding='utf-8-sig')));raw=list(csv.DictReader((P/'ALL_PER_SEED_METRICS.csv').open(encoding='utf-8-sig')));rows=[];replay=0
    for ds in DS:
        N,models=models_for(ds,index);one=np.ones((1,N+int(ds=='collab')))
        for a in ARMS:
            for seed,m in enumerate(models[a]):
                got=weighted(m,one)[0];ref=next(r for r in raw if r['dataset']==ds and r['arm']==a and r['seed']==str(seed));err=max(abs(got[0]-float(ref['auc'])),abs(got[1]-float(ref['ap'])));replay=max(replay,err);assert err<1e-10,(ds,a,seed,err)
        rng=np.random.RandomState(20261064+DS.index(ds));boots={a:[] for a in ARMS}
        for start in range(0,2000,8):
            size=min(8,2000-start);ix=rng.randint(0,N,size=(size,N));counts=np.stack([np.bincount(v,minlength=N) for v in ix]).astype(float)
            if ds=='collab':counts=np.c_[counts,np.ones(size)]
            for a in ARMS:boots[a].append(np.mean([weighted(m,counts) for m in models[a]],axis=0))
        vals={a:np.concatenate(v) for a,v in boots.items()}
        for b in ARMS[1:]:
            for i,metric in enumerate(['auc','ap']):
                delta=np.array([float(next(r for r in raw if r['dataset']==ds and r['arm']=='FULL' and r['seed']==str(s))[metric])-float(next(r for r in raw if r['dataset']==ds and r['arm']==b and r['seed']==str(s))[metric]) for s in range(3)])
                lo,hi=np.percentile(vals['FULL'][:,i]-vals[b][:,i],[2.5,97.5])
                rows.append(dict(dataset=ds,method='FULL',reference=b,metric=metric,delta=float(delta.mean()),ci95_low=float(lo),ci95_high=float(hi),positive_seeds=int((delta>0).sum()),seed0_delta=float(delta[0]),seed1_delta=float(delta[1]),seed2_delta=float(delta[2]),queries=N,bootstrap_replicates=2000,collab_negatives_fixed=ds=='collab',inference_scope='secondary exploratory pointwise CI; fixed graph/candidates/aligned seeds'))
        print(json.dumps(dict(dataset=ds,complete=True,elapsed=time.time()-started)),flush=True)
    with (P/'AUXILIARY_PAIRED_QUERY_BOOTSTRAP.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (P/'AUXILIARY_BOOTSTRAP_AUDIT.json').write_text(json.dumps(dict(weighted_metric_replay_max_error=replay,replicates=2000,paired_query_indices_shared=True,seeds_not_independent_queries=True,collab_shared_negative_pool_fixed=True,elapsed_seconds=time.time()-started),indent=2),encoding='utf8')
