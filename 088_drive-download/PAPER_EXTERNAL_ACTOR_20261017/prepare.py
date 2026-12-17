"""One locked external Actor graph; no classification labels or historical test."""
from pathlib import Path
import argparse, hashlib, json, os, shutil, time, urllib.request
import numpy as np
import scipy.sparse as sp
from scipy.stats import rankdata

HERE=Path(__file__).resolve().parent
BASE='https://raw.githubusercontent.com/graphdml-uiuc-jlu/geom-gcn/master/new_data/film/'
SPLIT_SEED=20261017
START=time.monotonic()

def ah(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,d):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    t=p.with_suffix(p.suffix+'.tmp');t.write_text(json.dumps(d,indent=2)+'\n');os.replace(t,p)
def gate():
    if time.monotonic()-START>1800:raise RuntimeError('STOP: 30 minute preparation limit')
    if shutil.disk_usage(str(HERE)).free<5*1024**3:raise RuntimeError('STOP: disk reserve below 5 GiB')
    total=sum(p.stat().st_size for p in HERE.rglob('*') if p.is_file())
    if total>2*1024**3:raise RuntimeError('STOP: campaign exceeds 2 GiB')
def negatives(rng,n,count,positive_keys):
    # Exactly the prior prepare_common.py rejection sampler, including batch size.
    pieces=[];remaining=count
    while remaining:
        uv=rng.randint(n,size=(max(1024,int(remaining*1.15)),2),dtype=np.int64)
        uv.sort(axis=1);keys=uv[:,0]*n+uv[:,1]
        uv=uv[(uv[:,0]!=uv[:,1]) & ~np.isin(keys,positive_keys)][:remaining]
        pieces.append(uv);remaining-=len(uv)
    return np.concatenate(pieces)

