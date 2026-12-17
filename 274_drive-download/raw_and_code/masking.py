"""Candidate target deletion for the official closed-ball MinHash/HLL sketches."""
import numpy as np
from numba import njit,prange

@njit(cache=True,parallel=True)
def masked_sketches(pairs,ptr,idx,m0,h0,m1,h1,hops):
    b=len(pairs);n=len(ptr)-1;p=m0.shape[1];q=h0.shape[1]
    mm=np.empty((hops+1,2*b,p),np.int64)
    hh=np.empty((hops+1,2*b,q),np.int8)
    for row in prange(b):
        for side in range(2):
            u=pairs[row,side];v=pairs[row,1-side];out=2*row+side
            for k in range(hops+1):
                mm[k,out,:]=m0[u];hh[k,out,:]=h0[u]
            seen=np.zeros(n,np.uint8);seen[u]=1
            for j in range(ptr[u],ptr[u+1]):
                a=idx[j]
                if a==v:continue
                seen[a]=1
                for z in range(p):mm[1,out,z]=min(mm[1,out,z],m0[a,z])
                for z in range(q):hh[1,out,z]=max(hh[1,out,z],h0[a,z])
                if hops>=2:
                    for z in range(p):mm[2,out,z]=min(mm[2,out,z],m1[a,z])
                    for z in range(q):hh[2,out,z]=max(hh[2,out,z],h1[a,z])
                if hops==3:
                    for jj in range(ptr[a],ptr[a+1]):seen[idx[jj]]=1
            if hops==3:
                mm[3,out,:]=mm[1,out,:];hh[3,out,:]=hh[1,out,:]
                # Exact masked radius-2 ball, union the unaffected radius-1 sketches.
                # Omit u because its unmasked radius-1 ball contains the removed v.
                # If v is reached by a valid two-hop path, its extra u is already present.
                for a in range(n):
                    if a==u or seen[a]==0:continue
                    for z in range(p):mm[3,out,z]=min(mm[3,out,z],m1[a,z])
                    for z in range(q):hh[3,out,z]=max(hh[3,out,z],h1[a,z])
    return mm,hh
