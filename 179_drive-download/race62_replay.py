# coding: utf-8
"""No-fit replay and fixed heuristic error screen; NOT a P1-P4 experiment."""
from pathlib import Path
import csv,json,time,hashlib
import numpy as np
from sklearn.metrics import roc_auc_score,average_precision_score

ROOT=Path('E:/Z/后续实验结果_20261018')
PREV=ROOT/'61_SIX_DATASET_L3_GENERALIZATION_AUDIT_20261025'
OUT=ROOT/'62_RACE_L3_COMPLEMENTARITY_PRECHECK_20261025'
def write_csv(name,rows):
    with (OUT/name).open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
def ranks(p,n):
    if n.ndim==1:
        v=np.sort(n);return 1+len(v)-.5*(np.searchsorted(v,p,'left')+np.searchsorted(v,p,'right'))
    return 1+.5*((n>p[:,None]).sum(1)+(n>=p[:,None]).sum(1))
def score_metrics(p,n,ds):
    r=ranks(p,n);hits={k:(r<=k).astype(float) for k in (1,3,10,50,100)}
    if ds=='collab':
        for k in (10,50,100):hits[k]=(p>np.partition(n,-k)[-k]).astype(float)
    y=np.r_[np.ones(len(p)),np.zeros(n.size)];s=np.r_[p,n.reshape(-1)]
    return r,hits,dict(mrr=float((1/r).mean()),auc=float(roc_auc_score(y,s)),ap=float(average_precision_score(y,s)),**{'hits%d'%k:float(v.mean()) for k,v in hits.items()})
