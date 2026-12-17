"""Stage52 all host inputs rebuilt from the selected observed graph."""
import os
os.environ.setdefault('NUMBA_NUM_THREADS','8')
import sys,importlib.util,json,time,multiprocessing as mp,gc
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'L3_INCOMPLETE_STRUCTURE_20261022'))
sp=importlib.util.spec_from_file_location('missing52_runtime',ROOT/'L3_INCOMPLETE_STRUCTURE_20261022/runtime.py');runtime=importlib.util.module_from_spec(sp);sys.modules[sp.name]=runtime;sp.loader.exec_module(runtime)
for name in ['p','j','formal','v','sprint','frozen','cover','role','member']:globals()[name]=getattr(runtime,name)
import distribution_ops as distops
def view_id(rate,seed):return 'clean' if rate==0 else 'drop%d_seed%d'%(round(rate*100),seed)
def population(ds,a):
 path=HERE/'population'/ds/'schedule.npz'
 if path.exists():
  with np.load(path) as z:return z['keys'],z['freq']
 n=len(a['x']);tr=np.sort(a['train'],axis=1);pos=tr[:,0]*n+tr[:,1];allkeys=[pos];schedules=[]
 for seed in range(3):
  ss=[];ref=p.c.reference(ds,seed)
  for ep,neg in enumerate(p.l.schedule(ds,seed,a)):
   assert p.ah(neg)==ref['trace'][ep]['negative_hash'];nn=np.sort(neg,axis=1);kk=nn[:,0]*n+nn[:,1];assert not np.isin(kk,pos).any();ss.append(kk);allkeys.append(kk)
  schedules.append(ss)
 keys=np.unique(np.concatenate(allkeys));freq=np.zeros((len(keys),3,3),np.int64)
 for seed,ss in enumerate(schedules):
  for ep,kk in enumerate(ss):
   outer=ep%3
   np.add.at(freq[:,seed,outer],np.searchsorted(keys,pos),1)
   np.add.at(freq[:,seed,outer],np.searchsorted(keys,kk[:len(pos)]),1)
   assert np.array_equal(keys[np.searchsorted(keys,kk)],kk)
 path.parent.mkdir(parents=True,exist_ok=True);np.savez_compressed(path,keys=keys,freq=freq)
 p.write(path.with_suffix('.json'),dict(all100epochs_all3seeds_membership_missing=0,keys_hash=p.ah(keys),candidates=len(keys),frequency_rule='complete supervision population; vendor floor-tail remains stochastic',test_opened=False))
 return keys,freq
