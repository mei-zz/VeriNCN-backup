"""Exact original R/G/P caches on the approved typed training graph projection."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ.setdefault(k,'2')
os.environ.setdefault('NUMBA_NUM_THREADS','16')
import ast,time,json,shutil
from pathlib import Path
import numpy as np
from runner64 import HERE,ROOT,inputs,ccore,schedule,write,ah,load

def main():
    started=time.time();a=inputs('hgb_pubmed');c=ccore();n=len(a['x']);cache=HERE/'datasets/hgb_pubmed/host/cache';cache.mkdir(parents=True,exist_ok=True)
    if (cache/'PROPOSED_READY.json').exists():return
    # Unlike the old homogeneous helper, preserve ALL visible auxiliary edges.
    av=dict(x=a['x'],train=a['visible']);g=c.graph(av);degree=np.diff(g.indptr);dist=np.sort(degree[degree>0]+1)
    keys=np.unique(np.concatenate([c.keys(a[k],n) for k in ['train','valid_pos','valid_neg']]+[c.keys(schedule('hgb_pubmed',s,1),n) for s in range(3)]))
    pp=c.pairs(keys,n);cost=degree[pp[:,0]].astype(float)*degree[pp[:,1]]
    write(cache/'PREPARATION_PROGRESS.json',dict(state='JIT_AND_EXACT_PILOT',total_candidates=len(keys),largest_endpoint_degree=int(degree[pp].max()),sum_degree_products=float(cost.sum()),test_opened=False))
    module,xx,sums,deg,edgekeys=c.semantic(av)
    sc={'np':np,'PAIR_NAMES':tuple(range(10))};tree=ast.parse((ROOT/'LINKMOE_ROUTING_20261018/linkmoe_routing.py').read_text());node=next(z for z in tree.body if isinstance(z,ast.FunctionDef) and z.name=='pair_summary');exec(compile(ast.Module(body=[node],type_ignores=[]),'pair_summary','exec'),sc)
    pilot=np.unique(np.r_[np.linspace(0,len(keys)-1,16).astype(int),np.argsort(cost)[-4:]])
    t=time.time();rr=c.fk.many(g.indptr.astype(np.int64),g.indices.astype(np.int64),pp[pilot],n,degree,dist);elapsed=time.time()-t
    avg=float(np.mean([len(z[0]) for z in rr]));est=avg*len(keys)*32
    write(cache/'EXACT_CACHE_PILOT.json',dict(state='PASS' if est<32*2**30 else 'RESOURCE_BLOCKED',pilot_candidates=len(pilot),seconds_including_jit=elapsed,estimated_flat_bytes=est,max_pilot_tokens=max(len(z[0]) for z in rr),no_token_cap=True,test_opened=False))
    if est>=32*2**30:raise RuntimeError('Exact unbounded cache exceeds admission limit; no feature cap or task change')
    np.save(cache/'keys.npy',keys);np.save(cache/'ptr.npy',g.indptr.astype(np.int64));np.save(cache/'ix.npy',g.indices.astype(np.int64))
    raw=np.lib.format.open_memmap(str(cache/'raw.npy'),mode='w+',dtype=np.float32,shape=(len(keys),31));off=np.zeros(len(keys)+1,np.int64);chunks=cache/'chunks';chunks.mkdir(exist_ok=True);total=0;mult=0
    for lo in range(0,len(keys),64):
        path=chunks/('%07d.npz'%lo)
        if path.exists():
            with np.load(path,allow_pickle=False) as z:v={k:z[k] for k in z.files}
        else:
            pairs=pp[lo:lo+64];rr=c.fk.many(g.indptr.astype(np.int64),g.indices.astype(np.int64),pairs,n,degree,dist);o=np.r_[0,np.cumsum([len(z[0]) for z in rr])];count=np.asarray([z[5] for z in rr]);st=np.asarray([z[4] for z in rr]);sem=module.features(keys[lo:lo+len(pairs)],xx,sums,deg,edgekeys)
            v=dict(offsets=o,tokens=np.concatenate([z[0] for z in rr]) if o[-1] else np.empty((0,6),np.float32),weights=np.concatenate([z[1] for z in rr]) if o[-1] else np.empty(0,np.int64),raw=np.column_stack((np.asarray([z[2] for z in rr]),np.asarray([z[3] for z in rr]),sc['pair_summary'](a['x'],pairs),sem[:,4],st,sem[:,[0,4]],np.log1p(count))).astype(np.float32),token_count=count[:,0]);np.savez_compressed(path,**v)
        ln=len(v['raw']);raw[lo:lo+ln]=v['raw'];off[lo:lo+ln+1]=total+v['offsets'];total+=int(v['offsets'][-1]);mult+=int(v['token_count'].sum())
        write(cache/'PREPARATION_PROGRESS.json',dict(state='EXACT_ORIGINAL_FEATURES',done=lo+ln,total=len(keys),seconds=time.time()-started,compressed_tokens=total,test_opened=False));print('CACHE64',lo+ln,len(keys),total,flush=True)
        assert shutil.disk_usage(cache).free>4*2**30,'Disk reserve; stop without changing features'
    raw.flush();np.save(cache/'offsets.npy',off);tok=np.lib.format.open_memmap(str(cache/'tokens.npy'),mode='w+',dtype=np.float32,shape=(total,6));wt=np.lib.format.open_memmap(str(cache/'weights.npy'),mode='w+',dtype=np.int64,shape=(total,));at=0
    for p in sorted(chunks.glob('*.npz')):
        with np.load(p,allow_pickle=False) as z:l=len(z['tokens']);tok[at:at+l]=z['tokens'];wt[at:at+l]=z['weights'];at+=l
    tok.flush();wt.flush();assert at==total
    for seed in range(3):
        ix=np.searchsorted(keys,np.r_[c.keys(a['train'],n),c.keys(schedule('hgb_pubmed',seed,1),n)]);arr=np.asarray(raw[ix],np.float64);mu=arr.mean(0);sd=np.maximum(arr.std(0),1e-6);write(cache/('norm_seed%d.json'%seed),dict(mean=mu.tolist(),std=sd.tolist(),fit='training target positives and paired training negatives; no validation fitting'))
    write(cache/'PROPOSED_READY.json',dict(state='COMPLETE',pairs=len(keys),compressed_tokens=total,full_multiplicity=mult,seconds=time.time()-started,source_graph='all visible typed training relations projected; targets and inverse removed per candidate',test_opened=False))
if __name__=='__main__':main()
