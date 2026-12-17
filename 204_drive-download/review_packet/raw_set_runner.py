"""Complete the predeclared response/raw by graph/set factorial, three fits only."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'3')
os.environ.setdefault('NUMBA_NUM_THREADS','4');os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import sys,json,importlib.util,argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;PARENT=ROOT/'L3_RESPONSE_GRAPH100_20261021';sys.path.insert(0,str(PARENT))
sp=importlib.util.spec_from_file_location('rawset_parent',PARENT/'runner.py');p=importlib.util.module_from_spec(sp);sys.modules[sp.name]=p;sp.loader.exec_module(p)
import torch
from torch import nn
original_make=p.make

class RawSet(p.Wrapper):
 def __init__(self,base,seed,arm,stores):
  nn.Module.__init__(self);assert arm=='RAW_SET';self.base=base;self.arm=arm;self.store=stores['train'];self.supplement=p.Head(seed).cuda();self.cache={id(store):p.Cache(split,seed,'RAW_G',store) for split,store in stores.items()}
 def added_delta(self,edge):
  ix=self.store.lookup(edge.T);return torch.cat([self.supplement(self.cache[id(self.store)].batch(ix[lo:lo+p.CHUNK]),'RESP_SET') for lo in range(0,len(ix),p.CHUNK)])

def make(seed,arm):
 out=original_make(seed,arm);model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref=out;old=json.loads((PARENT/'results/RESP_SET'/('seed%d'%seed)/'result.json').read_text());raw=json.loads((PARENT/'results/RAW_G'/('seed%d'%seed)/'result.json').read_text());assert audit['total_parameters']==old['parameter_audit']['total_parameters']==raw['parameter_audit']['total_parameters'];assert audit['initial_actual_host_hash']==old['parameter_audit']['initial_actual_host_hash'];assert audit['initial_new_head_hash']==old['parameter_audit']['initial_new_head_hash']==raw['parameter_audit']['initial_new_head_hash'];assert {k:p.ah(v) for k,v in a.items()}==old['input_hashes'];audit.update(input_features='exact original RAW_G cache and training normalization',aggregation='exact original RESP_SET forward',reference='L3_RESPONSE_GRAPH100_20261021',no_previous_runs_repeated=True)
 return out

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['smoke','train']);ap.add_argument('--seed',type=int,choices=[0,1,2],default=0);z=ap.parse_args();p.HERE=HERE;p.Wrapper=RawSet;p.make=make;p.train(z.seed,'RAW_SET',z.command=='smoke')
