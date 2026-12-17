"""Exact candidate-local simple paths, bidirectional meet-in-the-middle, L=3/4."""
import numpy as np
from numba import njit,prange

def adjacency(n,edges):
    ee=np.unique(np.vstack((edges,edges[:,::-1])),axis=0)
    ee=ee[np.lexsort((ee[:,1],ee[:,0]))]
    return np.r_[0,np.cumsum(np.bincount(ee[:,0],minlength=n))].astype(np.int64),ee[:,1].astype(np.int64)

@njit(cache=True)
def has(ptr,mem,a,b):
    lo,hi=ptr[a],ptr[a+1]
    while lo<hi:
        mid=(lo+hi)//2
        if mem[mid]<b:lo=mid+1
        else:hi=mid
    return lo<ptr[a+1] and mem[lo]==b

@njit(cache=True)
def frontier(ptr,mem,u,v,n):
    capacity=0
    for i in range(ptr[u],ptr[u+1]):
        a=mem[i]
        if a!=v:capacity+=ptr[a+1]-ptr[a]
    out=np.empty(capacity,np.int64);k=0
    for i in range(ptr[u],ptr[u+1]):
        a=mem[i]
        if a==v:continue
        for j in range(ptr[a],ptr[a+1]):
            w=mem[j]
            if w==u or w==v:continue
            out[k]=w*n+a;k+=1
    return np.sort(out[:k])

@njit(cache=True)
def one(ptr,mem,u,v,n,emit,out3,out4,start3,start4):
    p3=0;p4=0
    for i in range(ptr[u],ptr[u+1]):
        a=mem[i]
        if a==v:continue
        for j in range(ptr[a],ptr[a+1]):
            b=mem[j]
            if b==u or b==v:continue
            if has(ptr,mem,b,v):
                if emit:
                    out3[start3+p3,0]=u;out3[start3+p3,1]=a;out3[start3+p3,2]=b;out3[start3+p3,3]=v
                p3+=1
    left=frontier(ptr,mem,u,v,n);right=frontier(ptr,mem,v,u,n)
    i=0;j=0
    while i<len(left) and j<len(right):
        w=left[i]//n;z=right[j]//n
        if w<z:i+=1;continue
        if w>z:j+=1;continue
        ii=i+1;jj=j+1
        while ii<len(left) and left[ii]//n==w:ii+=1
        while jj<len(right) and right[jj]//n==w:jj+=1
        if not emit:
            equal=0;aidx=i;bidx=j
            while aidx<ii and bidx<jj:
                a=left[aidx]%n;b=right[bidx]%n
                if a==b:equal+=1;aidx+=1;bidx+=1
                elif a<b:aidx+=1
                else:bidx+=1
            p4+=(ii-i)*(jj-j)-equal
        else:
            for ai in range(i,ii):
                a=left[ai]%n
                for bi in range(j,jj):
                    b=right[bi]%n
                    if a==b:continue
                    out4[start4+p4,0]=u;out4[start4+p4,1]=a;out4[start4+p4,2]=w;out4[start4+p4,3]=b;out4[start4+p4,4]=v
                    p4+=1
        i=ii;j=jj
    return p3,p4,max(len(left),len(right))

@njit(parallel=True,cache=True)
def counts(ptr,mem,keys,n):
    out=np.empty((len(keys),3),np.int64);empty=np.empty((0,5),np.int32)
    for k in prange(len(keys)):
        out[k]=one(ptr,mem,keys[k]//n,keys[k]%n,n,False,empty,empty,0,0)
    return out

@njit(parallel=True,cache=True)
def fill(ptr,mem,keys,n,off3,off4,out3,out4):
    observed=np.empty((len(keys),2),np.int64)
    for k in prange(len(keys)):
        c3,c4,_=one(ptr,mem,keys[k]//n,keys[k]%n,n,True,out3,out4,off3[k],off4[k])
        observed[k,0]=c3;observed[k,1]=c4
    return observed

def brute(ptr,mem,u,v,L):
    found=[]
    def visit(path):
        if len(path)==L+1:
            if path[-1]==v:found.append(tuple(path))
            return
        for w in mem[ptr[path[-1]]:ptr[path[-1]+1]]:
            w=int(w)
            if w in path or (w==v and len(path)!=L):continue
            if {path[-1],w}=={u,v}:continue
            visit(path+[w])
    visit([u]);return sorted(found)

def sanity():
    rng=np.random.RandomState(300101);graphs=[];pairs=0
    for n in (4,5,6,8,10):
        for rep in range(4):
            edges=np.asarray([(u,v) for u in range(n) for v in range(u+1,n) if rng.rand()<.35],np.int64).reshape(-1,2)
            ptr,mem=adjacency(n,edges);keys=np.asarray([u*n+v for u in range(n) for v in range(u+1,n)],np.int64)
            cc=counts(ptr,mem,keys,n);offs=[np.r_[0,np.cumsum(cc[:,j])] for j in (0,1)]
            out=[np.zeros((int(o[-1]),j+4),np.int32) for j,o in enumerate(offs)]
            observed=fill(ptr,mem,keys,n,*offs,*out)
            assert np.array_equal(observed,cc[:,:2])
            for k,key in enumerate(keys):
                u,v=divmod(int(key),n)
                for j,L in enumerate((3,4)):
                    paths=[tuple(map(int,row)) for row in out[j][offs[j][k]:offs[j][k+1]]]
                    assert sorted(paths)==brute(ptr,mem,u,v,L)
                    assert sorted(tuple(reversed(t)) for t in paths)==brute(ptr,mem,v,u,L)
                    for p in paths:
                        assert len(set(p))==L+1
                        assert all({a,b}!={u,v} for a,b in zip(p,p[1:]))
                pairs+=1
            graphs.append({'n':n,'edges':len(edges),'pairs':len(keys)})
    return {'state':'PASS','random_graphs':graphs,'candidate_pairs':pairs,'reference':'Independent brute-force DFS; all pairs, both orientations, existing and absent target edges','no_repeat_no_backtrack_no_target_edge':True,'test_opened':False}
