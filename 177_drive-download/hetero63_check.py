# coding: utf-8
from pathlib import Path
from collections import defaultdict
import ast,importlib.util,json,time
import numpy as np
from hetero63_acquire import OUT

REPO=Path('E:/我的资料库/Documents/Downloads/DCDLP-main')
MODULE=REPO/'RACE_HETERO_PROTOCOL_PREPARATION_20261025/typed_input_adapter.py'
s=importlib.util.spec_from_file_location('typed_adapter63',str(MODULE));mod=importlib.util.module_from_spec(s);s.loader.exec_module(mod)

def ah(a):
    import hashlib
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
if __name__=='__main__':
    started=time.time();results=[]
    # Run the historical feature FUNCTIONS only, not their module-level cache/training code.
    original=REPO/'PAPER_CONTEXT_CONTRAST_20261017/experiment.py'
    tree=ast.parse(original.read_text(encoding='utf8'))
    funcs=[z for z in tree.body if isinstance(z,ast.FunctionDef) and z.name in ('contexts','features')]
    env={'np':np};exec(compile(ast.Module(body=funcs),str(original),'exec'),env)
    for ds in ['LastFM','PubMed']:
        p=OUT/'draft_protocol_inputs_v2'/ds;j=json.loads((p/'DRAFT_MANIFEST.json').read_text(encoding='utf8'))
        with np.load(p/'VISIBLE_TYPED_DRAFT.npz',allow_pickle=False) as z:a={k:z[k] for k in z.files}
        assert set(a)==set(j['array_hashes'])
        assert all(ah(v)==j['array_hashes'][k] for k,v in a.items())
        adapter=mod.TypedInputAdapter(a['visible_edges'],a['node_types'],j['relation_schema'],j['target_relation'],j['target_symmetric_fact_group'])
        try:mod.load_released_inputs(p)
        except RuntimeError:release_blocked=True
        else:raise AssertionError('Unapproved draft could be loaded for training')
        if ds=='LastFM':
            rng=np.random.RandomState(20261063);x=rng.normal(size=(len(a['node_types']),64)).astype(np.float32)
            x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
            np.save(str(p/'FIXED_RANDOM_ID64_DRAFT.npy'),x)
            convention='DRAFT fixed random ID64, NOT native semantic attributes; requires approval'
        else:x=a['native_x'];convention='native 200-dimensional supplied features'
        # Both training positives and validation candidates are exercised without fitting.
        queries=np.concatenate([a['train_positive'][:8],a['valid_positive'][:8],a['valid_negative'][:8]])
        original_error=[];inverse_error=[];raw=[]
        for u,r,v in queries:
            arcs=adapter.masked_arcs(u,r,v);edge=adapter.flat_context_edges(u,r,v)
            assert not np.any(np.all(edge==np.sort([u,v]),axis=1))
            f=adapter.scalar_l3_features(x,u,r,v)
            fi=adapter.scalar_l3_features(x,v,r+adapter.inverse_offset,u)
            aa=dict(x=x,train=edge);xx,ss,dd,kk,_=env['contexts'](aa)
            ref=env['features'](np.array([min(u,v)*len(x)+max(u,v)]),xx,ss,dd,kk)[0][[0,4]]
            original_error.append(float(abs(f-ref).max()));inverse_error.append(float(abs(f-fi).max()));raw.append(f)
        source=p.parent.parent/'train_visible_source'/ds/'link.dat'
        forbidden=defaultdict(set)
        with source.open(encoding='utf8') as f:
            for line in f:
                h,t,r=line.split()[:3];h,t,r=int(h),int(t),int(r)
                if r==adapter.target:
                    forbidden[h].add(t)
                    if adapter.symmetric:forbidden[t].add(h)
        for name in ['valid_negative','train_negative_seed0','train_negative_seed1','train_negative_seed2']:
            z=a[name];assert not np.any(z[:,0]==z[:,2])
            assert all(int(v) not in forbidden[int(u)] for u,r,v in z)
            ht,tt=adapter.schema[adapter.target]
            assert np.all(a['node_types'][z[:,0]]==ht) and np.all(a['node_types'][z[:,2]]==tt)
            assert len(np.unique(z,axis=0))==len(z)
        # Invalid relation IDs and swapped cross-type queries must be rejected.
        u,r,v=queries[0]
        try:adapter.normalise_query(u,r+1000,v)
        except ValueError:pass
        else:raise AssertionError('Unknown relation accepted')
        if ds=='LastFM':
            try:adapter.normalise_query(v,r,u)
            except ValueError:pass
            else:raise AssertionError('Illegal type direction accepted')
        rows=np.asarray(raw)
        assert max(original_error)<1e-6 and max(inverse_error)<1e-12
        results.append(dict(dataset=ds,draft_input_convention=convention,queries_checked=len(queries),max_difference_from_original_scalar_l3=max(original_error),max_inverse_consistency_error=max(inverse_error),sample_r_variance=float(rows[:,1].var()),negative_arrays_checked=4,negative_known_source_positive_collisions=0,invalid_relation_rejected=True,training_release_blocked=release_blocked,target_and_inverse_mask_passed=True,derived_context_rebuilt_from_masked_projection=True,typed_neural_encoder_implemented=False,original_core_modified=False))
    # Catch the case where typed projection cannot preserve other observed relations.
    toy=mod.TypedInputAdapter(np.array([[0,0,1],[0,1,1]]),np.array([0,1]),{0:[0,1],1:[0,1]},0)
    try:toy.flat_context_edges(0,0,1)
    except ValueError:parallel_rejected=True
    else:raise AssertionError('Parallel typed relation silently collapsed')
    record=dict(state='PASS_INPUT_ADAPTER_ONLY',datasets=results,parallel_relation_ambiguity_rejected=parallel_rejected,training=0,test_opened=False,elapsed_seconds=time.time()-started)
    with (OUT/'ADAPTER_AND_DRAFT_PROTOCOL_CHECKS.json').open('x',encoding='utf8') as f:json.dump(record,f,indent=2)
    print(json.dumps(record))
