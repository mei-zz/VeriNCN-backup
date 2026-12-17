# coding: utf-8
"""Validation-only final replay. Paired queries preserve aligned seed columns."""
from pathlib import Path
import json,csv,time,hashlib,collections
import numpy as np
from sklearn.metrics import roc_auc_score,average_precision_score
from converge64_inventory import OUT
P=OUT/'final_analysis';DS=['cora','citeseer','pubmed','collab','hgb_pubmed'];ARMS=['FULL','COUNT','COS_CONTEXT','NCNC','HGNN_STAR']
def csvout(name,rows):
    with (P/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
def js(name,x):(P/name).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
def rank(p,n):
    if n.ndim==1:
        sn=np.sort(n);return 1+len(n)-.5*(np.searchsorted(sn,p,'left')+np.searchsorted(sn,p,'right'))
    return 1+.5*((n>p[:,None]).sum(1)+(n>=p[:,None]).sum(1))
def contributions(p,n,ds,h=None,hn=None):
    y=np.r_[np.ones(len(p)),np.zeros(n.size)];s=np.r_[p,n.reshape(-1)];metrics=dict(auc=float(roc_auc_score(y,s)),ap=float(average_precision_score(y,s)))
    if ds=='hgb_pubmed':
        heads=np.r_[h,hn];ids=np.unique(heads);rr=[];hh={k:[] for k in [1,3,10]};ties=0
        for u in ids:
            ix=np.where(heads==u)[0];order=np.argsort(-s[ix]);labels=y[ix][order];r=int(np.where(labels==1)[0][0])+1;rr.append(1/r)
            ties+=int(len(np.unique(s[ix]))<len(ix))
            for k in hh:hh[k].append(float(r<=k))
        c=dict(primary=np.asarray(rr),mrr=np.asarray(rr),**{'hits%d'%k:np.asarray(v) for k,v in hh.items()})
        metrics.update(mrr=float(np.mean(rr)),**{'hits%d'%k:float(np.mean(v)) for k,v in hh.items()},query_groups=len(ids),groups_with_ties=ties)
        return metrics,c,ids
    r=rank(p,n);c=dict(mrr=1/r,**{'hits%d'%k:(r<=k).astype(float) for k in [1,3,10]})
    if ds=='collab':
        c.update(**{'hits%d'%k:(p>np.partition(n,-k)[-k]).astype(float) for k in [10,20,50,100]});c['primary']=c['hits50'];metrics['global_pool_mrr']=float(c['mrr'].mean())
    else:c['primary']=c['mrr'];metrics['mrr']=float(c['mrr'].mean())
    metrics.update(**{k:float(v.mean()) for k,v in c.items() if k not in ['primary','mrr']});return metrics,c,np.arange(len(p))
def reference(r):
    v=r.get('validation',r.get('metrics'))
    if '20' in v:v=v['20']
    return v
def dataset_cn0(ds,qp,ids):
    if ds!='hgb_pubmed':
        prev=OUT.parent/'61_SIX_DATASET_L3_GENERALIZATION_AUDIT_20261025'
        with np.load(prev/('CANDIDATE_DESCRIPTORS_'+ds+'.npz'),allow_pickle=False) as z:
            assert np.array_equal(qp,z['query_pairs']);return z['positive_features'][:,0]==0,'positive query has CN=0'
    from scipy.sparse import csr_matrix
    src=OUT.parent/'63_RACE_HETEROGENEOUS_PROTOCOL_PREPARATION_20261025/draft_protocol_inputs_v2/PubMed/VISIBLE_TYPED_DRAFT.npz'
    with np.load(src,allow_pickle=False) as z:
        e=z['visible_edges'][:,[0,2]];n=len(z['node_types']);vp=z['valid_positive'][:,[0,2]];heads=z['valid_positive'][:,0]
    assert np.array_equal(vp,qp);g=csr_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n));g.sum_duplicates();g.data[:]=1
    cn=np.array([len(np.intersect1d(g.indices[g.indptr[u]:g.indptr[u+1]],g.indices[g.indptr[v]:g.indptr[v+1]],assume_unique=True)) for u,v in qp])
    return np.array([np.all(cn[heads==u]==0) for u in ids]),'all positive candidates in the fixed (source,relation) group have CN=0'

