"""Does frozen L3 contrast improve L2 source allocation beyond uncentered context?

Reuse the already verified extraction/fit kernel without mutating its source.
Only feature assembly, gates and endpoint-independent interventions change.
"""
import os
os.environ.setdefault('OMP_NUM_THREADS', '2')
os.environ.setdefault('MKL_NUM_THREADS', '2')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '2')
os.environ.setdefault('NUMBA_NUM_THREADS', '4')
import argparse
import importlib.util
from pathlib import Path
import sys
import json
import numpy as np
import torch
from torch import nn

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
spec=importlib.util.spec_from_file_location('frozen_l2_screen_kernel', ROOT/'L2_SUPPORT_ROUTING_20261019/runner.py')
k=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=k
spec.loader.exec_module(k)
ARMS=('G_RICH','G_CONTRAST','G_CROSS','G_SUM','G_SHUFFLE','G_DUP_GRAPH')
ORIGINAL_DATA=k.data_for


def semantic_rows(ds, split, pairs):
    path=ROOT/'PAPER_THREE_INNOVATIONS_FINAL_20261017/context_cache'/ds/(split+'.npz')
    # Use actual frozen L3 values. Do not reimplement the definition.
    with np.load(path,allow_pickle=False) as z:
        keys=z['keys']
        # Canonical n is read from frozen train/validation-only input fixture.
        arrays=k.b.f.inputs('FINAL',ds)
        n=len(arrays['x'])
        pk=k.lm.key_of(pairs,n)
        ix=np.searchsorted(keys,pk)
        assert np.all(ix<len(keys)) and np.array_equal(keys[ix],pk)
        values=z['raw'][ix,:5].copy()
    assert np.allclose(values[:,4], values[:,2]-values[:,3], atol=1e-7)
    return values,k.sha(path)


def donor_for(struct,cos,monitor,seed):
    degree=np.minimum(np.floor(struct[:,[3,4]]/np.log(2.0)),6).astype(np.int64)
    degree.sort(axis=1)
    topology=np.minimum(np.floor(struct[:,[10,7]]/np.log(2.0)),6).astype(np.int64)
    bins=np.column_stack((degree,topology,np.floor(cos*4).astype(np.int64),monitor.astype(np.int64)))
    _,group=np.unique(bins,axis=0,return_inverse=True)
    order=np.argsort(group,kind='stable')
    bounds=np.r_[0,np.flatnonzero(np.diff(group[order]))+1,len(order)]
    donor=np.arange(len(struct))
    rng=np.random.RandomState(seed)
    for lo,hi in zip(bounds[:-1],bounds[1:]):
        rows=order[lo:hi]
        donor[rows]=rng.permutation(rows)
    assert np.array_equal(bins,bins[donor])
    return donor


def data_for(ds):
    a=ORIGINAL_DATA(ds)
    a['semantic_cache_hashes']={}
    a['shuffle_audit']={}
    for tag,split in [('pool','train'),('valid','valid')]:
        raw,hashvalue=semantic_rows(ds,split,a[tag+'_pairs'])
        monitor=a['pool_is_val'] if tag=='pool' else np.zeros(len(raw),bool)
        donor=donor_for(a[tag+'_struct'],raw[:,0],monitor,20261019+17*k.DS.index(ds)+(tag=='valid'))
        extra=np.column_stack((raw[:,4],raw[:,2],raw[:,2]+raw[:,3],raw[donor,4],a[tag+'_pair'][:,1]))
        # All arms have the same11-input pair encoder. Columns10..14 are alternatives,
        # not five simultaneous inputs to any gate.
        a[tag+'_pair']=np.column_stack((a[tag+'_pair'],extra)).astype(np.float32)
        a['semantic_cache_hashes'][tag]=hashvalue
        a['shuffle_audit'][tag]=dict(changed_fraction=float((np.abs(raw[:,4]-raw[donor,4])>1e-7).mean()),
            donor_sha256=k.ah(donor),contrast_std=float(raw[:,4].std()),cross_std=float(raw[:,2].std()),
            sum_std=float((raw[:,2]+raw[:,3]).std()),groups='degree/S/P3/cosine and existing monitor-membership; no outcome labels')
        if tag=='pool':
            # Split-restricted permutation preserves the actual train normalization.
            for selection in (monitor,~monitor):
                assert np.allclose(np.sort(raw[selection,4]),np.sort(raw[donor[selection],4]))
    return a


