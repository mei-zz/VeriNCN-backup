import numpy as np
from numba import njit,prange

@njit(cache=True)
def locate(ptr,ix,u,v):
 lo=ptr[u];hi=ptr[u+1]
 while lo<hi:
  mid=(lo+hi)//2
  if ix[mid]<v:lo=mid+1
  else:hi=mid
 return lo if lo<ptr[u+1] and ix[lo]==v else -1
@njit(cache=True)
def dotnodes(ptr,ix,val,u,v):
 a=ptr[u];b=ptr[v];out=0.
 while a<ptr[u+1] and b<ptr[v+1]:
  if ix[a]==ix[b]:out+=val[a]*val[b];a+=1;b+=1
  elif ix[a]<ix[b]:a+=1
  else:b+=1
 return out
@njit(cache=True)
def dotrow(ptr,ix,val,u,y):
 out=0.
 for j in range(ptr[u],ptr[u+1]):out+=val[j]*y[ix[j]]
 return out
@njit(parallel=True,cache=True)
def edge_dot(ptr,ix,xptr,xix,xval,S):
 h=np.empty(len(ix),np.float64)
 for i in prange(len(ptr)-1):
  for e in range(ptr[i],ptr[i+1]):h[e]=dotrow(xptr,xix,xval,ix[e],S[i])
 return h
@njit(parallel=True,cache=True)
def sizes(ptr,ix,keys,n):
 du=np.empty(len(keys),np.int32);length=np.empty(len(keys),np.int64)
 for row in prange(len(keys)):
  u=keys[row]//n;v=keys[row]%n;e=int(locate(ptr,ix,u,v)>=0);du[row]=ptr[u+1]-ptr[u]-e;length[row]=du[row]+ptr[v+1]-ptr[v]-e
 return du,length
@njit(parallel=True,cache=True)
def tokens(ptr,ix,xptr,xix,xval,S,normS,H,keys,n,off,du):
 total=off[-1];values=np.empty((total,8),np.float32);identity=np.full(total,-1,np.int64);degree=np.zeros(total,np.int64)
 for row in prange(len(keys)):
  u=keys[row]//n;v=keys[row]%n;uv=locate(ptr,ix,u,v);vu=locate(ptr,ix,v,u);present=uv>=0;e=int(present);nxu=1. if xptr[u+1]>xptr[u] else 0.;nxv=1. if xptr[v+1]>xptr[v] else 0.;cos=dotnodes(xptr,xix,xval,u,v);a=dotrow(xptr,xix,xval,u,S[u]);b=dotrow(xptr,xix,xval,v,S[u]);c=dotrow(xptr,xix,xval,u,S[v]);d=dotrow(xptr,xix,xval,v,S[v]);nu=np.sqrt(max(normS[u]**2-2*e*b+e*nxv,0.));nv=np.sqrt(max(normS[v]**2-2*e*c+e*nxu,0.))
  for side in range(2):
   i=u if side==0 else v;other=v if side==0 else u;removed=uv if side==0 else vu;other_removed=vu if side==0 else uv;count=du[row] if side==0 else off[row+1]-off[row]-du[row];norm=nu if side==0 else nv;crossraw=b-e*nxv if side==0 else c-e*nxu;ownraw=a-e*cos if side==0 else d-e*cos;start=off[row]+(0 if side==0 else du[row]);otherstart=off[row]+(du[row] if side==0 else 0)
   for edge in range(ptr[i],ptr[i+1]):
    w=ix[edge]
    if w==other:continue
    at=start+edge-ptr[i]-int(present and removed<edge);cross=dotnodes(xptr,xix,xval,other,w);own=dotnodes(xptr,xix,xval,i,w);nw=1. if xptr[w+1]>xptr[w] else 0.;h=H[edge]-e*cross;nn=np.sqrt(max(norm*norm+nw-2*h,0.)) if count>1 else 0.;dq=.5*((crossraw/norm if norm>1e-12 else 0.)-((crossraw-cross)/nn if nn>1e-10 else 0.));db=.5*((ownraw/norm if norm>1e-12 else 0.)-((ownraw-own)/nn if nn>1e-10 else 0.));shared=locate(ptr,ix,other,w)
    values[at]=np.array([dq,db,np.log1p(count),np.log1p(ptr[w+1]-ptr[w]),1. if shared>=0 else 0.,norm/count if count else 0.,cross,own],np.float32)
    if shared>=0:identity[at]=otherstart+shared-ptr[other]-int(present and other_removed<shared)
    num=0
    for z in ix[ptr[w]:ptr[w+1]]:
     if z!=other and locate(ptr,ix,i,z)>=0:num+=1
    degree[at]=num
 return values,identity,degree
@njit(parallel=True,cache=True)
def edges(ptr,ix,keys,n,off,du,ep):
 out=np.empty(ep[-1],np.int64)
 for row in prange(len(keys)):
  u=keys[row]//n;v=keys[row]%n
  for side in range(2):
   i=u if side==0 else v;other=v if side==0 else u;removed=locate(ptr,ix,i,other);present=removed>=0;start=off[row]+(0 if side==0 else du[row])
   for edge in range(ptr[i],ptr[i+1]):
    w=ix[edge]
    if w==other:continue
    at=start+edge-ptr[i]-int(present and removed<edge);pos=ep[at]
    for z in ix[ptr[w]:ptr[w+1]]:
     if z==other:continue
     loc=locate(ptr,ix,i,z)
     if loc>=0:out[pos]=start+loc-ptr[i]-int(present and removed<loc);pos+=1
    assert pos==ep[at+1]
 return out

def build(g,x,keys):
 from scipy.sparse import csr_matrix
 xx=csr_matrix(x);S=g.dot(x);norm=np.linalg.norm(S,axis=1);h=edge_dot(g.indptr,g.indices,xx.indptr,xx.indices,xx.data,S);du,length=sizes(g.indptr,g.indices,keys,len(x));off=np.r_[0,np.cumsum(length)];v,identity,degs=tokens(g.indptr,g.indices,xx.indptr,xx.indices,xx.data,S,norm,h,keys,len(x),off,du);ep=np.r_[0,np.cumsum(degs)];ei=edges(g.indptr,g.indices,keys,len(x),off,du,ep)
 assert np.isfinite(v).all();assert np.all((identity<0)|((identity>=0)&(identity<len(v))))
 return dict(keys=keys,offset=off,du=du,values=v,identity=identity,ego_ptr=ep,ego_index=ei)
