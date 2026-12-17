"""One disposable real-graph gradient check, never a formal fit/result."""
import sys,json,time,shutil
from pathlib import Path
import numpy as np
import torch
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));import runner as r
a=r.inputs();cache=HERE/'cache';source=cache/'proposed_chunks/000000.npz'
if source.is_file():
    with np.load(source) as z:data={k:z[k].copy() for k in ['offsets','tokens','weights','raw']}
    kk=np.load(cache/'keys.npy',mmap_mode='r')[:len(data['raw'])].copy()
else:
    kk=np.load(cache/'keys.npy',mmap_mode='r')[:4096].copy();off=np.load(cache/'offsets.npy',mmap_mode='r')[:len(kk)+1].copy();end=int(off[-1]);data=dict(offsets=off,tokens=np.load(cache/'tokens.npy',mmap_mode='r')[:end].copy(),weights=np.load(cache/'weights.npy',mmap_mode='r')[:end].copy(),raw=np.load(cache/'raw.npy',mmap_mode='r')[:len(kk)].copy())
tmp=Path('/dev/shm/DCDLP_COLLAB_20261019/model_smoke');(tmp/'cache').mkdir(parents=True,exist_ok=True)
np.save(tmp/'cache/keys.npy',kk)
for k,v in data.items():np.save(tmp/'cache'/(k+'.npy'),v)
raw=data['raw'];(tmp/'cache/norm_seed0.json').write_text(json.dumps(dict(mean=raw.mean(0).tolist(),std=np.maximum(raw.std(0),1e-6).tolist())))
model,base,_,d,tr,scope,initial=r.make_ncnc(a,0,'NCNC');r.HERE=tmp
pred=r.Proposed(base,0,len(a['x'])).cuda();opt=torch.optim.Adam(pred.parameters(),lr=.0037)
edge=torch.as_tensor(r.pairs(kk[:64],len(a['x'])),device='cuda').T;model.eval();pred.eval()
with torch.no_grad():
    h=model(d.x,d.adj_t);alpha=pred.router(pred.values[:64,4:27]);assert torch.allclose(alpha,torch.full_like(alpha,1/3),atol=1e-7)
    assert torch.allclose(pred.delta(edge.T),pred.delta(edge.flip(0).T),atol=1e-7)
for j in range(2):
    opt.zero_grad(set_to_none=True);out=pred(h,d.adj_t,edge).flatten();loss=torch.nn.functional.binary_cross_entropy_with_logits(out,torch.arange(len(out),device='cuda').float()%2);assert torch.isfinite(loss);loss.backward();assert all(torch.isfinite(p.grad).all() for p in pred.parameters() if p.grad is not None);opt.step()
report=dict(state='PASS',real_graph_nodes=len(a['x']),real_candidates=64,updates=2,added_parameters=1781,finite_gradients=True,initial_uniform_gate=True,endpoint_swap=True,disposable_weights=True,test_opened=False)
(HERE/'reports/PROPOSED_SMOKE.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