class Gate(nn.Module):
    def __init__(self,name):
        super().__init__()
        self.name=name
        self.feat=nn.Sequential(nn.Linear(11,16),nn.ReLU(),nn.Linear(16,16),nn.ReLU())
        self.struct=nn.Sequential(nn.Linear(12,16),nn.ReLU(),nn.Linear(16,16),nn.ReLU())
        self.score=nn.Sequential(nn.Linear(32,16),nn.ReLU(),nn.Linear(16,3))
        nn.init.zeros_(self.score[2].weight)
        nn.init.zeros_(self.score[2].bias)

    def forward(self,x,mask=None):
        pair,struct=x
        col={'G_RICH':14,'G_CONTRAST':10,'G_CROSS':11,'G_SUM':12,'G_SHUFFLE':13,'G_DUP_GRAPH':10}[self.name]
        values=torch.cat((pair[:,:10],pair[:,col:col+1]),1)
        return torch.softmax(self.score(torch.cat((self.feat(values),self.struct(struct)),1)),1)


def new_gates(seed,device):
    gates={}
    for name in ARMS:
        with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
            torch.manual_seed(20261019+seed)
            gates[name]=Gate(name).to(device)
    ref=gates[ARMS[0]].state_dict()
    for gate in gates.values():
        assert all(torch.equal(value,ref[key]) for key,value in gate.state_dict().items())
    return gates


def sanity(gates,device):
    with torch.no_grad():
        pair=torch.zeros(8,15,device=device)
        struct=torch.zeros(8,12,device=device)
        for gate in gates.values():
            w=gate((pair,struct))
            assert torch.allclose(w,torch.full_like(w,1/3))
    return dict(initial_weights_equal=True,all_gate_parameters=1523,all_arms_declared_gate_inputs=23,
                no_unread_parameter_padding=True,frozen_L3_definition_unchanged=True,
                input_redundancy_warning='G_RICH repeats cosine to match declared width; not equal information dimension. DUP_GRAPH duplicates G in R slot, retains P; output split has intentional redundancy.',
                semantic_definition='read from actual frozen context cache; r=q-b; q averages BOTH cross endpoint-neighborhood terms')


def logits_for(name,gate,inputs,host,residual,masks):
    weights=gate(inputs)
    values=torch.stack((residual[:,1],residual[:,1],residual[:,2]),1) if name=='G_DUP_GRAPH' else residual
    return host+(weights*values).sum(1),weights


def precheck(ds):
    a=data_for(ds)
    result=dict(dataset=ds,labels_used_for_design=False,semantic_cache_hashes=a['semantic_cache_hashes'],
        gate_feature_sha256=a['feature_cache_sha256'],shuffle=a['shuffle_audit'],
        correct_contrast_identity=True,no_new_split=True,test_opened=False)
    k.write(HERE/'reports'/('PRECHECK_'+ds+'.json'),result)
    return result


k.HERE=HERE
k.ARMS=ARMS
k.data_for=data_for
k.new_gates=new_gates
k.sanity=sanity
k.logits_for=logits_for

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('command',choices=('precheck','run'))
    ap.add_argument('--dataset',required=True,choices=k.DS)
    ap.add_argument('--seed',type=int,default=0,choices=range(10))
    args=ap.parse_args()
    print(json.dumps(precheck(args.dataset) if args.command=='precheck' else k.run(args.dataset,args.seed)))
