"""Candidate-masked member add-back. All controls share role and fallback rules."""
import numpy as np
from numba import njit,prange

@njit(parallel=True,cache=True)
def build(ptr,ix,x,keys,off,du,values,sums,n):
 out=np.zeros((len(values),8),np.float32)
 info=np.zeros((len(keys),5),np.int32)
 for row in prange(len(keys)):
  u=keys[row]//n;v=keys[row]%n
  for side in range(2):
   i=u if side==0 else v;other=v if side==0 else u;st=off[row]+(0 if side==0 else du[row]);count=du[row] if side==0 else off[row+1]-off[row]-du[row]
   if not count:continue
   ids=np.empty(count,np.int32);at=0;S=sums[i].copy()
   for e in range(ptr[i],ptr[i+1]):
    w=ix[e]
    if w==other:S-=x[other]
    else:ids[at]=w;at+=1
   norm=np.sqrt(np.dot(S,S));cross=np.dot(x[other],S);own=np.dot(x[i],S);q0=.5*cross/norm if norm>1e-12 else 0.;b0=.5*own/norm if norm>1e-12 else 0.
   group=np.empty(count,np.int32)
   for a in range(count):group[a]=2*int(values[st+a,0]>0)+int(values[st+a,1]>0)
   for lab in range(4):
    total=np.zeros(x.shape[1],np.float64);members=np.empty(count,np.int32);size=0;sq=0.;sb=0.
    for a in range(count):
     if group[a]==lab:members[size]=a;size+=1;total+=x[ids[a]];sq+=values[st+a,0];sb+=values[st+a,1]
    if not (2<=size<count):continue
    R=S-total;nr=np.sqrt(np.dot(R,R));rq=np.dot(x[other],R);rb=np.dot(x[i],R);fq=.5*rq/nr if nr>1e-10 else 0.;fb=.5*rb/nr if nr>1e-10 else 0.;jq=q0-fq-sq;jb=b0-fb-sb
    for a in range(size):
     idx=st+members[a]
     for col in range(0,8,2):out[idx,col]=jq;out[idx,col+1]=jb
    if size==2:info[row,3]+=size;continue
    info[row,0]+=1;info[row,1]+=size
    if nr<=1e-10:info[row,2]+=size
    for a in range(size):
     idx=st+members[a];w=ids[members[a]];npw=np.sqrt(max(nr*nr+np.dot(x[w],x[w])+2*np.dot(R,x[w]),0.));pq=.5*(rq+values[idx,6])/npw if npw>1e-10 else 0.;pb=.5*(rb+values[idx,7])/npw if npw>1e-10 else 0.
     out[idx,0]=pq-fq-values[idx,0];out[idx,1]=pb-fb-values[idx,1]
     out[idx,4]=np.log1p(size);out[idx,5]=size/count
     out[idx,6]=rq/nr if nr>1e-10 else 0.;out[idx,7]=rb/nr if nr>1e-10 else 0.
    # Jointly permute the two K channels only within this endpoint/role.
    perm=np.arange(size);state=(int(min(u,v))*n+int(max(u,v))+20261091+int(i)*101+lab*17)&0xffffffff
    for a in range(size-1,0,-1):
     state=(1664525*state+1013904223)&0xffffffff;b=state%(a+1);tmp=perm[a];perm[a]=perm[b];perm[b]=tmp
    for a in range(size):
     idx=st+members[a];src=st+members[perm[a]];out[idx,2]=out[src,0];out[idx,3]=out[src,1]
     if max(abs(out[idx,0]-out[idx,2]),abs(out[idx,1]-out[idx,3]))>1e-7:info[row,4]+=1
 return out,info
