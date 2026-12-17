"""Exact candidate-masked signed two-channel coalition remainder; no labels."""
import numpy as np
from numba import njit,prange

@njit(parallel=True,cache=True)
def build(ptr,ix,x,keys,off,du,values,sums,n):
 out=np.zeros((len(values),6),np.float32);proper=np.zeros(len(keys),np.int32)
 for row in prange(len(keys)):
  u=keys[row]//n;v=keys[row]%n
  for side in range(2):
   i=u if side==0 else v;other=v if side==0 else u;st=off[row]+(0 if side==0 else du[row]);count=du[row] if side==0 else off[row+1]-off[row]-du[row]
   if count==0:continue
   ids=np.empty(count,np.int32);at=0;S=sums[i].copy()
   for e in range(ptr[i],ptr[i+1]):
    w=ix[e]
    if w==other:S-=x[other]
    else:ids[at]=w;at+=1
   norm=np.sqrt(np.dot(S,S));cross=np.dot(x[other],S);own=np.dot(x[i],S);q0=.5*cross/norm if norm>1e-12 else 0.;b0=.5*own/norm if norm>1e-12 else 0.
   groups=np.empty(count,np.int32);perm=np.arange(count)
   for a in range(count):groups[a]=2*int(values[st+a,0]>0)+int(values[st+a,1]>0)
   state=(int(keys[row])+20261081+int(i)*101)&0xffffffff
   for a in range(count-1,0,-1):
    state=(1664525*state+1013904223)&0xffffffff;b=state%(a+1);tmp=perm[a];perm[a]=perm[b];perm[b]=tmp
   for mode in range(2):
    for group in range(4):
     total=np.zeros(x.shape[1],np.float64);nC=0;sq=0.;sb=0.
     for a in range(count):
      label=groups[a] if mode==0 else groups[perm[a]]
      if label==group:total+=x[ids[a]];nC+=1;sq+=values[st+a,0];sb+=values[st+a,1]
     # Singletons and full-neighborhood removal carry no proper-coalition interaction.
     jq=0.;jb=0.
     if 2<=nC<count:
      rem=S-total;nn=np.sqrt(np.dot(rem,rem));qa=.5*np.dot(x[other],rem)/nn if nn>1e-10 else 0.;ba=.5*np.dot(x[i],rem)/nn if nn>1e-10 else 0.;jq=q0-qa-sq;jb=b0-ba-sb
      if mode==0:proper[row]+=1
     for a in range(count):
      label=groups[a] if mode==0 else groups[perm[a]]
      if label==group:
       if mode==0:out[st+a,0]=jq;out[st+a,1]=jb;out[st+a,2]=sq/nC;out[st+a,3]=sb/nC
       else:out[st+a,4]=jq;out[st+a,5]=jb
 return out,proper
