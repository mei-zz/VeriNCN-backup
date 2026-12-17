"""One fixed existing-count control in the newly retained L2+L3 host."""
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
import torch
from torch import nn
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
spec=importlib.util.spec_from_file_location('retained_fusion_kernel',ROOT/'L2_JOINT_OPTIMIZATION_20261019/runner.py')
k=importlib.util.module_from_spec(spec);sys.modules[spec.name]=k;spec.loader.exec_module(k)
ORIGINAL_MAKE=k.make


def make(ds,seed,arm):
    assert arm=='COUNT_NEW_FUSION'
    v,model,pred,opt,data,tr,scope,a,stores,audit=ORIGINAL_MAKE(ds,seed,'CONTRAST_JOINT')
    norm=k.f.read(k.f.cache(ds,'train').parent/('norm_seed'+str(seed)+'.json'))
    mu=np.asarray(norm['mean'])[5:7];sd=np.asarray(norm['std'])[5:7]
    count_values={}
    for store in stores.values():
        with np.load(k.f.cache(ds,store.context_split),allow_pickle=False) as z:
            assert np.array_equal(z['keys'],store.keys.cpu().numpy())
            count_values[id(store)]=torch.as_tensor(((z['raw'][:,5:7].astype(np.float64)-mu)/sd).astype(np.float32),device='cuda')
    class CountExpert(nn.Module):
        def __init__(self):
            super().__init__();self.kind='COUNT_ONLY';self.store=None;self.values=count_values
            with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
                torch.manual_seed(3100100+100*seed)
                self.encoder1=nn.Linear(2,6).cuda()
                self.encoder2=nn.Linear(6,7).cuda()
                self.head=nn.Linear(7,1).cuda()
            nn.init.zeros_(self.head.weight);nn.init.zeros_(self.head.bias)

        def forward(self,pairs):
            x=self.values[id(self.store)][self.store.lookup(pairs)]
            return self.head(torch.relu(self.encoder2(torch.relu(self.encoder1(x))))).flatten()
    dsr=pred.base
    dsr.branches[0]=CountExpert()
    assert sum(p.numel() for p in dsr.branches[0].parameters())==75
    pred.set_store(stores['valid'])
    opt=torch.optim.Adam([{'params':model.parameters(),'lr':v.p.b.NCFG[ds]['gnnlr']},
                          {'params':pred.parameters(),'lr':v.p.b.NCFG[ds]['prelr']}])
    total=sum(p.numel() for m in (model,pred) for p in m.parameters())
    assert total-audit['base_parameters']==1781
    with torch.no_grad():
        pairs=torch.as_tensor(a['valid_pos'][:16],dtype=torch.long,device='cuda')
        br=dsr.branches[0]
        assert torch.equal(br(pairs),torch.zeros(len(pairs),device='cuda'))
        assert torch.equal(br(pairs),br(pairs.flip(1)))
    audit=dict(audit,arm=arm,total_parameters=total,added_parameters=1781,
        R_replacement='existing COUNT_CONTEXT75:2->6->7->1; same original slot seed; log1p(T),log1p(S)',
        initial_full_state_sha256=k.f.statehash(torch,model,pred),
        capacity_note='75declared parameters each; original R has51structurally-active versus75count; do not claim equal effective function classes')
    return v,model,pred,opt,data,tr,scope,a,stores,audit


k.HERE=HERE
k.make=make
k.ARMS=('COUNT_NEW_FUSION',)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=('prepare','run'))
    ap.add_argument('--dataset',required=True,choices=k.DATASETS)
    ap.add_argument('--seed',type=int,choices=range(3),default=0)
    ap.add_argument('--arm',choices=k.ARMS,default='COUNT_NEW_FUSION');args=ap.parse_args()
    print(json.dumps(k.prepare(args.dataset) if args.command=='prepare' else k.run(args.dataset,args.seed,args.arm)))
