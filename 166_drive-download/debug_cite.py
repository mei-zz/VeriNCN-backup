import os
os.environ['CUDA_LAUNCH_BLOCKING']='1'
import sys, numpy as np, torch
sys.path.insert(0,'/home/ubuntu2/DCDLP_RESP/CITATION_SCREEN_20261021')
import runner as r
from torch_sparse import SparseTensor
ds='citeseer';seed=0;tn=20
r.build_cache(ds,seed,tn);r.build_events(ds,seed,tn)
dest=r.HERE/'cache'/ds/('seed%d_n%d'%(seed,tn))
print('cache',dest)
model,pred,opt,data,tr,aux=r.make(ds,seed,'M0',tn)
print('n',data.num_nodes,'E',tr.shape,'x',data.x.shape)
print('edge max',int(tr.max()),'adj sizes',data.adj_t.sizes())
# one forward of model on full adj
h=model(data.x,data.adj_t); torch.cuda.synchronize(); print('h',h.shape,torch.isfinite(h).all().item())
pos=tr[:,:8];print('pos max',int(pos.max()))
z=pred.multidomainforward(h,data.adj_t,pos);torch.cuda.synchronize();print('pos score',z.shape,z.flatten()[:4])
neg=torch.as_tensor(np.load(dest/'train_neg.npy')[:8,:4].reshape(-1,2),device='cuda').T
print('neg max',int(neg.max()),'neg shape',neg.shape)
z2=pred.multidomainforward(h,data.adj_t,neg);torch.cuda.synchronize();print('neg score',z2.shape,z2.flatten()[:4])
# masked adj as in training
mask=torch.ones(tr.shape[1],dtype=torch.bool,device='cuda');mask[:8]=False
adj=SparseTensor.from_edge_index(tr[:,mask],sparse_sizes=(data.num_nodes,data.num_nodes)).to_symmetric().coalesce().cuda()
print('masked adj',adj.sizes(),int(adj.storage.row().max()),int(adj.storage.col().max()))
h2=model(data.x,adj);torch.cuda.synchronize();print('h2',h2.shape,torch.isfinite(h2).all().item())
z3=pred.multidomainforward(h2,adj,pos);torch.cuda.synchronize();print('masked pos score',z3.shape,z3.flatten()[:4])
print('OK')
PY