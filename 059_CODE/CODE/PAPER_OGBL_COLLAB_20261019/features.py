"""Exact graph-derived frozen features. Multiplicity-compressed R tokens, no cap."""
import numpy as np
from numba import njit,prange

@njit(cache=True)
def has(ptr,ix,u,v):
    a=ix[ptr[u]:ptr[u+1]];j=np.searchsorted(a,v)
    return j<len(a) and a[j]==v

@njit(cache=True)
def frontier(ptr,ix,u,v,n,closed=False):
    # open paths u-a-w; closed adds the two direct-edge star identities.
    size=0
    for j in range(ptr[u],ptr[u+1]):
        a=ix[j]
        if a!=v:size+=ptr[a+1]-ptr[a]+(2 if closed else 0)
    z=np.empty(size,np.int64);k=0
    for j in range(ptr[u],ptr[u+1]):
        a=ix[j]
        if a==v:continue
        for h in range(ptr[a],ptr[a+1]):
            w=ix[h]
            if w!=u and w!=v:z[k]=w*n+a;k+=1
        if closed:
            z[k]=a*n+u;z[k+1]=a*n+a;k+=2
    return np.sort(z[:k])

@njit(cache=True)
def overlap_sorted(a,b):
    i=j=count=0
    while i<len(a) and j<len(b):
        if a[i]==b[j]:count+=1;i+=1;j+=1
        elif a[i]<b[j]:i+=1
        else:j+=1
    return count

@njit(cache=True)
def one(ptr,ix,u,v,n,degree,dist):
    if u>v:u,v=v,u
    target=has(ptr,ix,u,v)
    du=degree[u]-int(target);dv=degree[v]-int(target)
    # Frozen GRAPH uses open-star two-section; no match to ordinary CN assumed.
    l=frontier(ptr,ix,u,v,n,False);r=frontier(ptr,ix,v,u,n,False)
    lu=np.unique(l//n);ru=np.unique(r//n);Sg=overlap_sorted(lu,ru)
    # gu/gv in frozen kernel additionally retain the opposite endpoint if reached.
    cn=overlap_sorted(ix[ptr[u]:ptr[u+1]],ix[ptr[v]:ptr[v+1]])
    dg_u=len(lu)+int(cn>0);dg_v=len(ru)+int(cn>0)
    G=np.array([np.log1p(Sg),Sg/max(min(dg_u,dg_v),1)],np.float32)
    P3=0;su=0;sv=0
    cu=np.zeros(len(ix[ptr[u]:ptr[u+1]]),np.int64)
    cv=np.zeros(len(ix[ptr[v]:ptr[v+1]]),np.int64)
    nu=ix[ptr[u]:ptr[u+1]];nv=ix[ptr[v]:ptr[v+1]]
    for a in range(len(nu)):
        aa=nu[a]
        if aa==v:continue
        for b in range(len(nv)):
            bb=nv[b]
            if bb==u or aa==bb:continue
            if has(ptr,ix,aa,bb):cu[a]+=1;cv[b]+=1;P3+=1
    su=(cu*cu).sum();sv=(cv*cv).sum()
    d1=P3*P3/su if P3 else 0.;d2=P3*P3/sv if P3 else 0.
    P=np.array([np.log1p((d1+d2)/2),np.log1p(abs(d1-d2))],np.float32)
    P4=0;i=j=0
    while i<len(l) and j<len(r):
        w=l[i]//n;z=r[j]//n
        if w<z:i+=1;continue
        if w>z:j+=1;continue
        ii=i+1;jj=j+1
        while ii<len(l) and l[ii]//n==w:ii+=1
        while jj<len(r) and r[jj]//n==w:jj+=1
        P4+=(ii-i)*(jj-j)-overlap_sorted(l[i:ii]%n,r[j:jj]%n)
        i=ii;j=jj
    # Closed-star support intersection, aggregating identical unordered size pairs.
    l=frontier(ptr,ix,u,v,n,True);r=frontier(ptr,ix,v,u,n,True)
    mult={np.int64(-1):np.int64(0)};del mult[np.int64(-1)]
    i=j=S=T=0;radix=int(dist[-1])+1
    while i<len(l) and j<len(r):
        w=l[i]//n;z=r[j]//n
        if w<z:i+=1;continue
        if w>z:j+=1;continue
        ii=i+1;jj=j+1
        while ii<len(l) and l[ii]//n==w:ii+=1
        while jj<len(r) and r[jj]//n==w:jj+=1
        hu={np.int64(-1):np.int64(0)};hv={np.int64(-1):np.int64(0)};del hu[np.int64(-1)];del hv[np.int64(-1)]
        for h in range(i,ii):
            c=l[h]%n;s=degree[c]+1-int(target and (c==u or c==v))
            if s>1:hu[s]=hu.get(s,0)+1
        for h in range(j,jj):
            c=r[h]%n;s=degree[c]+1-int(target and (c==u or c==v))
            if s>1:hv[s]=hv.get(s,0)+1
        if len(hu) and len(hv):
            S+=1
            for aa,ac in hu.items():
                for bb,bc in hv.items():
                    key=min(aa,bb)*radix+max(aa,bb);weight=ac*bc
                    mult[key]=mult.get(key,0)+weight;T+=weight
        i=ii;j=jj
    kk=np.sort(np.array(list(mult.keys()),np.int64));tok=np.empty((len(kk),6),np.float32);weights=np.empty(len(kk),np.int64)
    for h in range(len(kk)):
        a=kk[h]//radix;b=kk[h]%radix
        aa=np.searchsorted(dist,a,side='right')/max(len(dist),1);bb=np.searchsorted(dist,b,side='right')/max(len(dist),1)
        tok[h]=np.array([aa+bb,abs(aa-bb),aa*bb,0.,0.,0.],np.float32);weights[h]=mult[kk[h]]
    aa=ra=0.
    for w in nu:
        if has(ptr,ix,v,w):aa+=1./np.log(degree[w]+1.);ra+=1./degree[w]
    lo=min(du,dv);hi=max(du,dv)
    st=np.array([np.log1p(cn),np.log1p(aa),np.log1p(ra),np.log1p(lo),np.log1p(hi),np.log1p(du+dv),np.log1p(abs(du-dv)),np.log1p(P3),np.log1p(P4),np.log1p(T),np.log1p(S),2. if cn else (3. if P3 else (4. if P4 else 5.))],np.float32)
    # deg_u/deg_v sorted => same convention as canonical u<v gate source.
    # Existing gate used canonical endpoint degrees rather than sorted degrees.
    st[3]=np.log1p(du);st[4]=np.log1p(dv)
    return tok,weights,G,P,st,np.array([T,S],np.int64)

@njit(parallel=True,cache=True)
def many(ptr,ix,pairs,n,degree,dist):
    dummy=(np.empty((0,6),np.float32),np.empty(0,np.int64),np.zeros(2,np.float32),np.zeros(2,np.float32),np.zeros(12,np.float32),np.zeros(2,np.int64))
    result=[dummy for _ in range(len(pairs))]
    for i in prange(len(pairs)):
        result[i]=one(ptr,ix,int(pairs[i,0]),int(pairs[i,1]),n,degree,dist)
    return result
