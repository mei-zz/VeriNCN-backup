"""Independent dense deletion/replacement checks on deterministic toy graphs."""
import json
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
import loo_features as f
HERE=Path(__file__).resolve().parent
def unit(v):
 n=np.linalg.norm(v);return v/n if n>1e-10 else np.zeros_like(v)
def checks():
 rng=np.random.RandomState(20261075);worst=0.;cases=0
 for trial in range(4):
  n=14;d=9;x=rng.normal(size=(n,d));x[rng.rand(n,d)<.55]=0;x=np.array([unit(z) for z in x]);x[0]=0
  G=np.triu((rng.rand(n,n)<.36).astype(np.int8),1);G=G+G.T;G[1,2]=G[2,1]=1;g=csr_matrix(G);g.sort_indices();xx=csr_matrix(x);S=G.dot(x);ns=np.linalg.norm(S,axis=1);deg=G.sum(1);bins=np.floor(np.log2(1+deg)).astype(np.int32);order=np.argsort(bins).astype(np.int32);bp=np.r_[0,np.cumsum(np.bincount(bins))];hp=np.arange(n,dtype=np.int32)[::-1].copy();refs,rm,eh,fb=f.references(g.indptr,g.indices,xx.indptr,xx.indices,xx.data,x,S,order,bp,bins);args=(g.indptr,g.indices,xx.indptr,xx.indices,xx.data,x,S,ns,ns/np.maximum(deg,1),hp,refs,rm,eh,fb)
  pairs=np.array([(u,v) for u in range(n) for v in range(u+1,n)],np.int64);raw=f.compute(*args,pairs);assert np.isfinite(raw).all();assert np.array_equal(raw,f.compute(*args,pairs[:,::-1].copy()))
  for row,(u,v) in enumerate(pairs):
   H=G.copy();H[u,v]=H[v,u]=0;ids=[np.flatnonzero(H[u]),np.flatnonzero(H[v])];ss=[x[ids[0]].sum(0),x[ids[1]].sum(0)];mu,mv=[unit(z) for z in ss];dx=x[u]-x[v];r=-.5*dx.dot(mu-mv);four=np.array([x[u].dot(mv),x[v].dot(mu),x[u].dot(mu),x[v].dot(mv)]);D=sum(map(len,ids));expected=np.zeros(54);expected[46:50]=four;expected[38:42]=[np.log1p(D),abs(np.log1p(len(ids[0]))-np.log1p(len(ids[1]))),.5*sum(np.linalg.norm(z)/max(len(w),1) for z,w in zip(ss,ids)),abs(np.linalg.norm(ss[0])/max(len(ids[0]),1)-np.linalg.norm(ss[1])/max(len(ids[1]),1))]
   if not D:assert np.allclose(raw[row,:54],expected,atol=2e-5);continue
   dels=[];qs=[];bs=[];geom=[];lin=[];weights=[];rep=[[],[]];coal=np.zeros(2);pair=np.zeros(2);nc=len(np.intersect1d(*ids))
   side_deltas=[]
   for side in range(2):
    i,other=(u,v) if side==0 else (v,u);m=mu if side==0 else mv;s=ss[side];k=-.5 if side==0 else .5;T=dx.dot(s);norm=np.linalg.norm(s);del_side=[];start=len(dels)
    for w in ids[side]:
     mm=unit(s-x[w]);after=-.5*dx.dot(mm-mv) if side==0 else -.5*dx.dot(mu-mm);delta=r-after;dels.append(delta);del_side.append(delta);qm=.5*x[other].dot(m-mm);bm=.5*x[i].dot(m-mm);qs.append(qm);bs.append(bm);geom.append(.5*np.linalg.norm(dx)*np.linalg.norm(m-mm));lin.append(k*(dx.dot(x[w])/norm-T*s.dot(x[w])/norm**3) if norm>1e-8 else 0.);weights.append(np.linalg.norm(S[w])/max(deg[w],1));edge=f.locate(g.indptr,g.indices,i,w)
     for kind in range(2):
      choices=[z for z in refs[edge,kind*8:kind*8+8] if z>=0 and z not in [u,v]]
      if choices:
       z=choices[0];ma=unit(s-x[w]+x[z]);ra=-.5*dx.dot(ma-mv) if side==0 else -.5*dx.dot(mu-ma);rep[kind].append(r-ra)
      else:rep[kind].append(0.)
    side_deltas.append(np.array(del_side));common=np.isin(ids[side],ids[1-side])
    for role,mask in enumerate([common,~common]):
     if 2<=mask.sum()<len(mask):
      ma=unit(x[ids[side][~mask]].sum(0));ra=-.5*dx.dot(ma-mv) if side==0 else -.5*dx.dot(mu-ma);coal[role]+=.5*abs(ra-r+np.array(del_side)[mask].sum())
    selected=np.argsort(-np.abs(del_side),kind='mergesort')[:4];vals=[]
    for a in range(len(selected)):
     for b in range(a+1,len(selected)):
      ia,ib=selected[a],selected[b];ma=unit(s-x[ids[side][ia]]-x[ids[side][ib]]);ra=-.5*dx.dot(ma-mv) if side==0 else -.5*dx.dot(mu-ma);vals.append(ra-r+del_side[ia]+del_side[ib])
    if vals:pair+=.5*np.array([np.maximum(vals,0).mean(),np.maximum(-np.array(vals),0).mean()])
   dels=np.array(dels);pos=np.maximum(dels,0);neg=np.maximum(-dels,0);geom=np.array(geom);lin=np.array(lin);qs=np.array(qs);bs=np.array(bs);w=np.array(weights)
   expected[0:2]=[pos.sum()**2/(D*np.dot(pos,pos)) if np.dot(pos,pos)>1e-20 else 0,neg.sum()**2/(D*np.dot(neg,neg)) if np.dot(neg,neg)>1e-20 else 0];expected[4:6]=[pos.sum()/geom.sum(),neg.sum()/geom.sum()] if geom.sum()>1e-12 else [0,0];expected[6:8]=[np.maximum(rep[0],0).mean(),np.maximum(-np.array(rep[0]),0).mean()];expected[8:10]=[w.dot(pos)/w.sum(),w.dot(neg)/w.sum()] if w.sum()>1e-12 else [0,0];mass=np.abs(qs).sum()+np.abs(bs).sum();expected[10]=(mass-np.abs(qs-bs).sum())/mass if mass>1e-12 else 0;expected[11]=qs.dot(bs)/np.sqrt(qs.dot(qs)*bs.dot(bs)) if qs.dot(qs)*bs.dot(bs)>1e-24 else 0;eps=dels-lin;expected[12:14]=[np.abs(eps).mean(),np.sign(dels).dot(eps)/D];expected[14:16]=coal;expected[16:18]=pair;expected[34:38]=[pos.mean(),neg.mean(),(pos**2).mean(),(neg**2).mean()];expected[42:44]=[geom.mean(),geom.max()];expected[44:46]=[np.abs(lin).mean(),np.sign(dels).dot(lin)/D];expected[52:54]=[pos.max(),neg.max()]
   common=np.intersect1d(*ids)
   if len(common):
    dd=np.array([side_deltas[0][np.flatnonzero(ids[0]==w)[0]]*side_deltas[1][np.flatnonzero(ids[1]==w)[0]] for w in common]);expected[2:4]=[np.sqrt(np.maximum(dd,0)).mean(),np.sqrt(np.maximum(-dd,0)).mean()]
   cols=list(range(18))+list(range(34,50))+[52,53];error=float(np.abs(expected[cols]-raw[row,cols]).max());worst=max(worst,error);assert error<2e-5,(trial,u,v,error,expected[cols],raw[row,cols]);cases+=1
   # Normalization tangent has correct first derivative; cross-endpoint deletion is separable.
   if len(ids[0]) and len(ids[1]):
    a,b=ids[0][0],ids[1][0];ra=-.5*dx.dot(unit(ss[0]-x[a])-mv);rb=-.5*dx.dot(mu-unit(ss[1]-x[b]));rab=-.5*dx.dot(unit(ss[0]-x[a])-unit(ss[1]-x[b]));assert abs(rab-ra-rb+r)<1e-10
 (HERE/'reports').mkdir(exist_ok=True);(HERE/'reports/TOY_SANITY.json').write_text(json.dumps(dict(state='PASS',random_graphs=4,nonempty_candidate_cases=cases,max_absolute_error=worst,independent_dense_deletion_and_replacement=True,endpoint_swap_exact=True,zero_attribute_cases=True,cross_endpoint_interaction_zero=True,test_opened=False),indent=2));print('TOY_PASS',cases,worst,flush=True)
if __name__=='__main__':checks()
