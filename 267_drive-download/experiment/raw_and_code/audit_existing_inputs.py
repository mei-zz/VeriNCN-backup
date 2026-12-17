"""Read-only validation candidate and cache audit; no test arrays or models opened."""
import sys,json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;OUT=ROOT/'result'/HERE.name
sys.path.insert(0,str(ROOT/'PAPER_BUDDY_BASELINE_20261018'))
from remote import connect,remote_python
c=connect()
try:
    audit=remote_python(c,"""import pathlib,json,numpy as np,hashlib
r=pathlib.Path('/home/ubuntu/DCDLP-main');ans={};old=r/'result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32'
def ah(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def keys(a,n):return np.minimum(a[...,0],a[...,1])*n+np.maximum(a[...,0],a[...,1])
for ds in ('cora','pubmed','citeseer'):
 with np.load(r/'PAPER_THREE_INNOVATIONS_FINAL_20261017/common_inputs'/(ds+'.npz')) as z:a={k:z[k].copy() for k in z.files}
 n=len(a['x']);tr=keys(a['train'],n);pos=keys(a['valid_pos'],n);ng=keys(a['valid_neg'],n);ordered=np.sort(ng,axis=1)
 shared=np.any(a['valid_neg']==a['valid_pos'][:,None,0,None],axis=2)|np.any(a['valid_neg']==a['valid_pos'][:,None,1,None],axis=2)
 baseline=json.loads((r/'BUDGET20_20261017/training'/ds/'seed_0/D_CONTEXT/result.json').read_text())
 caches={}
 for name,p in [('R_GRAPH_shared',old/'data/FINAL'/ds),('PBD',old/'features/FINAL'/ds),('router',old/'router_features/FINAL'/ds),('semantic',r/'PAPER_THREE_INNOVATIONS_FINAL_20261017/context_cache'/ds)]:
  files=[p/(tag+'.npz') for tag in ('train','valid')] if name in ('PBD','semantic') else [p/(tag+'_features.npz') for tag in ('train','valid')] if name=='R_GRAPH_shared' else [p/(tag+'_context_raw.npz') for tag in ('train','valid')]
  exists=[x for x in files if x.exists()];ready=p/'READY.json'
  meta=json.loads(ready.read_text()) if ready.exists() else {}
  caches[name]=dict(files={str(x.relative_to(r)):x.stat().st_size for x in exists},bytes=sum(x.stat().st_size for x in exists),recorded_timing={k:v for k,v in meta.items() if k in ('seconds','wall_seconds','preprocess_seconds','construction_seconds')})
 ans[ds]=dict(n=n,train_edges=len(tr),validation_queries=len(pos),negatives_per_query=ng.shape[1],hashes={k:ah(v) for k,v in a.items()},hash_matches_formal=all(ah(v)==baseline['input_hashes'][k] for k,v in a.items()),
  validation_positive_train_intersection=int(np.isin(pos,tr).sum()),negative_train_intersections=int(np.isin(ng,tr).sum()),negative_validation_positive_intersections=int(np.isin(ng,pos).sum()),
  negative_self_loops=int((a['valid_neg'][...,0]==a['valid_neg'][...,1]).sum()),within_query_duplicate_occurrences=int((np.diff(ordered,axis=1)==0).sum()),
  queries_with_duplicate_negatives=int(np.any(np.diff(ordered,axis=1)==0,axis=1).sum()),negative_unique_pairs=int(len(np.unique(ng))),negative_occurrences=int(ng.size),
  negative_shared_endpoint_fraction=float(shared.mean()),identical_unordered_negative_groups=len(ng)-len(np.unique(ordered,axis=0)),caches=caches)
sources=r/'HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/source_snapshot'
print(json.dumps(dict(datasets=ans,test_arrays_opened=False,new_model_evaluation=False,source_snapshot_exists=sources.exists(),snapshot_files=[str(x.relative_to(r)) for x in sources.glob('*.py')][:25])))
""")
    (OUT/'CANDIDATE_AND_CACHE_AUDIT.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
    s=c.open_sftp();dest=HERE/'reference_code'
    for rel in audit['snapshot_files']:
        if Path(rel).name in ('v16_stage1.py','v17.py','stage0.py'):
            s.get('/home/ubuntu/DCDLP-main/'+rel,str(dest/('historical_'+Path(rel).name)))
    s.close();print(json.dumps(audit))
finally:c.close()
