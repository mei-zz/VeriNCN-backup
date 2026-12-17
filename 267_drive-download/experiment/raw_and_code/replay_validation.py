"""Replay the historical candidate generator from its documented seeds, without model evaluation."""
from pathlib import Path
import numpy as np,json,hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;OUT=ROOT/'result'/HERE.name

def uniform(n,forbidden,count,seed):
    rng=np.random.default_rng(seed);chosen=set()
    while len(chosen)<count:
        u,v=map(int,rng.integers(0,n,size=2));e=tuple(sorted((u,v)))
        if u!=v and e not in forbidden:chosen.add(e)
    return np.asarray(sorted(chosen),dtype=np.int64)
rows={}
for ds in ('cora','pubmed','citeseer'):
    with np.load(HERE/'validation_fixtures'/(ds+'.npz')) as z:tr=z['train'];ps=z['valid_pos'];expected=z['valid_neg'];n=int(z['num_nodes'])
    forbidden={tuple(sorted(map(int,p))) for p in tr};count=max(20*len(ps),20);pool=uniform(n,forbidden,count,72200)
    ix=np.random.default_rng(72201).choice(len(pool),size=(len(ps),20),replace=len(pool)<20);ng=pool[ix]
    replaced=0;reserve=None;cursor=0
    for q,p in enumerate(ps):
        target=tuple(sorted(map(int,p)))
        for j,e in enumerate(ng[q]):
            if tuple(e)!=target:continue
            replaced+=1
            if reserve is None:reserve=uniform(n,forbidden,max(100,count),72202)
            while cursor<len(reserve):
                e=reserve[cursor];cursor+=1
                if tuple(e)!=target:ng[q,j]=e;break
    rows[ds]=dict(exact_array_match=bool(np.array_equal(ng,expected)),seed=72200,grouping_seed=72201,reserve_seed=72202,self_positive_collisions_replaced=replaced,shape=list(expected.shape),sha256=hashlib.sha256(expected.tobytes()).hexdigest())
sources=[ROOT/'HYPERGRAPH_RESEARCH/NHMC_V16/scripts/nhmc_stage1.py',ROOT/'src/dcdlp/data/negative_sampling.py',ROOT/'src/dcdlp/data/loaders.py',ROOT/'HYPERGRAPH_RESEARCH/QTHS_V7_1/experiment_v71.py']
out=dict(datasets=rows,negative_draw='uniform unordered non-self train-nonedges without replacement in pool; global pool grouped by a no-replacement permutation',positive_split_source='QTHS init_dataset standard seed0; loader source RandomLinkSplit num_val0.05 num_test0.10, exact frozen prepared arrays authoritative',sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},new_split_generated=False,new_model_evaluation=False,test_arrays_opened=False)
(OUT/'VALIDATION_GENERATOR_REPLAY.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps(out))
