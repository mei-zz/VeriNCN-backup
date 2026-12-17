"""Engineering reference H = NCNC + frozen-definition R-HSPE + ordinary COS.

No semantic-binding candidate is trained: its predeclared gate failed.
This reference uses only the shared train-derived four-key discovery archive.
"""
import os
for name in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(name,'2')
from pathlib import Path
import argparse,sys,hashlib,json
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))

def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True);p=path.with_suffix('.tmp')
    p.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n',encoding='utf8');p.replace(path)

def cosine(x,keys):
    n=len(x);out=np.empty(len(keys),np.float32)
    for begin in range(0,len(keys),4096):
        k=keys[begin:begin+4096]
        out[begin:begin+len(k)]=np.einsum('ij,ij->i',x[k//n],x[k%n])
    return out

def factory(base,stores,v,seed,a):
    torch=v.torch;nn=v.nn
    x=np.asarray(a['x'],np.float32).copy();x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
    raw={};keys={}
    for sp,st in stores.items():
        keys[sp]=st.keys.detach().cpu().numpy();raw[sp]=cosine(x,keys[sp])
    # Store's training occurrence weights come from the cache generated from
    # exactly the shared seed-specific 20-epoch negative schedules.
    ds=factory.dataset
    with np.load(v.common('FAST',ds)/'train_features.npz',allow_pickle=False) as z:
        assert np.array_equal(z['keys'],keys['train'])
        weights=z['frequency'][:,seed].astype(np.float64)
    scalar=raw['train'].astype(np.float64);assert weights.sum()>0
    mean=float(np.dot(scalar,weights)/weights.sum())
    std=float(max(np.sqrt(np.dot((scalar-mean)**2,weights)/weights.sum()),1e-6))
    features={sp:torch.as_tensor(np.repeat(((r.astype(np.float64)-mean)/std).astype(np.float32)[:,None],2,axis=1),device='cuda') for sp,r in raw.items()}
    audit={'dataset':ds,'seed':seed,'method':'H=NCNC+R-HSPE+standardized original endpoint cosine',
        'mean':mean,'std':std,'fit':'seed-specific actual training occurrences only over all20epochs',
        'cosine':'float32 raw input attributes; L2 normalization; zero-vector cosine0',
        'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'test_opened':False,'candidate_innovation_claim':False,'adapter_parameters':33,
        'input_hashes':{k:hashlib.sha256(np.ascontiguousarray(z).tobytes()).hexdigest() for k,z in a.items()}}
    write(HERE/'runtime'/ds/f'H_FEATURE_AUDIT_seed{seed}.json',audit)
    class H(nn.Module):
        def __init__(self):
            super().__init__();self.base=base;self.store=stores['valid'];self.values=features['valid']
            with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
                torch.manual_seed(350100+seed)
                self.head=nn.Sequential(nn.Linear(2,8),nn.ReLU(),nn.Linear(8,1)).cuda()
            nn.init.zeros_(self.head[2].weight);nn.init.zeros_(self.head[2].bias)
            self.cos_audit=audit
            assert sum(p.numel() for p in self.head.parameters())==33
        def setalpha(self,alpha):return self.base.setalpha(alpha)
        def set_store(self,store):
            self.store=store
            sp=next(name for name,st in stores.items() if st is store)
            self.values=features[sp];self.base.set_store(store)
        def correction(self,edge):return self.head(self.values[self.store.lookup(edge.T)])
        def forward(self,x,adj,edge,*args,**kwargs):
            answer=self.base(x,adj,edge,*args,**kwargs)
            return answer+self.correction(edge).reshape(answer.shape)
        def multidomainforward(self,x,adj,edge,*args,**kwargs):
            answer=self.base.multidomainforward(x,adj,edge,*args,**kwargs)
            return answer+self.correction(edge).reshape(answer.shape)
    return H()

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--dataset',required=True,choices=('cora','pubmed','citeseer'));parser.add_argument('--seed',type=int,default=0);parser.add_argument('--prepare-only',action='store_true');args=parser.parse_args()
    from host_reference import prepare,train
    prepare(args.dataset)
    if not args.prepare_only:
        factory.dataset=args.dataset
        train(args.dataset,args.seed,'H',pred_factory=factory)

if __name__=='__main__':main()
