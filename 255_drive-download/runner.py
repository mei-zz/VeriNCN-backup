"""Focused source/additive-head ablations of retained CONTRAST_JOINT; no sweeps."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ.setdefault(key,'2')
os.environ.setdefault('NUMBA_NUM_THREADS','4')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import types
import torch
from torch import nn

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
spec=importlib.util.spec_from_file_location('retained_joint_kernel',ROOT/'L2_JOINT_OPTIMIZATION_20261019/runner.py')
k=importlib.util.module_from_spec(spec);sys.modules[spec.name]=k;spec.loader.exec_module(k)
ORIGINAL_MAKE=k.make
ARMS=('NO_R','NO_G','NO_P','NO_ADDITIVE_L3')


def make(ds,seed,arm):
    values=ORIGINAL_MAKE(ds,seed,'CONTRAST_JOINT')
    v,model,pred,opt,data,tr,scope,a,stores,audit=values
    dsr=pred.base
    names=['R','G','P']
    if arm in ('NO_R','NO_G','NO_P'):
        removed=names.index(arm[3:])
        dsr.branches=nn.ModuleList([branch for i,branch in enumerate(dsr.branches) if i!=removed])
        names.pop(removed)
        with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
            dsr.router.score[2]=nn.Linear(16,2).cuda()
        nn.init.zeros_(dsr.router.score[2].weight);nn.init.zeros_(dsr.router.score[2].bias)
        added=1689
    else:
        assert arm=='NO_ADDITIVE_L3'
        del pred.head
        def zero_delta(self,edge):
            return torch.zeros((edge.shape[1],1),dtype=torch.float32,device=edge.device)
        pred.delta=types.MethodType(zero_delta,pred)
        added=1748
    opt=torch.optim.Adam([{'params':model.parameters(),'lr':v.p.b.NCFG[ds]['gnnlr']},
                          {'params':pred.parameters(),'lr':v.p.b.NCFG[ds]['prelr']}])
    total=sum(p.numel() for m in (model,pred) for p in m.parameters())
    assert total-audit['base_parameters']==added
    audit=dict(audit,arm=arm,added_parameters=added,total_parameters=total,
        gate_parameters=sum(p.numel() for p in dsr.router.parameters()),
        kept_source_branches=names,additive_L3=arm!='NO_ADDITIVE_L3',
        initial_full_state_sha256=k.f.statehash(torch,model,pred),
        ablation_scope='residual branch removed; its cached statistics remain in router inputs; L3 contrast remains in router even when additive L3 is removed')
    pred.set_store(stores['valid']);pred.eval()
    cpu=torch.get_rng_state();gpu=torch.cuda.get_rng_state()
    with torch.no_grad():
        pairs=torch.as_tensor(a['valid_pos'][:16],dtype=torch.long,device='cuda')
        w=dsr.alpha(pairs)
        assert w.shape==(len(pairs),len(names))
        assert torch.allclose(w.sum(1),torch.ones(len(pairs),device='cuda'))
        assert torch.allclose(w,dsr.alpha(pairs.flip(1)),atol=1e-7)
    torch.set_rng_state(cpu);torch.cuda.set_rng_state(gpu)
    return v,model,pred,opt,data,tr,scope,a,stores,audit


k.HERE=HERE
k.make=make
k.ARMS=ARMS

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=('prepare','run'))
    ap.add_argument('--dataset',required=True,choices=k.DATASETS)
    ap.add_argument('--seed',type=int,choices=range(3),default=0)
    ap.add_argument('--arm',choices=ARMS,default='NO_R');args=ap.parse_args()
    print(json.dumps(k.prepare(args.dataset) if args.command=='prepare' else k.run(args.dataset,args.seed,args.arm)))
