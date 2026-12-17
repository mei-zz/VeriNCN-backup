"""Locked train-derived discovery inputs. Never load historical validation/test."""
from pathlib import Path
import hashlib, json, os, time
import numpy as np

TASK=Path(__file__).resolve().parent
ROOT=TASK.parent
OUT=TASK/'common_inputs'
SPLIT_SEED=20261016
DATASETS=('cora','pubmed','citeseer')

def ah(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()

def write(p,obj):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.tmp')
    tmp.write_text(json.dumps(obj,indent=2)+'\n',encoding='utf8');os.replace(tmp,p)

def negatives(rng,n,count,positive_keys,per_query=None):
    pieces=[];remaining=count
    while remaining:
        uv=rng.randint(n,size=(max(1024,int(remaining*1.15)),2),dtype=np.int64)
        uv.sort(axis=1)
        keys=uv[:,0]*n+uv[:,1]
        keep=(uv[:,0]!=uv[:,1]) & ~np.isin(keys,positive_keys)
        uv=uv[keep][:remaining];pieces.append(uv);remaining-=len(uv)
    arr=np.concatenate(pieces)
    return arr if per_query is None else arr.reshape(-1,per_query,2)

def prepare(ds,index):
    target=OUT/f'{ds}.npz';manifest=OUT/f'{ds}_MANIFEST.json'
    if manifest.exists():
        d=json.loads(manifest.read_text())
        assert d['split_seed']==SPLIT_SEED and d['complete']
        return d
    source=ROOT/'HYPERGRAPH_RESEARCH'/('DSR_V32' if ds=='citeseer' else 'PBD_V30B')/'sealed_inputs'/f'{ds}.npz'
    # Deliberate array-key allowlist. Other arrays in source archive stay sealed.
    with np.load(source,allow_pickle=False) as z:
        x=z['x'].copy();raw=z['train'].copy()
    n=len(x);raw=np.asarray(raw,dtype=np.int64).reshape(-1,2)
    source_hashes={'x':ah(x),'train':ah(raw)}
    raw=np.sort(raw,axis=1);raw=raw[raw[:,0]!=raw[:,1]]
    keys=np.unique(raw[:,0]*n+raw[:,1]);pairs=np.c_[keys//n,keys%n]
    rng=np.random.RandomState(SPLIT_SEED+index)
    order=rng.permutation(len(pairs));cut=int(len(pairs)*.8);cut2=cut+int(len(pairs)*.1)
    train=pairs[order[:cut]];valid=pairs[order[cut:cut2]];confirmation=pairs[order[cut2:]]
    assert not np.intersect1d(train[:,0]*n+train[:,1],valid[:,0]*n+valid[:,1]).size
    vn=negatives(rng,n,len(valid)*20,keys,20)
    cn=negatives(rng,n,len(confirmation)*20,keys,20)
    OUT.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(target,x=x,train=train,valid_pos=valid,valid_neg=vn)
    seal=OUT/'sealed_confirmation';seal.mkdir(exist_ok=True)
    np.savez_compressed(seal/f'{ds}.npz',positive=confirmation,negative=cn)
    trainkeys=np.sort(train[:,0]*n+train[:,1])
    nh={}
    for seed in (0,1,2):
        neg_rng=np.random.RandomState(17000+seed+1000*index)
        rows=np.stack([negatives(neg_rng,n,len(train),trainkeys) for _ in range(20)])
        path=OUT/f'{ds}_negatives_seed{seed}.npy';np.save(path,rows);nh[str(seed)]=ah(rows)
    d={'complete':True,'dataset':ds,'split_seed':SPLIT_SEED,'dataset_offset':index,
       'source':str(source.relative_to(ROOT)),'source_arrays_read':['x','train'],
       'historical_validation_read':False,'historical_test_read':False,
       'source_hashes':source_hashes,'nodes':n,'feature_dim':int(x.shape[1]),
       'source_unique_positives':len(pairs),'inner_train':len(train),
       'discovery_positive':len(valid),'sealed_confirmation_positive':len(confirmation),
       'evaluation_negatives_per_positive':20,
       'input_hashes':{k:ah(v) for k,v in dict(x=x,train=train,valid_pos=valid,valid_neg=vn).items()},
       'training_negative_hashes':nh,'negative_policy':'one per positive per epoch; train excludes inner_train only; evaluation excludes source train positives only',
       'confirmation_policy':'created sealed; not scored or used for screen; same source graph, not independent graph',
       'unknown_positive_limitation':'historical validation/test are not read to filter negatives; unknown real edges may remain',
       'split_counts_are_floor_80_10_remainder':True}
    write(manifest,d);return d

if __name__=='__main__':
    started=time.time()
    records=[prepare(ds,i) for i,ds in enumerate(DATASETS)]
    write(OUT/'READY.json',{'state':'COMPLETE','datasets':records,'seconds':time.time()-started,'test_opened':False})
    print(json.dumps({'state':'COMMON_INPUTS_READY','counts':{r['dataset']:r['inner_train'] for r in records},'seconds':time.time()-started}),flush=True)
