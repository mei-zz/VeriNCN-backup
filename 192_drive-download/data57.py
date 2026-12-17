import os,json,hashlib
from pathlib import Path
import numpy as np
from types import SimpleNamespace
import torch
from scipy.sparse import csr_matrix
H=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
for ds in ['chameleon','amazon_photo']:
 d=H/ds/'host/cache';d.mkdir(parents=True,exist_ok=True)
 if (d/'INPUT_READY.json').exists():continue
 raw=H/'downloads'
 if ds=='chameleon':
  rows=[line.rstrip().split('\t') for line in (raw/'chameleon_features.txt').read_text().splitlines()[1:] if line.strip()];ids=[int(z[0]) for z in rows];assert ids==list(range(len(rows)));xx=np.array([[float(t) for t in z[1].split(',')] for z in rows],np.float32);yy=np.array([int(z[2]) for z in rows]);ee=np.loadtxt(str(raw/'chameleon_edges.txt'),skiprows=1,dtype=np.int64).T
 else:
  with np.load(str(raw/'amazon_photo.npz'),allow_pickle=False) as z:
   adj=csr_matrix((z['adj_data'],z['adj_indices'],z['adj_indptr']),shape=z['adj_shape']);xx=csr_matrix((z['attr_data'],z['attr_indices'],z['attr_indptr']),shape=z['attr_shape']).toarray().astype(np.float32);yy=z['labels'];rr,cc=adj.nonzero();ee=np.stack([rr,cc])
 graph=SimpleNamespace(x=torch.from_numpy(xx),y=torch.from_numpy(yy),edge_index=torch.from_numpy(ee))
 x=graph.x.numpy().astype(np.float32);y=graph.y.numpy();n=len(x);edge=graph.edge_index.numpy().T;edge=np.sort(edge,axis=1);edge=np.unique(edge[edge[:,0]!=edge[:,1]],axis=0)
 rng=np.random.RandomState(20261057);perm=rng.permutation(len(edge));nv=int(.05*len(edge));nt=int(.10*len(edge));valid=edge[perm[:nv]];test=edge[perm[nv:nv+nt]];train=edge[perm[nv+nt:]];allkeys=edge[:,0]*n+edge[:,1]
 def negatives(count,seed):
  rr=np.random.RandomState(seed);parts=[];got=0
  while got<count:
   pp=np.sort(rr.randint(n,size=(min(max(count-got,4096)*2,200000),2)),axis=1);k=pp[:,0]*n+pp[:,1];pp=pp[(pp[:,0]!=pp[:,1])&~np.isin(k,allkeys)];parts.append(pp);got+=len(pp)
  return np.concatenate(parts)[:count]
 vneg=negatives(len(valid)*20,20261157).reshape(len(valid),20,2)
 for k,a in dict(x=x,train=train,valid_pos=valid,valid_neg=vneg).items():np.save(d/(k+'.npy'),a)
 keys=[train[:,0]*n+train[:,1],valid[:,0]*n+valid[:,1],vneg.reshape(-1,2)[:,0]*n+vneg.reshape(-1,2)[:,1]]
 for seed in range(3):
  neg=negatives(len(train),20261257+seed);np.save(d/('negative_seed%d.npy'%seed),neg);keys.append(neg[:,0]*n+neg[:,1])
 from scipy.sparse import csr_matrix
 g=csr_matrix((np.ones(2*len(train)),(np.r_[train[:,0],train[:,1]],np.r_[train[:,1],train[:,0]])),shape=(n,n));g.sort_indices();np.save(d/'ptr.npy',g.indptr);np.save(d/'ix.npy',g.indices);np.save(d/'keys.npy',np.unique(np.concatenate(keys)))
 sealed=H/ds/'sealed';sealed.mkdir(exist_ok=True);np.save(sealed/'test_pos_DO_NOT_EVALUATE.npy',test)
 meta=dict(state='COMPLETE',dataset=ds,nodes=n,feature_dim=x.shape[1],edges=len(edge),train=len(train),valid=len(valid),test_count=len(test),split_seed=20261057,split_ratio=[.85,.05,.10],train_edge_homophily=float((y[train[:,0]]==y[train[:,1]]).mean()),all_edge_homophily=float((y[edge[:,0]]==y[edge[:,1]]).mean()),negative_sampling='uniform non-self undirected known-nonedge, replacement allowed; training1:1 fixed per model seed; validation1:20 fixed across seeds and models',node_labels_used_for_training=False,test_opened=False,inputs={k:sha(a) for k,a in dict(x=x,train=train,valid_pos=valid,valid_neg=vneg).items()})
 (d/'INPUT_READY.json').write_text(json.dumps(meta,indent=2));print(json.dumps(meta),flush=True)
