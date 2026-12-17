"""All inputs from retained TRAIN edges. Frozen clean ECDF; valid candidates only."""
from runtime import *
import argparse,json,time,multiprocessing as mp,gc
import numpy as np
from scipy.sparse import csr_matrix

def view_id(rate,seed):return 'clean' if rate==0 else 'drop%d_seed%d'%(round(rate*100),seed)
def build(ds,rate,seed):
 dest=HERE/'views'/ds/view_id(rate,seed);dest.mkdir(parents=True,exist_ok=True)
 if (dest/'READY.json').exists():return
 start=time.perf_counter();a=formal.inputs('FINAL',ds);n=len(a['x']);orig=np.asarray(a['train']);assert np.all(orig[:,0]!=orig[:,1])
 ck=np.minimum(orig[:,0],orig[:,1])*n+np.maximum(orig[:,0],orig[:,1]);assert len(np.unique(ck))==len(ck)
 rng=np.random.RandomState(20261093+['cora','pubmed'].index(ds)*1009+seed);order=rng.permutation(len(orig));keep=np.ones(len(orig),bool);keep[order[:int(np.floor(rate*len(orig)))]]=False;train=orig[keep]
 with np.load(j.lm.DATA/ds/'valid_features.npz') as z:keys=z['keys'].copy()
 pairs=np.c_[keys//n,keys%n];assert not np.isin(keys,ck[keep]).any(),'VALID_CANDIDATE_PRESENT_IN_VIEW'
 st0=frozen.m.p.v16.stage0;adj=st0.build_adjacency(n,train);struct=st0.build_structure(adj)
 # Never refit the rank ECDF on a missing graph.
 degree_clean=np.bincount(orig.ravel(),minlength=n);sizes=degree_clean+1;dist=np.sort(sizes[sizes>1]);frozen.G=dict(struct=struct,pairs=pairs,targets=set(),dist=dist)
 pieces=[None]*len(keys)
 with mp.get_context('fork').Pool(6) as pool:
  for block in pool.imap_unordered(frozen.feature_piece,[(i,min(i+128,len(keys))) for i in range(0,len(keys),128)]):
   for row,real,rank,support in block:pieces[row]=(rank,support)
 frozen.G=None;offsets=np.r_[0,np.cumsum([len(z[0]) for z in pieces])];tokens=np.concatenate([z[0] for z in pieces]);support=np.array([z[1] for z in pieces],np.float32);del pieces,struct,adj;gc.collect()
 starptr,starmem,degree=sprint.make_stars(n,train);graph=sprint.graph_values(keys,n,starptr,starmem,degree)
 ptr,mem=v.b.adjacency(n,train);counts=v.b.counts(ptr,mem,keys,n);off=np.r_[0,np.cumsum(counts[:,0])];nodes=np.empty((int(off[-1]),4),np.int32);nodes,seen=v.b.enumerate3(ptr,mem,keys,n,off,nodes);assert np.array_equal(seen,np.diff(off));rawpath=v.b.branches(nodes,off);path=np.log1p(rawpath[:,3:5]).astype(np.float32);del nodes
 du=degree[pairs[:,0]];dv=degree[pairs[:,1]];tc=np.diff(offsets);P3=counts[:,0];P4=counts[:,1]
 legacy=np.c_[np.log1p(tc),np.log1p(support),np.log1p(P3),np.log1p(P4),np.log1p(du+dv),np.log1p(np.abs(du-dv))].astype(np.float32)
 A=csr_matrix((np.ones(len(mem),np.float32),mem,ptr),shape=(n,n));cn,aa,ra=j.lm._cn_aa_ra(A.indptr,A.indices,degree.astype(np.float64),pairs[:,0],pairs[:,1]);sp_proxy=np.where(cn>0,2.,np.where(P3>0,3.,np.where(P4>0,4.,5.)))
 st=np.c_[np.log1p(cn),np.log1p(aa),np.log1p(ra),np.log1p(du),np.log1p(dv),np.log1p(du+dv),np.log1p(abs(du-dv)),np.log1p(P3),np.log1p(P4),np.log1p(tc),np.log1p(support),sp_proxy].astype(np.float32)
 definition=formal.context_module();xx,ss,dd,edgekeys,_=definition.contexts(dict(x=a['x'],train=np.sort(train,axis=1)));sem=definition.features(keys,xx,ss,dd,edgekeys).astype(np.float32);pair=j.lm.pair_summary(a['x'],pairs);gate=np.c_[pair,sem[:,4],st].astype(np.float32)
 x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);sx=csr_matrix(x);sums=A.dot(x);ns=np.linalg.norm(sums,axis=1);h=cover.f.edge_dot(ptr,mem,sx.indptr,sx.indices,sx.data,sums);edu,elength=cover.f.sizes(ptr,mem,keys,n);eoff=np.r_[0,np.cumsum(elength)];events=cover.f.tokens_only(ptr,mem,sx.indptr,sx.indices,sx.data,sums,ns,h,keys,n,eoff,edu)
 roleout,proper=role.role_ops.build(ptr,mem,x,keys,eoff,edu,events,sums,n);memberout,info=member.member_ops.build(ptr,mem,x,keys,eoff,edu,events,sums,n)
 cache=dict(keys=keys,offsets=offsets,tokens_rank=tokens,support=support,graph=graph,path=path,legacy=legacy,gate=gate,eoff=eoff,edu=edu,events=events,coalition=roleout[:,:2],member=memberout[:,:2],remainder_cos=memberout[:,6:8],train=train,degree=degree)
 assert all(np.isfinite(value).all() for value in cache.values())
 if rate==0:
  checks={}
  with np.load(j.lm.DATA/ds/'valid_features.npz') as old:
   for key in ['keys','offsets','tokens_rank','support','graph']:
    err=float(np.abs(cache[key]-old[key]).max()) if cache[key].size else 0.;checks[key]=err;assert err<2e-6,(key,err)
  with np.load(formal.OLD/'features/FINAL'/ds/'valid.npz') as old:checks['pbd']=float(np.abs(path-old['pbd']).max());assert checks['pbd']<2e-6
  with np.load(ROOT/'L2_JOINT_OPTIMIZATION_20261019/cache'/ds/'valid.npz') as old:
   checks['gate_struct']=float(np.abs(st-old['struct']).max());checks['gate_pair']=float(np.abs(pair-old['pair']).max());assert max(checks['gate_struct'],checks['gate_pair'])<2e-6
  with np.load(ROOT/'L3_RESP_SET_CORA_PUBMED100_20261022'/ds/'cache/valid.npz') as old:
   checks['events']=float(np.abs(events-old['values']).max());assert checks['events']<2e-6;assert np.array_equal(eoff,old['offset'])
  with np.load(ROOT/'L3_RESPONSE_ROLE_COALITION100_20261022'/ds/'cache/valid.npz') as old:checks['coalition']=float(np.abs(cache['coalition']-old['values'][:,:2]).max());assert checks['coalition']<2e-6
  with np.load(ROOT/'L3_MEMBER_CONDITIONAL100_20261022'/ds/'cache/valid.npz') as old:
   for k,col in [('member',slice(0,2)),('remainder_cos',slice(6,8))]:checks[k]=float(np.abs(cache[k]-old['values'][:,col]).max());assert checks[k]<2e-6
 else:checks=None
 np.savez_compressed(dest/'cache.npz',**cache)
 p.write(dest/'READY.json',dict(state='PASS',dataset=ds,rate_requested=rate,rate_actual=float(1-keep.mean()),perturb_seed=seed,retained_edges=len(train),train_hash=p.ah(train),valid_keys_hash=p.ah(keys),x_hash=p.ah(a['x']),clean_rank_ecdf_hash=p.ah(dist),isolated_nodes=int((degree==0).sum()),queries=len(a['valid_pos']),cached_unique_candidates=len(keys),all_graph_derived_features_rebuilt=True,normalizers_refit=False,clean_reconstruction=checks,seconds=time.perf_counter()-start,test_opened=False))
 print('VIEW_READY',ds,view_id(rate,seed),time.perf_counter()-start,flush=True)

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--dataset',required=True,choices=['cora','pubmed']);ap.add_argument('--rate',type=float,required=True);ap.add_argument('--perturb-seed',type=int,default=0);a=ap.parse_args();build(a.dataset,a.rate,a.perturb_seed)
