"""Candidate-masked matched random neighborhoods; no link labels or outcomes."""
import numpy as np

K=16;WIDTH=.05;STUDY_SEED=20261021
def degree_bin(d):return np.floor(np.log2(np.maximum(d,1))).astype(np.int32)
def sim_bin(value):return np.clip(np.floor((np.clip(value,-1,1)+1)/WIDTH),0,39).astype(np.int32)
def unit(x):return x/max(float(np.linalg.norm(x)),1e-12)

class NullReference:
 def __init__(self,x,ptr,ix):
  self.x=np.asarray(x,dtype=np.float64);self.ptr=ptr;self.ix=ix;self.n=len(x);self.degree=np.diff(ptr);self.db=degree_bin(self.degree);self.pools={int(b):np.flatnonzero((self.db==b)&(self.degree>0)) for b in np.unique(self.db)}
 def context(self,i,other,keep_reference_ids=False):
  x=self.x;neighbors=self.ix[self.ptr[i]:self.ptr[i+1]];neighbors=neighbors[neighbors!=other];d=len(neighbors)
  observed=unit(x[neighbors].sum(0)) if d else np.zeros(x.shape[1])
  if d==0:return dict(supported=True,m=observed,mu=np.zeros(x.shape[1]),half1=np.zeros(x.shape[1]),half2=np.zeros(x.shape[1]),degree=0,reason=None,checks=0,reference_ids=[])
  actual_db=self.db[neighbors];actual_sb=sim_bin(np.einsum('ij,j->i',x[neighbors],x[i]));hist={}
  for db,sb in zip(actual_db.tolist(),actual_sb.tolist()):hist[(db,sb)]=hist.get((db,sb),0)+1
  forbidden=np.r_[neighbors,i,other];eligible={};short=[]
  for db in np.unique(actual_db):
   pool=self.pools[int(db)];pool=pool[~np.isin(pool,forbidden)]
   required={sb:count for (b,sb),count in hist.items() if b==db};cap=min(len(pool),max(512,min(8192,16*max(required.values()))))
   rng=np.random.RandomState((STUDY_SEED+int(i)*1000003+int(db)*9176)%(2**32-1))
   proposal=pool[rng.choice(len(pool),cap,replace=False)] if cap<len(pool) else pool
   sb=sim_bin(np.einsum('ij,j->i',x[proposal],x[i]))
   for binid,count in required.items():
    ids=proposal[sb==binid];eligible[(int(db),int(binid))]=ids
    if len(ids)<count:short.append(dict(degree_bin=int(db),similarity_bin=int(binid),required=int(count),eligible_proposed=int(len(ids)),eligible_degree_pool=int(len(pool)),proposal_size=int(cap)))
  if short:return dict(supported=False,m=observed,mu=None,half1=None,half2=None,degree=d,reason=short,checks=0,reference_ids=[])
  means=[];refs=[];checks=0
  for draw in range(K):
   selected=[]
   for (db,sb),count in sorted(hist.items()):
    rng=np.random.RandomState((STUDY_SEED+int(i)*1000003+draw*49999+db*9176+sb*317)%(2**32-1));pool=eligible[(db,sb)];selected.extend(pool[rng.choice(len(pool),count,replace=False)].tolist())
   ids=np.array(selected,np.int64)
   assert len(ids)==d and len(np.unique(ids))==d and not np.isin(ids,forbidden).any()
   got={}
   for db,sb in zip(self.db[ids].tolist(),sim_bin(np.einsum('ij,j->i',x[ids],x[i])).tolist()):got[(db,sb)]=got.get((db,sb),0)+1
   assert got==hist;checks+=1;means.append(unit(x[ids].sum(0)))
   if keep_reference_ids:refs.append(ids.tolist())
  means=np.asarray(means);return dict(supported=True,m=observed,mu=means.mean(0),half1=means[:K//2].mean(0),half2=means[K//2:].mean(0),degree=d,reason=None,checks=checks,reference_ids=refs)
 def pair(self,u,v,keep_reference_ids=False):
  # Canonicalization guarantees a fixed stochastic function under endpoint swapping.
  if u>v:u,v=v,u
  cu=self.context(u,v,keep_reference_ids);cv=self.context(v,u,keep_reference_ids);xu,xv=self.x[u],self.x[v];dx=xu-xv;mu,mv=cu['m'],cv['m'];four=np.array([xu@mu,xv@mv,xu@mv,xv@mu]);r=-.5*dx@(mu-mv)
  base=dict(u=u,v=v,cos=float(xu@xv),r=float(r),four=four,degree_u=cu['degree'],degree_v=cv['degree'],cn=int(np.intersect1d(self.ix[self.ptr[u]:self.ptr[u+1]],self.ix[self.ptr[v]:self.ptr[v+1]]).size),supported=cu['supported'] and cv['supported'],contexts=(cu,cv))
  if base['supported']:
   e=.5*dx@(cu['mu']-cv['mu']);e1=.5*dx@(cu['half1']-cv['half1']);e2=.5*dx@(cu['half2']-cv['half2']);base.update(correction=float(e),excess=float(r+e),bank1=float(e1),bank2=float(e2))
  else:base.update(correction=None,excess=None,bank1=None,bank2=None)
  return base
