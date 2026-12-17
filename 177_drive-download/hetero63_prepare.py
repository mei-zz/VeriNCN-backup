# coding: utf-8
"""Build review-only typed inputs from source training files; no test reader."""
from pathlib import Path
from collections import Counter,OrderedDict,defaultdict
import csv,hashlib,json,random,time
import numpy as np
from hetero63_acquire import OUT

def write_json(path,obj):
    with path.open('x',encoding='utf8') as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def ah(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()

def read_source(ds):
    src=OUT/'train_visible_source'/ds;nodes=[];types=[];attr=[];dims=defaultdict(Counter)
    with (src/'node.dat').open(encoding='utf8') as f:
        for line in f:
            row=line.strip().split('\t');idx=int(row[0]);ty=int(row[2]);nodes.append(idx);types.append(ty)
            x=np.fromstring(row[3],sep=',',dtype=np.float32) if len(row)>3 else np.empty(0,np.float32)
            assert np.isfinite(x).all();attr.append(x);dims[ty][len(x)]+=1
    assert sorted(nodes)==list(range(len(nodes)))
    tp=np.empty(len(nodes),np.int64);tp[nodes]=types
    sizes=set(len(x) for x in attr);assert len(sizes)==1,'No shared native attribute width'
    width=next(iter(sizes));x=np.empty((len(nodes),width),np.float32)
    for idx,row in zip(nodes,attr):x[idx]=row
    edges=[];weights=[];order=[]
    with (src/'link.dat').open(encoding='utf8') as f:
        for line in f:
            row=line.split();h,t,r=int(row[0]),int(row[1]),int(row[2]);w=float(row[3]);assert 0<=h<len(nodes) and 0<=t<len(nodes) and np.isfinite(w) and w>0
            edges.append((h,r,t));weights.append(w)
            if r not in order:order.append(r)
    e=np.asarray(edges,np.int64);w=np.asarray(weights,np.float64);schema={}
    for r in order:
        z=e[e[:,1]==r];pair=np.unique(tp[z[:,[0,2]]],axis=0);assert len(pair)==1
        schema[r]=[int(v) for v in pair[0]]
    return e,w,tp,x,schema,order,{str(k):dict(v) for k,v in dims.items()}

def keys_for(edges,symmetric):
    return np.sort(edges[:,[0,2]],axis=1) if symmetric else edges[:,[0,2]]
def native_split_reference(e,order,target):
    rng=random.Random(20261063);tr=[];va=[]
    for r in order:
        z=np.unique(e[e[:,1]==r],axis=0);last=-1
        for h,rr,t in z:
            if h!=last:keep=True;last=h
            else:keep=rng.random()<.9
            if r==target:(tr if keep else va).append((h,rr,t))
    return np.asarray(tr,np.int64),np.asarray(va,np.int64)

def negative_candidates(pos,target,nodes_by_type,tailtype,forbidden,seed):
    rng=np.random.RandomState(seed);tails=nodes_by_type[tailtype];used=defaultdict(set);out=[];tries=0
    for h,r,t in pos:
        for attempt in range(100000):
            v=int(tails[rng.randint(len(tails))]);tries+=1
            if v==h or v in forbidden[int(h)] or v in used[int(h)]:continue
            used[int(h)].add(v);out.append((h,r,v));break
        else:raise RuntimeError('No remaining legal tail')
    return np.asarray(out,np.int64),tries

def main(ds,target):
    t0=time.time();e,w,tp,x,schema,order,dims=read_source(ds);n=len(tp)
    dest=OUT/'draft_protocol_inputs_v2'/ds;dest.mkdir(parents=True,exist_ok=True)
    source_target=np.unique(e[e[:,1]==target],axis=0)
    target_edges=source_target[source_target[:,0]!=source_target[:,2]]
    symmetric=schema[target][0]==schema[target][1]
    pair=keys_for(target_edges,symmetric);groups,inv=np.unique(pair,axis=0,return_inverse=True)
    # New-data DRAFT: exact 10% groups, no label- or validation-performance selection.
    rr=np.random.RandomState(20261063);isvalid=np.zeros(len(groups),bool)
    isvalid[rr.permutation(len(groups))[:int(np.ceil(.1*len(groups)))]]=True
    vrows=isvalid[inv]
    valid=target_edges[vrows];train=target_edges[~vrows]
    base=e[(e[:,1]!=target)&(e[:,0]!=e[:,2])];visible=np.concatenate([base,train]);visible=np.unique(visible,axis=0)
    assert len(valid)>0 and not set(map(tuple,keys_for(train,symmetric)))&set(map(tuple,keys_for(valid,symmetric)))
    allpositive=defaultdict(set)
    for h,r,v in source_target:
        allpositive[int(h)].add(int(v))
        if symmetric:allpositive[int(v)].add(int(h))
    nodes_by_type={int(k):np.where(tp==k)[0] for k in np.unique(tp)}
    valneg,vtries=negative_candidates(valid,target,nodes_by_type,schema[target][1],allpositive,20261163)
    negs={}
    for seed in range(3):negs[seed],_=negative_candidates(train,target,nodes_by_type,schema[target][1],allpositive,20261063+seed)
    np.savez_compressed(str(dest/'VISIBLE_TYPED_DRAFT.npz'),node_types=tp,native_x=x,visible_edges=visible,train_positive=train,valid_positive=valid,valid_negative=valneg,train_negative_seed0=negs[0],train_negative_seed1=negs[1],train_negative_seed2=negs[2])
    # Reference native sampler retains its known-positive collision problem; do not use it.
    nt,nv=native_split_reference(e,order,target);nk0=set(map(tuple,keys_for(nt,symmetric)));nk1=set(map(tuple,keys_for(nv,symmetric)))
    rng=random.Random(20261063);tails=nodes_by_type[schema[target][1]]
    native_neg=[(int(h),int(tails[rng.randrange(len(tails))])) for h,r,v in nv]
    native_collisions=sum(v in allpositive[h] for h,v in native_neg);native_self=sum(h==v for h,v in native_neg)
    rels=[]
    for r in sorted(schema):
        z=e[e[:,1]==r];pairs=set(map(tuple,z[:,[0,2]]));rev=sum((v,h) in pairs for h,v in pairs if h!=v)
        rels.append(dict(relation=r,source_type=schema[r][0],tail_type=schema[r][1],rows=len(z),unique_triples=len(np.unique(z,axis=0)),reverse_rows=rev,self_loops=int((z[:,0]==z[:,2]).sum()),weight_min=float(w[e[:,1]==r].min()),weight_max=float(w[e[:,1]==r].max())))
    record=dict(dataset=ds,status='DRAFT_REVIEW_ONLY_NOT_APPROVED_NOT_TRAINABLE',draft_version='TARGET_FACT_GROUP_V2',node_count=n,node_type_counts={str(k):int(v) for k,v in Counter(tp).items()},native_feature_width=x.shape[1],native_attribute_dimensions_by_type=dims,native_nonfinite=0,native_zero_norm_nodes=int((np.linalg.norm(x,axis=1)==0).sum()) if x.shape[1] else n,source_rows=len(e),relation_schema={str(k):v for k,v in schema.items()},relations=rels,target_relation=target,target_symmetric_fact_group=symmetric,source_target_triples_before_self_filter=len(source_target),source_target_self_loops_excluded=int((source_target[:,0]==source_target[:,2]).sum()),source_target_triples=len(target_edges),source_target_fact_groups=len(groups),draft_train_target_triples=len(train),draft_valid_target_triples=len(valid),draft_valid_fact_groups=int(isvalid.sum()),draft_visible_graph_triples=len(visible),draft_train_valid_inverse_overlap=0,source_self_loops=int((e[:,0]==e[:,2]).sum()),draft_valid_self_loops=int((valid[:,0]==valid[:,2]).sum()),draft_visible_self_loops=int((visible[:,0]==visible[:,2]).sum()),native_reference_train_valid_inverse_overlap=len(nk0&nk1),native_reference_valid_queries=len(nv),native_reference_negative_positive_collisions=native_collisions,native_reference_negative_self_loops=native_self,negative_exclusion_scope='ALL target positives in supplied public upstream training source, including DRAFT validation positives; not test. This is a protocol change pending explicit approval.',negative_validation_attempts=vtries,train_negative_shape_by_seed={str(k):list(v.shape) for k,v in negs.items()},array_hashes={k:ah(v) for k,v in dict(node_types=tp,native_x=x,visible_edges=visible,train_positive=train,valid_positive=valid,valid_negative=valneg,**{'train_negative_seed%d'%s:negs[s] for s in range(3)}).items()},neural_training=0,cpu_model_fits=0,test_member_opened=False,elapsed_seconds=time.time()-t0)
    write_json(dest/'DRAFT_MANIFEST.json',record)
    # Attributes are absent, not all-zero manufactured native attributes.
    write_json(dest/'ATTRIBUTE_AVAILABILITY.json',dict(native_attributes_available=bool(x.shape[1]),native_width=x.shape[1],candidate_adaptation='LastFM requires an explicitly approved common featureless-input convention; do not supply constant features and hide scalar-L3 degeneration' if not x.shape[1] else 'Use native 200-dimensional rows, shared by every arm. Same width alone does not establish semantic provenance.',adaptation_approved=False))
    print(json.dumps({k:v for k,v in record.items() if k not in ['array_hashes','relations','native_attribute_dimensions_by_type']},ensure_ascii=True))
if __name__=='__main__':
    main('LastFM',0);main('PubMed',2)