def prepare(download_only=False):
    raw=HERE/'raw';raw.mkdir(exist_ok=True);sources=[]
    for name in ('out1_node_feature_label.txt','out1_graph_edges.txt'):
        gate();p=raw/name
        if not p.exists():
            tmp=p.with_suffix(p.suffix+'.partial')
            with urllib.request.urlopen(BASE+name,timeout=90) as r,open(tmp,'wb') as f:shutil.copyfileobj(r,f)
            os.replace(tmp,p)
        sources.append({'url':BASE+name,'file':str(p.relative_to(HERE)),'sha256':sha(p),'bytes':p.stat().st_size})
    write(HERE/'DOWNLOAD_MANIFEST.json',{'sources':sources,'classification_label_column_parsed':False,'classification_masks_downloaded':False})
    if download_only:return {'state':'RAW_READY','sources':sources}
    out=HERE/'common_inputs';out.mkdir(exist_ok=True)
    if (out/'READY.json').exists():return json.loads((out/'READY.json').read_text())
    feature_rows=[];maxcol=-1
    with open(raw/'out1_node_feature_label.txt') as f:
        next(f)
        for line in f:
            if not line.strip():continue
            fields=line.rstrip().split('\t',2)
            node=int(fields[0]);cols=np.fromstring(fields[1],sep=',',dtype=np.int64)
            feature_rows.append((node,cols));maxcol=max(maxcol,int(cols.max(initial=-1)))
            # fields[2] is never interpreted, stored, or used.
    n=max(i for i,_ in feature_rows)+1;x=np.zeros((n,maxcol+1),np.float32)
    assert len(feature_rows)==n and len({i for i,_ in feature_rows})==n
    for i,cols in feature_rows:x[i,cols]=1
    edge=np.loadtxt(raw/'out1_graph_edges.txt',skiprows=1,dtype=np.int64).reshape(-1,2)
    rawrows=len(edge);selfloops=int(np.sum(edge[:,0]==edge[:,1]));edge.sort(axis=1)
    edge=edge[edge[:,0]!=edge[:,1]];keys=np.unique(edge[:,0]*n+edge[:,1])
    pairs=np.c_[keys//n,keys%n];rng=np.random.RandomState(SPLIT_SEED)
    perm=rng.permutation(len(pairs));cut=int(.8*len(pairs));cut2=cut+int(.1*len(pairs))
    train=pairs[perm[:cut]];valid=pairs[perm[cut:cut2]];sealed=pairs[perm[cut2:]]
    order_rng=np.random.RandomState(SPLIT_SEED+1)
    anchors=np.where(order_rng.randint(2,size=len(valid)).astype(bool),valid[:,1],valid[:,0])
    valid_oriented=np.c_[anchors,np.where(anchors==valid[:,0],valid[:,1],valid[:,0])]
    rr=np.r_[train[:,0],train[:,1]];cc=np.r_[train[:,1],train[:,0]]
    a=sp.csr_matrix((np.ones(len(rr),np.float64),(rr,cc)),shape=(n,n))
    degree=np.asarray(a.sum(axis=1)).ravel();inv=np.divide(1.,degree,out=np.zeros(n),where=degree>0)
    gate();ra=(a@sp.diags(inv)@a).tocsr();gate()
    ra_bytes=ra.data.nbytes+ra.indices.nbytes+ra.indptr.nbytes
    if ra_bytes>1024**3:raise RuntimeError('STOP: RA matrix above 1 GiB')
    norm=np.linalg.norm(x,axis=1,keepdims=True);xn=np.divide(x,norm,out=np.zeros_like(x),where=norm>0)
    known=sp.csr_matrix((np.ones(2*len(pairs),np.int8),(np.r_[pairs[:,0],pairs[:,1]],np.r_[pairs[:,1],pairs[:,0]])),shape=(n,n))
    uniform=np.empty((len(valid),20,2),np.int64);hard=np.empty_like(uniform)
    ur=np.random.RandomState(SPLIT_SEED+2);cache={};hard_ra=[];hard_cos=[];uniform_ra=[];uniform_cos=[]
    for i,u in enumerate(anchors):
        if i%50==0:gate()
        if int(u) not in cache:
            allowed=np.ones(n,bool);allowed[u]=False;allowed[known.indices[known.indptr[u]:known.indptr[u+1]]]=False
            ids=np.flatnonzero(allowed);assert len(ids)>=20
            rv=ra.getrow(u).toarray().ravel()[ids];cv=xn[ids]@xn[u]
            # Average tied rank, scaled to [0,1]; final exact ties use ascending node ID.
            rs=(rankdata(rv,method='average')-1)/max(1,len(ids)-1)
            cs=(rankdata(cv,method='average')-1)/max(1,len(ids)-1)
            score=(rs+cs)/2;chosen=ids[np.lexsort((ids,-score))[:20]]
            cache[int(u)]=(ids,chosen)
        ids,chosen=cache[int(u)];un=ur.choice(ids,size=20,replace=False)
        uniform[i,:,0]=u;uniform[i,:,1]=un;hard[i,:,0]=u;hard[i,:,1]=chosen
        for dst,rvlist,cvlist in ((chosen,hard_ra,hard_cos),(un,uniform_ra,uniform_cos)):
            rvlist.extend(ra.getrow(u).toarray().ravel()[dst].tolist());cvlist.extend((xn[dst]@xn[u]).tolist())
    np.savez_compressed(out/'actor.npz',x=x,train=train,valid_pos=valid_oriented,valid_neg=uniform)
    np.save(out/'hard_neg.npy',hard)
    seal=out/'sealed_confirmation';seal.mkdir(exist_ok=True)
    np.savez_compressed(seal/'actor.npz',positive=sealed)
    trainkeys=np.sort(train[:,0]*n+train[:,1]);nh={}
    for seed in (0,1,2):
        gate();nr=np.random.RandomState(17000+seed)
        schedule=np.stack([negatives(nr,n,len(train),trainkeys) for _ in range(100)])
        np.save(out/f'negatives_seed{seed}.npy',schedule);nh[str(seed)]=ah(schedule)
    for rows in (uniform,hard):
        canon=np.sort(rows.reshape(-1,2),axis=1)
        assert not np.isin(canon[:,0]*n+canon[:,1],keys).any()
        assert np.all(rows[:,:,0]==anchors[:,None]) and np.all(rows[:,:,0]!=rows[:,:,1])
        assert all(len(np.unique(v[:,1]))==20 for v in rows)
    manifest={'state':'COMPLETE','dataset':'Actor','split_seed':SPLIT_SEED,'nodes':n,'features':x.shape[1],
      'raw_edge_rows':rawrows,'raw_self_loops':selfloops,'unique_undirected_positives':len(pairs),
      'train':len(train),'discovery':len(valid),'sealed_confirmation':len(sealed),'sealed_confirmation_scored':False,
      'test_opened':False,'historical_data_read':False,'classification_labels_parsed':False,'official_node_masks_read':False,
      'sources':sources,'training_negative_seed_formula':'RandomState(17000 + optimization_seed); prior rejection sampler; 100 epochs; inner-train-only exclusion',
      'evaluation_negative_filter':'all known positives in this new Actor source only; no labels or known-heldout positive list used to construct training features or negative schedule',
      'hardness':'average of average-tie percentile ranks of train-only RA=A D^-1 A and raw-attribute cosine over allowed nodes; largest wins; exact ties ascending node ID',
      'anchor_seed':SPLIT_SEED+1,'uniform_negative_seed':SPLIT_SEED+2,'negative_count':20,
      'input_hashes':{k:ah(v) for k,v in dict(x=x,train=train,valid_pos=valid_oriented,valid_neg=uniform).items()},
      'hard_negatives_hash':ah(hard),'training_negative_hashes':nh,'ra_nnz':ra.nnz,'ra_memory_bytes':ra_bytes,
      'hard_uniform_overlap_fraction':float(np.mean([len(set(hard[i,:,1])&set(uniform[i,:,1]))/20 for i in range(len(valid))])),
      'candidate_diagnostics':{'hard_mean_RA':float(np.mean(hard_ra)),'uniform_mean_RA':float(np.mean(uniform_ra)),
      'hard_mean_COS':float(np.mean(hard_cos)),'uniform_mean_COS':float(np.mean(uniform_cos))},
      'seconds':time.monotonic()-START,'limitations':['one external graph, not independent graph replicates','missing-link rather than temporal forecast','custom heuristic hard candidates, not official HeaRT replication','unobserved genuine positives may exist among presumed negatives','full attributes are transductively visible']}
    gate();write(out/'MANIFEST.json',manifest);write(out/'READY.json',manifest);return manifest

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--download-only',action='store_true');args=p.parse_args()
    try:print(json.dumps(prepare(args.download_only)),flush=True)
    except Exception as e:
        write(HERE/'PREP_FAILED.json',{'state':'STOP','error':str(e),'seconds':time.monotonic()-START,'test_opened':False});raise
