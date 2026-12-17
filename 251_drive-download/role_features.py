"""Exact common/exclusive role means and a cardinality-preserving sham."""
import numpy as np
from numba import njit,prange
ARMS=['ROLE','RAW_ROLE','ROLE_SHUFFLE']
def values(raw,arm):
 return np.asarray(raw[:,[0,1] if arm=='ROLE' else [2,3] if arm=='RAW_ROLE' else [4,5]],dtype=np.float32)
@njit
def summarize(sums,counts):
 c,u,v=counts[0],counts[1],counts[2]
 cu=sums[0,0]/c if c else 0.;cv=sums[0,1]/c if c else 0.
 uu=sums[1,0]/u if u else 0.;uv=sums[1,1]/u if u else 0.;vu=sums[2,0]/v if v else 0.;vv=sums[2,1]/v if v else 0.
 ownu=(sums[0,0]+sums[1,0])/(c+u) if c+u else 0.;ownv=(sums[0,1]+sums[2,1])/(c+v) if c+v else 0.
 rawc=.5*(cu+cv) if c else 0.;rawe=.5*(uv+vu)
 tc=rawc-.5*(ownu+ownv) if c else 0.;te=rawe-.5*(uu+vv)
 return tc,te,rawc,rawe
@njit
def step(state):
 state^=state<<np.uint64(13);state^=state>>np.uint64(7);state^=state<<np.uint64(17);return state
@njit(parallel=True)
def many(ptr,ix,xptr,xix,xval,xdense,pairs):
 n=xdense.shape[0];out=np.zeros((len(pairs),9),np.float32)
 for row in prange(len(pairs)):
  u0,v0=pairs[row,0],pairs[row,1];u=min(u0,v0);v=max(u0,v0);i=ptr[u];j=ptr[v];ie=ptr[u+1];je=ptr[v+1];cap=ie-i+je-j;union=np.empty(cap,np.int64);role=np.empty(cap,np.int64);L=0
  while i<ie or j<je:
   if i<ie and ix[i]==v:i+=1;continue
   if j<je and ix[j]==u:j+=1;continue
   a=ix[i] if i<ie else n+1;b=ix[j] if j<je else n+1
   if a==b:union[L]=a;role[L]=0;i+=1;j+=1
   elif a<b:union[L]=a;role[L]=1;i+=1
   else:union[L]=b;role[L]=2;j+=1
   L+=1
  sums=np.zeros((3,2),np.float64);counts=np.zeros(3,np.int64);du=np.zeros(L,np.float64);dv=np.zeros(L,np.float64)
  for k in range(L):
   w=union[k];su=0.;sv=0.
   for q in range(xptr[u],xptr[u+1]):su+=xval[q]*xdense[w,xix[q]]
   for q in range(xptr[v],xptr[v+1]):sv+=xval[q]*xdense[w,xix[q]]
   du[k]=su;dv[k]=sv;rr=role[k];sums[rr,0]+=su;sums[rr,1]+=sv;counts[rr]+=1
  tc,te,rc,re=summarize(sums,counts);out[row,0]=tc;out[row,1]=te;out[row,2]=rc;out[row,3]=re
  perm=np.arange(L);state=np.uint64(u*n+v)^np.uint64(0x9e3779b97f4a7c15)^np.uint64(20261020)
  for k in range(L-1,0,-1):
   state=step(state);q=int(state%np.uint64(k+1));temp=perm[k];perm[k]=perm[q];perm[q]=temp
  fake=np.zeros((3,2),np.float64)
  for k in range(L):
   rr=0 if k<counts[0] else 1 if k<counts[0]+counts[1] else 2;q=perm[k];fake[rr,0]+=du[q];fake[rr,1]+=dv[q]
  ft,fe,_,_=summarize(fake,counts);out[row,4]=ft;out[row,5]=fe;out[row,6:9]=counts
 return out
def brute(g,x,pairs):
 rr=[]
 for u,v in pairs:
  Nu=set(g.getrow(u).indices)-{v};Nv=set(g.getrow(v).indices)-{u};C=Nu&Nv;U=Nu-C;V=Nv-C;sets=[C,U,V];sums=np.zeros((3,2));counts=np.array([len(z) for z in sets])
  for j,ids in enumerate(sets):
   if ids:mean=x[sorted(ids)].sum(0);sums[j]=[x[u]@mean,x[v]@mean]
  rr.append(summarize.py_func(sums,counts))
 return np.asarray(rr)
