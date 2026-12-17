"""Lean candidate-masked LOO/ROLE features; same frozen definition as task37."""
import numpy as np
from numba import njit,prange
import loo_features as old

@njit(parallel=True,cache=True)
def compute(ptr,ix,xptr,xix,xval,x,S,normS,pairs,groups=True):
 out=np.zeros((len(pairs),8),np.float32);degree=np.diff(ptr)
 for row in prange(len(pairs)):
  u=min(pairs[row,0],pairs[row,1]);v=max(pairs[row,0],pairs[row,1]);present=old.locate(ptr,ix,u,v)>=0;e=int(present);du=degree[u]-e;dv=degree[v]-e;D=du+dv
  if D==0:continue
  nxu=1. if xptr[u+1]>xptr[u] else 0.;nxv=1. if xptr[v+1]>xptr[v] else 0.;cos=old.dotnodes(xptr,xix,xval,u,v);a=old.dotrow(xptr,xix,xval,u,S[u]);b=old.dotrow(xptr,xix,xval,v,S[u]);c=old.dotrow(xptr,xix,xval,u,S[v]);d=old.dotrow(xptr,xix,xval,v,S[v]);nu=np.sqrt(max(normS[u]**2-2*e*b+e*nxv,0.));nv=np.sqrt(max(normS[v]**2-2*e*c+e*nxu,0.));Tu=a-b-e*(cos-nxv);Tv=c-d-e*(nxu-cos)
  ids=np.empty(D,np.int32);delta=np.empty(D);tau=np.empty(D);at=0
  for side in range(2):
   i=u if side==0 else v;other=v if side==0 else u;count=du if side==0 else dv;n=nu if side==0 else nv;T=Tu if side==0 else Tv;kappa=-.5 if side==0 else .5;before=kappa*T/n if n>1e-12 else 0.
   for edge in range(ptr[i],ptr[i+1]):
    w=ix[edge]
    if w==other:continue
    ids[at]=w;xu=old.dotnodes(xptr,xix,xval,u,w);xv=old.dotnodes(xptr,xix,xval,v,w);t=xu-xv;tau[at]=t;h=old.dotrow(xptr,xix,xval,w,S[i])-e*(xv if side==0 else xu);nw=1. if xptr[w+1]>xptr[w] else 0.;nn=np.sqrt(max(n*n+nw-2*h,0.)) if count>1 else 0.;after=kappa*(T-t)/nn if nn>1e-10 else 0.;delta[at]=before-after;at+=1
  out[row,6]=max(delta.max(),0.);out[row,7]=max(-delta.min(),0.)
  if not groups:continue
  common=np.zeros(D,np.bool_);i=0;j=du
  while i<du and j<D:
   if ids[i]==ids[j]:common[i]=True;common[j]=True;i+=1;j+=1
   elif ids[i]<ids[j]:i+=1
   else:j+=1
  for side in range(2):
   start=0 if side==0 else du;count=du if side==0 else dv;n=nu if side==0 else nv;T=Tu if side==0 else Tv;kappa=-.5 if side==0 else .5;i=u if side==0 else v;other=v if side==0 else u
   for role in range(2):
    number=0;ds=0.
    for j in range(start,start+count):
     if common[j]==(role==0):number+=1;ds+=delta[j]
    if number<2 or number>=count:continue
    value,ok=old.coalition(ids,delta,tau,common,start,count,role==0,i,other,present,S,x,n,T,kappa);out[row,role]+=.5*value;out[row,2+role]+=.5*abs(ds);out[row,4+role]+=.5*np.log1p(number)
 return out