def ah(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()

if __name__=='__main__':
    t=time.time();perseed=[];overlap=[];contrasts=[];baseline_ci=[];alignment=[]
    index=list(csv.DictReader((PREV/'REVIEWED_SCORE_SOURCE_INDEX.csv').open(encoding='utf-8-sig')))
    old=list(csv.DictReader((PREV/'BASELINE_VALIDATION_PER_SEED.csv').open(encoding='utf-8-sig')))
    for ds in ['cora','citeseer','pubmed','collab']:
        with np.load(PREV/('CANDIDATE_DESCRIPTORS_'+ds+'.npz'),allow_pickle=False) as z:
            pf=z['positive_features'];nf=z['negative_features'];qp=z['query_pairs'];meta=json.loads(str(z['metadata'].item()))
        assert np.isfinite(pf).all() and np.isfinite(nf).all()
        cn0=pf[:,0]==0;Q=len(qp);full=np.concatenate([pf,nf.reshape(-1,9)])
        # These two mappings are frozen, label-free transformations of existing descriptors.
        rrng=np.random.RandomState(20261062)
        controls={'DEGREE_PRODUCT_ONLY':full[:,1]*full[:,2],
                  'ATTRIBUTE_COSINE_ONLY':full[:,3],
                  'CN_ONLY':full[:,0],
                  'SHORT_PATH_PROXY_ONLY':-full[:,6],
                  'ATTRIBUTE_PERMUTED_ONCE':full[rrng.permutation(len(full)),3],
                  'SHORT_PATH_PROXY_PERMUTED_ONCE':-full[rrng.permutation(len(full)),6]}
        pred={};hh={};base_r=[];base_h=[]
        for name,scores in controls.items():
            p=scores[:Q];n=scores[Q:].reshape(nf.shape[:-1]);r,h,m=score_metrics(p,n,ds)
            pred[name]=r;hh[name]=h
            for seed in range(3):perseed.append(dict(dataset=ds,seed=seed,method=name,scope='FIXED_HEURISTIC_SCREEN_NOT_P1_TO_P4',independent_train_seed=False,**m))
        for seed in range(3):
            e=next(v for v in index if v['dataset']==ds and int(v['seed'])==seed)
            assert e['scope']=='ORIGINAL_SCALAR_L3_FIXED20'
            with np.load(e['score_path'],allow_pickle=False) as z:
                p=z['positive'].reshape(-1);n=z['negative'];assert n.shape==nf.shape[:-1]
                if 'query_pairs' in z.files:assert np.array_equal(qp,z['query_pairs'])
            if ds!='collab':
                result=json.loads((Path(e['score_path']).parent/'result.json').read_text(encoding='utf8'))
                assert result['input_hashes']['valid_pos']==meta['valid_positive_hash']
                assert result['input_hashes']['valid_neg']==meta['valid_negative_hash']
            r,h,m=score_metrics(p,n,ds);base_r.append(r);base_h.append(h)
            ref=next(v for v in old if v['dataset']==ds and int(v['seed'])==seed)
            assert abs(m['mrr']-float(ref['mrr_auxiliary_if_collab']))<1e-10
            perseed.append(dict(dataset=ds,seed=seed,method='P0_ORIGINAL_L3_FIXED20',scope=e['scope'],independent_train_seed=True,**m))
            alignment.append(dict(dataset=ds,seed=seed,score_path=e['score_path'],query_count=Q,score_replay_error=abs(m['mrr']-float(ref['mrr_auxiliary_if_collab'])),test_opened=False))
            for name,r1 in pred.items():
                for group,mask in [('ALL',np.ones(Q,bool)),('CN0',cn0),('NON_CN0',~cn0)]:
                    c0=h[50] if ds=='collab' else h[1];c1=hh[name][50] if ds=='collab' else hh[name][1]
                    rescue=int(((c0==0)&(c1==1)&mask).sum());damage=int(((c0==1)&(c1==0)&mask).sum())
                    overlap.append(dict(dataset=ds,seed=seed,control=name,group=group,queries=int(mask.sum()),correctness='Hits@50 strict pool threshold' if ds=='collab' else 'Hits@1 average tie rank',rescued=rescue,damaged=damage,both_correct=int(((c0==1)&(c1==1)&mask).sum()),both_wrong=int(((c0==0)&(c1==0)&mask).sum()),rescue_rate_among_P0_errors=rescue/max(int(((c0==0)&mask).sum()),1),damage_rate_among_P0_correct=damage/max(int(((c0==1)&mask).sum()),1),mrr_difference=float((1/r1[mask]-1/r[mask]).mean()),primary_difference=float((c1[mask]-c0[mask]).mean()) if ds=='collab' else float((1/r1[mask]-1/r[mask]).mean())))
        b=np.stack(base_r);metricvec=1/b
        primaryvec=np.stack([h[50] for h in base_h]) if ds=='collab' else metricvec
        np.savez_compressed(str(OUT/('P0_AND_FIXED_HEURISTIC_QUERY_RANKS_'+ds+'.npz')),query_pairs=qp,cn0=cn0,original_rank_by_seed=b,original_primary_by_seed=primaryvec,**pred)
        # Average over aligned seeds BEFORE resampling the Q queries.
        # Identical query indices drive every contrast; Q is never multiplied by three.
        vec=[metricvec.mean(0),primaryvec.mean(0)];labels=[('P0','MRR'),('P0','PRIMARY')]
        for name in pred:
            vec.append(1/pred[name]-metricvec.mean(0));labels.append((name,'MRR_DELTA'))
            v=hh[name][50]-primaryvec.mean(0) if ds=='collab' else 1/pred[name]-metricvec.mean(0)
            vec.append(v);labels.append((name,'PRIMARY_DELTA'))
        vec=np.stack(vec,axis=1);boot=[];rng=np.random.RandomState(20261062)
        for start in range(0,2000,32):
            ix=rng.randint(0,Q,size=(min(32,2000-start),Q));boot.append(vec[ix].mean(1))
        boot=np.concatenate(boot);lo,hi=np.percentile(boot,[2.5,97.5],axis=0)
        for j,(name,label) in enumerate(labels):
            row=dict(dataset=ds,method=name,metric=label,estimate=float(vec[:,j].mean()),ci_low=float(lo[j]),ci_high=float(hi[j]),queries=Q,seeds=3,bootstrap_replicates=2000,shared_query_indices=True,seed_aligned=True,interpretation='conditional on fixed candidates/graph/checkpoints; heuristic screen only')
            if name=='P0':baseline_ci.append(row)
            else:
                deltas=[(hh[name][50]-base_h[s][50]).mean() if ds=='collab' and label=='PRIMARY_DELTA' else (1/pred[name]-1/base_r[s]).mean() for s in range(3)]
                row['paired_seed_differences']=json.dumps(deltas);row['wins_over_P0']=sum(v>0 for v in deltas);contrasts.append(row)
        print(json.dumps(dict(dataset=ds,queries=Q,original_mrr=float(metricvec.mean()),original_primary=float(primaryvec.mean()),control_count=len(controls))))
    write_csv('P0_AND_FIXED_HEURISTIC_PER_SEED.csv',perseed)
    write_csv('FIXED_HEURISTIC_RESCUE_DAMAGE.csv',overlap)
    write_csv('FIXED_HEURISTIC_PAIRED_QUERY_INTERVALS.csv',contrasts)
    write_csv('P0_QUERY_UNCERTAINTY.csv',baseline_ci)
    write_csv('SCORE_ALIGNMENT_AND_REPLAY.csv',alignment)
    with (OUT/'NUMERIC_REPLAY_STATUS.json').open('x',encoding='utf8') as f:
        json.dump(dict(state='PARTIAL_DIAGNOSTICS_COMPLETE',datasets=4,original_score_files_read=12,checkpoint_weights_read=0,train_fits=0,neural_training=0,forward_passes=0,global_ppr_computed=False,P1_P4_evaluated=False,typed_networks_evaluated=0,test_opened=False,elapsed_seconds=time.time()-t),f,indent=2)