def build(ds,rate,seed,split="valid"):
 global HERE
 dest=HERE/'views'/ds/view_id(rate,seed)/split;dest.mkdir(parents=True,exist_ok=True)
 if (dest/'READY.json').exists():return
 start=time.perf_counter();a=formal.inputs('FINAL',ds);n=len(a['x']);orig=np.asarray(a['train']);assert np.all(orig[:,0]!=orig[:,1])
 ck=np.minimum(orig[:,0],orig[:,1])*n+np.maximum(orig[:,0],orig[:,1]);assert len(np.unique(ck))==len(ck)
 rng=np.random.RandomState(20261093+['cora','pubmed'].index(ds)*1009+seed);order=rng.permutation(len(orig));keep=np.ones(len(orig),bool);keep[order[:int(np.floor(rate*len(orig)))]]=False;train=orig[keep]
 keys=population(ds,a)[0] if split=='train' else np.load(j.lm.DATA/ds/'valid_features.npz')['keys']
 pairs=np.c_[keys//n,keys%n];assert split=='train' or not np.isin(keys,ck[keep]).any(),'VALID_CANDIDATE_PRESENT_IN_VIEW'
 st0=frozen.m.p.v16.stage0;adj=st0.build_adjacency(n,train);struct=st0.build_structure(adj)
 # Never refit the rank ECDF on a missing graph.
 degree_clean=np.bincount(orig.ravel(),minlength=n);sizes=degree_clean+1;dist=np.sort(sizes[sizes>1]);frozen.G=dict(struct=struct,pairs=pairs,targets=set(ck[keep].tolist()) if split=='train' else set(),dist=dist)
 pieces=[None]*len(keys)
 with mp.get_context('fork').Pool(6) as pool:
  for block in pool.imap_unordered(frozen.feature_piece,[(i,min(i+128,len(keys))) for i in range(0,len(keys),128)]):
   for row,real,rank,support in block:pieces[row]=(rank,support)
 frozen.G=None;offsets=np.r_[0,np.cumsum([len(z[0]) for z in pieces])];tokens=np.concatenate([z[0] for z in pieces]);support=np.array([z[1] for z in pieces],np.float32);del pieces,struct,adj;gc.collect()
 starptr,starmem,degree=sprint.make_stars(n,train);graph=sprint.graph_values(keys,n,starptr,starmem,degree)
 ptr,mem=v.b.adjacency(n,train);counts=v.b.counts(ptr,mem,keys,n);off=np.r_[0,np.cumsum(counts[:,0])];nodes=np.empty((int(off[-1]),4),np.int32);nodes,seen=v.b.enumerate3(ptr,mem,keys,n,off,nodes);assert np.array_equal(seen,np.diff(off));rawpath=v.b.branches(nodes,off);path=np.log1p(rawpath[:,3:5]).astype(np.float32);del nodes
 masked=np.isin(keys,ck[keep]).astype(np.int64);du=degree[pairs[:,0]]-masked;dv=degree[pairs[:,1]]-masked;tc=np.diff(offsets);P3=counts[:,0];P4=counts[:,1]
 legacy=np.c_[np.log1p(tc),np.log1p(support),np.log1p(P3),np.log1p(P4),np.log1p(du+dv),np.log1p(np.abs(du-dv))].astype(np.float32)
 A=csr_matrix((np.ones(len(mem),np.float32),mem,ptr),shape=(n,n));cn,aa,ra=j.lm._cn_aa_ra(A.indptr,A.indices,degree.astype(np.float64),pairs[:,0],pairs[:,1]);sp_proxy=np.where(cn>0,2.,np.where(P3>0,3.,np.where(P4>0,4.,5.)))
 st=np.c_[np.log1p(cn),np.log1p(aa),np.log1p(ra),np.log1p(du),np.log1p(dv),np.log1p(du+dv),np.log1p(abs(du-dv)),np.log1p(P3),np.log1p(P4),np.log1p(tc),np.log1p(support),sp_proxy].astype(np.float32)
 definition=formal.context_module();xx,ss,dd,edgekeys,_=definition.contexts(dict(x=a['x'],train=np.sort(train,axis=1)));sem=definition.features(keys,xx,ss,dd,edgekeys).astype(np.float32);pair=j.lm.pair_summary(a['x'],pairs);gate=np.c_[pair,sem[:,4],st].astype(np.float32)
 x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);sx=csr_matrix(x);sums=A.dot(x);ns=np.linalg.norm(sums,axis=1);h=cover.f.edge_dot(ptr,mem,sx.indptr,sx.indices,sx.data,sums);edu,elength=cover.f.sizes(ptr,mem,keys,n);eoff=np.r_[0,np.cumsum(elength)];events=cover.f.tokens_only(ptr,mem,sx.indptr,sx.indices,sx.data,sums,ns,h,keys,n,eoff,edu)
 cache=dict(keys=keys,offsets=offsets,tokens_rank=tokens,support=support,graph=graph,path=path,legacy=legacy,gate=gate,eoff=eoff,edu=edu,events=events,train=train,degree=degree)
 assert all(np.isfinite(value).all() for value in cache.values())
 checks=None
 # Statistics use only the outer observed graph plus two further-drop subsets.
 sub=[]
 for sub_seed in range(2):
  rng=np.random.RandomState(20261152+seed*101+sub_seed+['cora','pubmed'].index(ds)*1009)
  take=np.ones(len(train),bool);take[rng.permutation(len(train))[:int(.2*len(train))]]=False
  tt=train[take];rr=np.r_[tt[:,0],tt[:,1]];cc=np.r_[tt[:,1],tt[:,0]]
  sub.append(csr_matrix((np.ones(len(rr)),(rr,cc)),shape=(n,n)))
 prepared=distops.prepare_contexts(A,sx,sub);resp=np.empty((eoff[-1],7),np.float32);geom=np.empty_like(resp)
 for lo in range(0,len(keys),10000):
  hi=min(lo+10000,len(keys));r,g=distops.distribution_stats(A,sx,keys[lo:hi],n,eoff[lo:hi+1]-eoff[lo],edu[lo:hi],sub,prepared=prepared)
  resp[eoff[lo]:eoff[hi]]=r;geom[eoff[lo]:eoff[hi]]=g
 cache.update(resp=resp,geom=geom)
 if rate==0:
  with np.load(j.lm.DATA/ds/(split+'_features.npz')) as old:
   ix=np.searchsorted(old['keys'],keys)
   for tag in ['graph','support']:
    error=float(np.abs(cache[tag]-old[tag][ix]).max());assert error<2e-5,(split,tag,error)
 checks=dict(train_target_masked=split=='train',outer_only=True)
 np.savez_compressed(dest/'cache.npz',**cache)
 p.write(dest/'READY.json',dict(state='PASS',dataset=ds,rate_requested=rate,rate_actual=float(1-keep.mean()),perturb_seed=seed,retained_edges=len(train),train_hash=p.ah(train),valid_keys_hash=p.ah(keys),x_hash=p.ah(a['x']),clean_rank_ecdf_hash=p.ah(dist),isolated_nodes=int((degree==0).sum()),queries=len(a['valid_pos']),cached_unique_candidates=len(keys),all_graph_derived_features_rebuilt=True,normalizers_refit=False,clean_reconstruction=checks,seconds=time.perf_counter()-start,test_opened=False))
 print('VIEW_READY',ds,view_id(rate,seed),time.perf_counter()-start,flush=True)


if __name__=='__main__':
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('--dataset',required=True);ap.add_argument('--rate',type=float,required=True);ap.add_argument('--seed',type=int,default=0);ap.add_argument('--split',default='valid');z=ap.parse_args();build(z.dataset,z.rate,z.seed,z.split)
