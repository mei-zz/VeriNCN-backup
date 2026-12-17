"""Exact count-only raw-star statistics, without Cartesian token materialization."""
from pathlib import Path
import json,time,hashlib
import numpy as np
from scipy.sparse import csr_matrix
from numba import njit,prange

@njit(cache=True)
def contains(ptr,idx,u,v):
    lo=ptr[u];hi=ptr[u+1]
    while lo<hi:
        mid=(lo+hi)//2
        if idx[mid]<v:lo=mid+1
        else:hi=mid
    return lo<ptr[u+1] and idx[lo]==v

@njit(cache=True,parallel=True)
def exact_counts(keys,n,ap,ai,mp,mi,mv):
    out=np.zeros((len(keys),2),np.int64)
    for k in prange(len(keys)):
        u=keys[k]//n;v=keys[k]%n;masked=contains(ap,ai,u,v)
        i=mp[u];j=mp[v];T=0;S=0
        while i<mp[u+1] and j<mp[v+1]:
            w=mi[i];z=mi[j]
            if w<z:i+=1
            elif z<w:j+=1
            else:
                if w!=u and w!=v:
                    left=mv[i]-(1 if masked and contains(ap,ai,v,w) else 0)
                    right=mv[j]-(1 if masked and contains(ap,ai,u,w) else 0)
                    if left>0 and right>0:T+=left*right;S+=1
                i+=1;j+=1
        out[k,0]=T;out[k,1]=S
    return out

def graph_matrices(edges,n):
    edges=np.asarray(edges,np.int64);r=np.r_[edges[:,0],edges[:,1]];c=np.r_[edges[:,1],edges[:,0]]
    A=csr_matrix((np.ones(len(r),np.int64),(r,c)),shape=(n,n));A.data[:]=1;A.setdiag(0);A.eliminate_zeros();A.sort_indices()
    M=(2*A+A@A).tocsr();M.setdiag(0);M.eliminate_zeros();M.sort_indices()
    return A,M

def counts(A,M,keys):return exact_counts(np.asarray(keys,np.int64),A.shape[0],A.indptr,A.indices,M.indptr,M.indices,M.data)

def brute(edges,n,u,v):
    # Physical target deletion followed by literal raw-star pair enumeration.
    adj=[set() for _ in range(n)]
    for x,y in edges:
        if {int(x),int(y)}=={u,v}:continue
        adj[int(x)].add(int(y));adj[int(y)].add(int(x))
    stars=[s|{i} for i,s in enumerate(adj)];T=0;S=0
    for w in range(n):
        if w in (u,v):continue
        left=[e for e in stars if u in e and w in e];right=[e for e in stars if v in e and w in e]
        t=sum(1 for e in left for f in right)
        T+=t;S+=int(t>0)
    return np.array([T,S],np.int64)

def sanity():
    rng=np.random.default_rng(6419);cases=0
    for _ in range(100):
        n=int(rng.integers(4,12));edges=np.array([(i,j) for i in range(n) for j in range(i+1,n) if rng.random()<.3],np.int64).reshape(-1,2)
        A,M=graph_matrices(edges,n)
        allkeys=np.array([u*n+v for u in range(n) for v in range(n) if u!=v],np.int64)
        values=counts(A,M,allkeys);lookup={int(k):val for k,val in zip(allkeys,values)}
        for u in range(n):
            for v in range(u+1,n):
                got=np.array([lookup[u*n+v],lookup[v*n+u]]);want=brute(edges,n,u,v)
                assert np.array_equal(got[0],want) and np.array_equal(got[1],want),(edges,u,v,got,want)
                cases+=1
    return {'state':'PASS','random_graphs':100,'pairs':cases,'physical_target_deletion':True,'raw_star_cartesian_brute':True,'endpoint_swap':True}

def keypairs(edges,n):
    e=np.asarray(edges,np.int64).reshape(-1,2)
    return np.minimum(e[:,0],e[:,1])*n+np.maximum(e[:,0],e[:,1])

def prepare(task):
    task=Path(task);dest=task/'runtime/features';dest.mkdir(parents=True,exist_ok=True)
    if (dest/'READY.json').exists():return json.loads((dest/'READY.json').read_text())
    started=time.time();audit=sanity();(dest/'EXACTNESS.json').write_text(json.dumps(audit,indent=2))
    with np.load(task/'common_inputs/actor.npz',allow_pickle=False) as z:
        assert set(z.files)=={'x','train','valid_pos','valid_neg'}
        a={k:z[k] for k in z.files}
    n=len(a['x']);A,M=graph_matrices(a['train'],n)
    hard=np.load(task/'common_inputs/hard_neg.npy',mmap_mode='r');assert hard.shape[0]==len(a['valid_pos']) and hard.shape[-1]==2
    pieces=[keypairs(a['train'],n),keypairs(a['valid_pos'],n),keypairs(a['valid_neg'],n),keypairs(hard,n)]
    for seed in range(3):
        ng=np.load(task/f'common_inputs/negatives_seed{seed}.npy',mmap_mode='r');assert ng.shape==(100,len(a['train']),2)
        pieces.append(np.unique(keypairs(ng,n)))
    keys=np.unique(np.concatenate(pieces));del pieces
    c=counts(A,M,keys);x=np.asarray(a['x'],np.float32).copy();x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
    co=np.empty(len(keys),np.float32)
    for start in range(0,len(keys),2048):
        k=keys[start:start+2048];co[start:start+2048]=np.einsum('ij,ij->i',x[k//n],x[k%n])
    raw=np.c_[np.log1p(c.astype(np.float64)),co.astype(np.float64)]
    for seed in range(3):
        freq=np.zeros(len(keys),np.int64);ix=np.searchsorted(keys,keypairs(a['train'],n));np.add.at(freq,ix,100)
        ng=np.load(task/f'common_inputs/negatives_seed{seed}.npy',mmap_mode='r')
        for ep in range(100):np.add.at(freq,np.searchsorted(keys,keypairs(ng[ep],n)),1)
        mean=np.dot(freq,raw)/freq.sum();std=np.maximum(np.sqrt(np.dot(freq,(raw-mean)**2)/freq.sum()),1e-6)
        (dest/f'norm_seed{seed}.json').write_text(json.dumps({'mean':mean.tolist(),'std':std.tolist(),'fit':'100epoch actual train positive+negative occurrences only','occurrences':int(freq.sum())},indent=2))
    np.save(dest/'keys.npy',keys);np.save(dest/'counts.npy',c);np.save(dest/'cosine.npy',co)
    total=sum(p.stat().st_size for p in dest.glob('*') if p.is_file());assert total<2*1024**3,'CACHE_LIMIT'
    ready={'state':'PASS','dataset':'actor','keys':len(keys),'matrix_nonzeros':int(M.nnz),'cache_bytes':total,'seconds':time.time()-started,'input_hashes':{k:hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest() for k,v in a.items()},'hard_hash':hashlib.sha256(np.ascontiguousarray(hard).tobytes()).hexdigest(),'count_semantics':'m=2A+A² offdiag; exact physical candidate masking; T product sum,S shared support','test_opened':False,'sealed_opened':False,'sanity':audit}
    (dest/'READY.json').write_text(json.dumps(ready,indent=2));return ready