if __name__=='__main__':
    started=time.time();inventory=json.loads((P/'FINAL_REMOTE_INVENTORY.json').read_text(encoding='utf8'));entries={};duplicates=[]
    for host in inventory:
        for e in host['snapshot']['results']:
            r=e['result'];key=(r['dataset'],r['arm'],r['seed']);assert r['state']=='COMPLETE' and r['epochs']==20 and not r['test_opened']
            assert len(e['scores'])==1
            path=P/('server'+host['suffix'])/e['scores'][0]['path']
            if key in entries:
                assert hashlib.sha256(path.read_bytes()).hexdigest()==hashlib.sha256(entries[key]['score'].read_bytes()).hexdigest()
                duplicates.append(dict(dataset=key[0],arm=key[1],seed=key[2],copy_server=host['suffix']))
            else:entries[key]=dict(result=r,score=path,source_server=host['suffix'],reused=False)
    for e in json.loads((OUT/'REUSE_MANIFEST.json').read_text(encoding='utf8')):
        key=(e['dataset'],e['arm'],e['seed']);d=OUT/'reused'/key[0]/key[1]/('seed%d'%key[2]);r=json.loads((d/'result.json').read_text(encoding='utf8'))
        candidates=[q for q in d.glob('*.npz') if '20' in q.name]
        if not candidates:
            base=OUT.parent
            if key[1]=='FULL':arch=base/'17_L2_JOINT_OPTIMIZATION_20261019/results'/key[0]/('seed_%d'%key[2])/'CONTRAST_JOINT'
            elif key[1]=='COUNT':arch=base/'20_L1_IN_NEW_FUSION_20261019/results'/key[0]/('seed_%d'%key[2])/'COUNT_NEW_FUSION'
            else:arch=base/'01_BUDGET20_20epoch_validation/training'/key[0]/('seed_%d'%key[2])/'B0'
            archived=json.loads((arch/'result.json').read_text(encoding='utf8'));assert reference(archived)==reference(r),'Archived score reference mismatch'
            candidates=[arch/'validation_scores_epoch20.npz'];assert candidates[0].is_file(),candidates[0]
        assert len(candidates)==1,(key,candidates)
        assert key not in entries;entries[key]=dict(result=r,score=candidates[0],source_server=str(e['source_server']),reused=True)
    expected={(d,a,s) for d in DS for a in ARMS for s in range(3)};assert set(entries)==expected,(len(entries),expected-set(entries));js('DUPLICATE_RELAY_COPIES.json',duplicates)
    per=[];means=[];replay=[];sources=[];vectors={};cost=[];strata=[];pairseed=[];contrasts=[];numeric_warnings=[]
    for ds in DS:
        v={};positions=None;qp0=None;h0=None;hn0=None
        for arm in ARMS:
            v[arm]=[]
            for seed in range(3):
                e=entries[ds,arm,seed];r=e['result']
                with np.load(e['score'],allow_pickle=False) as z:
                    p=z['positive'].reshape(-1);n=z['negative'];qp=z['query_pairs'].copy() if 'query_pairs' in z.files else None;h=z['query_heads'].copy() if 'query_heads' in z.files else None;hn=z['negative_heads'].copy() if 'negative_heads' in z.files else None
                assert np.isfinite(p).all() and np.isfinite(n).all()
                if qp is not None:
                    if qp0 is None:qp0=qp
                    else:assert np.array_equal(qp0,qp),(ds,arm,seed,'candidate mismatch')
                if h is not None:
                    if h0 is None:h0=h;hn0=hn
                    else:assert np.array_equal(h0,h) and np.array_equal(hn0,hn)
                m,c,ids=contributions(p,n,ds,h,hn)
                if positions is None:positions=ids
                else:assert np.array_equal(positions,ids)
                v[arm].append(c)
                ref=reference(r);errors={k:abs(m[k]-float(ref[k])) for k in m if k in ref and isinstance(ref[k],(float,int)) and k not in ['query_groups','groups_with_ties']}
                err=max(errors.values()) if errors else 0
                replay.append(dict(dataset=ds,arm=arm,seed=seed,max_metric_replay_error=err,per_metric=json.dumps(errors),score_file=str(e['score'])))
                if err>1e-8:numeric_warnings.append(dict(dataset=ds,arm=arm,seed=seed,error=err,reason='inspect possible NumPy native head-group tie ordering'))
                primary=float(c['primary'].mean());per.append(dict(dataset=ds,arm=arm,seed=seed,primary_name='Hits@50' if ds=='collab' else 'head_group_MRR' if ds=='hgb_pubmed' else 'MRR',primary=primary,queries=len(ids),positive_rows=len(p),negative_rows=n.size,reused=e['reused'],**m))
                sources.append(dict(dataset=ds,arm=arm,seed=seed,score_path=str(e['score']),source_server=e['source_server'],reused=e['reused']))
                hist=r.get('history',[]);train=sum(float(x['seconds']) for x in hist if 'seconds' in x)
                cost.append(dict(dataset=ds,arm=arm,seed=seed,reused=e['reused'],source_server=e['source_server'],training_history_seconds=train if hist else None,total_reported_seconds=r.get('seconds',r.get('wall_seconds',None)),peak_gpu_mib=r.get('peak_gpu_mib',r.get('peak_gpu_mb',None)),parameters=r.get('parameters',r.get('total_parameters',r.get('parameter_audit',{}).get('total_parameters',None))),torch_version=r.get('torch_version','not recorded in archived metadata'),gpu=r.get('gpu','not recorded in archived metadata')))
            rows=[x for x in per if x['dataset']==ds and x['arm']==arm];fields=['primary','mrr','global_pool_mrr','hits1','hits3','hits10','hits20','hits50','hits100','auc','ap']
            row=dict(dataset=ds,arm=arm,primary_name=rows[0]['primary_name'],queries=rows[0]['queries'])
            for field in fields:
                vals=[x[field] for x in rows if field in x]
                if vals:row[field+'_mean']=float(np.mean(vals));row[field+'_sd']=float(np.std(vals,ddof=1))
            means.append(row)
        if qp0 is None:
            with np.load(OUT.parent/'61_SIX_DATASET_L3_GENERALIZATION_AUDIT_20261025'/('CANDIDATE_DESCRIPTORS_'+ds+'.npz'),allow_pickle=False) as z:qp0=z['query_pairs'].copy()
        cn0,cn_def=dataset_cn0(ds,qp0,positions);arrays={a:{k:np.stack([z[k] for z in v[a]]) for k in v[a][0]} for a in ARMS}
        vectors[ds]=arrays
        np.savez_compressed(str(P/('PAIRED_QUERY_CONTRIBUTIONS_'+ds+'.npz')),query_ids=positions,query_pairs=qp0,cn0=cn0,**{a+'__'+k:x for a,z in arrays.items() for k,x in z.items()})
        comparisons=[('FULL',a) for a in ARMS if a!='FULL']+[('COUNT','NCNC'),('COS_CONTEXT','NCNC')]
        bootvec=[];labels=[]
        for a,b in comparisons:
            for metric in ['primary','mrr','hits1']:
                da=arrays[a][metric]-arrays[b][metric];seedmeans=da.mean(1)
                for seed in range(3):pairseed.append(dict(dataset=ds,method=a,reference=b,metric=metric,seed=seed,delta=float(seedmeans[seed])))
                bootvec.append(da.mean(0));labels.append((a,b,metric,seedmeans))
            for group,mask in [('ALL',np.ones(len(positions),bool)),('CN0',cn0),('NON_CN0',~cn0)]:
                for seed in range(3):
                    pa=arrays[a]['primary'][seed];pb=arrays[b]['primary'][seed];ha=arrays[a]['hits1'][seed];hb=arrays[b]['hits1'][seed]
                    if ds=='collab':ha=arrays[a]['hits50'][seed];hb=arrays[b]['hits50'][seed]
                    count=int(mask.sum())
                    strata.append(dict(dataset=ds,method=a,reference=b,seed=seed,group=group,group_definition=cn_def,queries=count,primary_delta=float((pa[mask]-pb[mask]).mean()) if count else None,rescued=int(((ha>hb)&mask).sum()),damaged=int(((ha<hb)&mask).sum()),both_correct=int(((ha==1)&(hb==1)&mask).sum()),both_wrong=int(((ha==0)&(hb==0)&mask).sum()),rank_improved=int(((pa>pb)&mask).sum()),rank_damaged=int(((pa<pb)&mask).sum()),correctness='Hits@50' if ds=='collab' else 'Hits@1'))
        mat=np.stack(bootvec,axis=1);rng=np.random.RandomState(20261064+DS.index(ds));boots=[]
        for start in range(0,2000,16):
            ix=rng.randint(0,len(positions),size=(min(16,2000-start),len(positions)));boots.append(mat[ix].mean(1))
        boot=np.concatenate(boots);lo,hi=np.percentile(boot,[2.5,97.5],axis=0)
        for i,(a,b,metric,seedmeans) in enumerate(labels):
            contrasts.append(dict(dataset=ds,method=a,reference=b,metric=metric,delta=float(mat[:,i].mean()),ci95_low=float(lo[i]),ci95_high=float(hi[i]),seed0_delta=float(seedmeans[0]),seed1_delta=float(seedmeans[1]),seed2_delta=float(seedmeans[2]),positive_seeds=int((seedmeans>1e-12).sum()),negative_seeds=int((seedmeans< -1e-12).sum()),sd_across_seed_deltas=float(seedmeans.std(ddof=1)),queries=len(positions),bootstrap_replicates=2000,seed_columns_preserved=True,shared_indices_all_methods=True,multiplicity_adjustment='none; pointwise intervals, descriptive validation evidence'))
        print(json.dumps(dict(dataset=ds,means={r['arm']:round(r['primary_mean'],8) for r in means if r['dataset']==ds},FULL_primary_contrasts=[r for r in contrasts if r['dataset']==ds and r['method']=='FULL' and r['metric']=='primary']),ensure_ascii=True),flush=True)
    csvout('ALL_PER_SEED_METRICS.csv',per);csvout('MEAN_SD_ALL_METRICS.csv',means);csvout('PAIRED_SEED_DELTAS.csv',pairseed);csvout('PAIRED_QUERY_BOOTSTRAP.csv',contrasts);csvout('RESCUE_DAMAGE_AND_CN_STRATA.csv',strata);csvout('METRIC_REPLAY_AUDIT.csv',replay);csvout('RESULT_SOURCE_INDEX.csv',sources);csvout('COST_PER_FIT.csv',cost)
    js('NUMERIC_WARNINGS.json',numeric_warnings)
    js('ANALYSIS_COMPLETION.json',dict(unique_cells=len(entries),expected_cells=75,new_fits=sum(not x['reused'] for x in entries.values()),historical_reused=sum(x['reused'] for x in entries.values()),relay_duplicate_copies=len(duplicates),missing=[],metric_replay_max_error=max(r['max_metric_replay_error'] for r in replay),numeric_warnings=numeric_warnings,bootstrap_replicates=2000,queries_not_multiplied_by_seeds=True,test_opened=False,forbidden_server_connections=0,analysis_seconds=time.time()-started))
