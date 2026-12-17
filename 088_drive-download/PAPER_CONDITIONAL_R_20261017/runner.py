"""Three predeclared falsification arms; all prior experiment files are read-only."""
import os
for _k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(_k,'2')
from pathlib import Path
import sys,json,time,random,hashlib,traceback,argparse
import numpy as np
TASK=Path(__file__).resolve().parent
ROOT=TASK.parent
FAST=ROOT/'PAPER_FAST_TRACK_20261016'
sys.path.insert(0,str(FAST));sys.path.insert(0,str(FAST/'semantic_binding'))
import host_reference as host
import h_cos
# The unchanged COS factory emits a feature audit; redirect that output into
# this campaign, rather than rewriting any previous FAST experiment artifact.
h_cos.HERE=TASK
ah=host.ah;write=host.write
ARMS=('C','H_SHUFFLE','H_COUNT')

def r_signatures(offsets,tokens,support):
    signatures=[]
    for i in range(len(support)):
        rows=tokens[offsets[i]:offsets[i+1]]
        if len(rows)>1:rows=rows[np.lexsort(rows.T[::-1])]
        signatures.append(hashlib.blake2b(np.ascontiguousarray(rows).tobytes()+np.asarray([support[i]],np.float32).tobytes(),digest_size=16).digest())
    return np.asarray(signatures,dtype='S16')

def donor_audit(keys,offsets,tokens,support,donor,frequency,seed,split):
    assert np.array_equal(np.sort(donor),np.arange(len(keys))), 'DONOR_NOT_PERMUTATION'
    assert np.array_equal(frequency,frequency[donor]), 'DONOR_OCCURRENCE_STRATUM_MISMATCH'
    sig=r_signatures(offsets,tokens,support);changed=sig!=sig[donor]
    weights=frequency[:,seed] if split=='train' else np.ones(len(keys),np.int64)
    assert weights.sum()>0
    count=np.diff(offsets)
    informative=(count>0)|(count[donor]>0)|(support>0)|(support[donor]>0)
    info_weight=weights[informative].sum()
    return {'split':split,'donor_hash':ah(donor),'keys_hash':ah(keys),'signature_hash':ah(sig),
      'source':'existing FAST cache donor_R; exact full occurrence-vector strata; label-free',
      'permutation_bijection':True,'every_seed_occurrence_frequency_preserved':True,
      'candidate_remapped_fraction':float(np.mean(donor!=np.arange(len(keys)))),
      'whole_R_changed_unique_fraction':float(changed.mean()),
      'whole_R_changed_scheduled_occurrence_fraction':float(np.dot(weights.astype(np.float64),changed)/weights.sum()),
      'signature_semantics':'lexicographically sorted descriptor multiset; multiplicities retained; order invariant',
      'changed_candidate_count':int(changed.sum()),
      'informative_candidate_count':int(informative.sum()),
      'changed_informative_fraction':float(changed[informative].mean()) if informative.any() else 0.,
      'changed_informative_scheduled_fraction':float(np.dot(weights[informative].astype(np.float64),changed[informative])/info_weight) if info_weight else 0.,
      'token_count_changed_fraction':float(np.mean(count!=count[donor])),
      'support_count_changed_fraction':float(np.mean(support!=support[donor])),
      'warning':'frequency strata can implicitly separate repeated positives from rare negatives; validation donors have no label strata',
      'cos_graph_pbd_permuted':False,'labels_used':False}

class RDonorStore:
    """Only the R branch sees donor indices; COS uses the original Store."""
    def __init__(self,original,donor):self.original=original;self.donor=donor
    def __getattr__(self,name):return getattr(self.original,name)
    def lookup(self,pairs):return self.donor[self.original.lookup(pairs)]

def decorate(base,stores,v,seed,a,ds,arm):
    torch=v.torch;nn=v.nn;audit={'arm':arm,'test_opened':False}
    if arm=='C':
        class PlainHost(nn.Module):
            def __init__(self,host_base):super().__init__();self.base=host_base
            def setalpha(self,alpha):return self.base.setalpha(alpha)
            def set_store(self,store):pass
            def forward(self,*args,**kwargs):return self.base(*args,**kwargs)
            def multidomainforward(self,*args,**kwargs):return self.base.multidomainforward(*args,**kwargs)
        base=PlainHost(base)
    elif arm=='H_SHUFFLE':
        proxies={};audits={}
        for sp,store in stores.items():
            with np.load(v.common('FAST',ds)/f'{sp}_features.npz',allow_pickle=False) as z:
                keys=z['keys'];donor=z['donor_R'];frequency=z['frequency']
                audits[sp]=donor_audit(keys,z['offsets'],z['tokens_rank'],z['support'],donor,frequency,seed,sp)
            proxies[sp]=RDonorStore(store,torch.as_tensor(donor,device='cuda'))
        assert len(base.branches)==1 and base.branches[0].kind=='R'
        class ShuffledR(nn.Module):
            def __init__(self):super().__init__();self.base=base
            def setalpha(self,alpha):return self.base.setalpha(alpha)
            def set_store(self,store):
                self.base.set_store(store)
                sp=next(k for k,s in stores.items() if s is store)
                self.base.branches[0].store=proxies[sp]
            def forward(self,*args,**kwargs):return self.base(*args,**kwargs)
            def multidomainforward(self,*args,**kwargs):return self.base.multidomainforward(*args,**kwargs)
        base=ShuffledR();base.set_store(stores['valid']);audit['R_shuffle']=audits
    elif arm=='H_COUNT':
        raw={}
        for sp,st in stores.items():
            raw[sp]=np.column_stack((np.log1p(np.diff(st.offsets.cpu().numpy())),np.log1p(st.support.cpu().numpy()))).astype(np.float64)
        with np.load(v.common('FAST',ds)/'train_features.npz',allow_pickle=False) as z:weights=z['frequency'][:,seed].astype(np.float64)
        mean=(raw['train']*weights[:,None]).sum(0)/weights.sum()
        std=np.maximum(np.sqrt(((raw['train']-mean)**2*weights[:,None]).sum(0)/weights.sum()),1e-6)
        values={sp:torch.as_tensor(((r-mean)/std).astype(np.float32),device='cuda') for sp,r in raw.items()}
        class CountResidual(nn.Module):
            def __init__(self,host_base):
                super().__init__();self.base=host_base;self.store=stores['valid'];self.values=values['valid']
                with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
                    torch.manual_seed(350200+seed)
                    self.encoder1=nn.Linear(2,16).cuda();self.encoder2=nn.Linear(16,8).cuda();self.head=nn.Linear(18,1).cuda()
                nn.init.zeros_(self.head.weight);nn.init.zeros_(self.head.bias)
                assert sum(q.numel() for m in (self.encoder1,self.encoder2,self.head) for q in m.parameters())==203
            def setalpha(self,alpha):return self.base.setalpha(alpha)
            def set_store(self,store):
                self.store=store;sp=next(k for k,s in stores.items() if s is store);self.values=values[sp]
                if hasattr(self.base,'set_store'):self.base.set_store(store)
            def delta(self,edge):
                c=self.values[self.store.lookup(edge.T)];h=torch.relu(self.encoder2(torch.relu(self.encoder1(c))))
                return self.head(torch.cat((h,h,c),1))
            def forward(self,x,adj,edge,*args,**kwargs):
                score=self.base(x,adj,edge,*args,**kwargs);return score+self.delta(edge).reshape(score.shape)
            def multidomainforward(self,x,adj,edge,*args,**kwargs):
                score=self.base.multidomainforward(x,adj,edge,*args,**kwargs);return score+self.delta(edge).reshape(score.shape)
        base=CountResidual(base)
        audit['count_control']={'architecture':'2->16 ReLU->8 ReLU; concatenate(hidden,hidden,zT,zS)->1','parameters':203,'structurally_disconnected_parameters':0,'normalization_mean':mean.tolist(),'normalization_std':std.tolist(),'fit':'actual20epoch train occurrences only','features':'log1p(T),log1p(S)','initialization_seed':350200+seed,'reference':'V34A C7 topology; fresh split/normalization; no old score comparison'}
    # This invokes the unchanged FAST COS implementation and its seed350100+seed fork.
    h_cos.factory.dataset=ds
    pred=h_cos.factory(base,stores,v,seed,a)
    audit['cos_head_initial_hash']=host.statehash([pred.head]);audit['cos_audit']=pred.cos_audit
    return pred,audit

def train(ds,seed,arm):
    assert seed in (0,1,2) and arm in ARMS, 'SCREEN_ONLY_NO_CONFIRMATION_AUTHORIZATION'
    target=TASK/'training'/ds/f'seed_{seed}'/arm;target.mkdir(parents=True,exist_ok=True)
    if (target/'result.json').exists():return json.loads((target/'result.json').read_text())
    v=host.runtime();torch=v.torch;torch.set_num_threads(2)
    assert (host.CACHE/ds/'READY.json').is_file(),'MISSING_FROZEN_PREPARATION'
    stores={sp:v.Store('FAST',ds,sp,seed) for sp in ('train','valid')}
    mapping='A1' if arm=='H_SHUFFLE' else 'A0'
    model,base,opt,data,tr,scope,a,initial,baseparams,slots=v.make('FAST',ds,seed,mapping,stores)
    base_hash=host.statehash([model,base])
    pred,audit=decorate(base,stores,v,seed,a,ds,arm)
    opt=torch.optim.Adam([{'params':model.parameters(),'lr':v.p.b.NCFG[ds]['gnnlr']},{'params':pred.parameters(),'lr':v.p.b.NCFG[ds]['prelr']}])
    total=sum(q.numel() for obj in (model,pred) for q in obj.parameters());added=total-baseparams
    assert added=={'C':33,'H_SHUFFLE':108,'H_COUNT':236}[arm],(arm,added)
    fullhash=host.statehash([model,pred]);schedule=np.load(host.shared(ds,seed),mmap_mode='r')
    ctx={};history=[];trace=[];curve={};iterator=scope['PermIterator'];start=time.time()
    def fixed_neg(*args,**kwargs):
        arr=np.asarray(schedule[ctx['epoch']-1]);ctx['negative_hash']=ah(arr)
        return torch.as_tensor(arr.T.copy(),dtype=torch.long,device=tr.device)
    def checked_iter(*args,**kw):
        it=iterator(*args,**kw);ctx['perm_hash']=ah(it.idx.cpu().numpy());return it
    scope['negative_sampling']=fixed_neg;scope['PermIterator']=checked_iter
    write(target/'CONTROL_AUDIT.json',audit)
    try:
        torch.cuda.reset_peak_memory_stats()
        for epoch in range(1,21):
            ctx['epoch']=epoch;pred.set_store(stores['train'])
            loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,v.p.b.NCFG[ds]['batch'],True,[],None)
            assert np.isfinite(loss),'NONFINITE_LOSS'
            trace.append({'epoch':epoch,'negative_hash':ctx['negative_hash'],'permutation_hash':ctx['perm_hash'],'cpu_rng_hash':ah(torch.get_rng_state().numpy()),'cuda_rng_hash':ah(torch.cuda.get_rng_state().cpu().numpy())})
            row={'epoch':epoch,'loss':float(loss),'seconds':time.time()-start}
            if epoch in (5,20):
                py=random.getstate();ns=np.random.get_state();cpu=torch.get_rng_state();gpu=torch.cuda.get_rng_state();pred.set_store(stores['valid'])
                metrics,ps,ng=v.evaluate(model,pred,data,a);curve[str(epoch)]=metrics;row['validation']=metrics
                np.savez_compressed(target/f'validation_epoch{epoch}.npz',positive=ps,negative=ng)
                random.setstate(py);np.random.set_state(ns);torch.set_rng_state(cpu);torch.cuda.set_rng_state(gpu)
            history.append(row);write(target/'progress.json',{'state':'RUNNING','dataset':ds,'seed':seed,'arm':arm,**row,'test_opened':False})
            print('CONDITIONAL_R',ds,seed,arm,epoch,float(loss),curve.get(str(epoch),{}),flush=True)
        checkpoint=target/'final.pt';tmp=target/'final.pt.tmp'
        torch.save({'epoch':20,'model':model.state_dict(),'predictor':pred.state_dict(),'dataset':ds,'seed':seed,'arm':arm},tmp);os.replace(tmp,checkpoint)
        result={'state':'COMPLETE','dataset':ds,'seed':seed,'arm':arm,'epochs':20,'curve':curve,'validation':curve['20'],'history':history,'trace':trace,'initial_backbone_hash':initial,'initial_base_model_hash':base_hash,'initial_full_model_hash':fullhash,'base_host_parameters':baseparams,'total_parameters':total,'added_parameters':added,'expert_initializations':slots,'control_audit':audit,'last_gradient_audit':{k:{'grad_none':q.grad is None,'nonzero':None if q.grad is None else int(torch.count_nonzero(q.grad))} for k,q in pred.named_parameters() if ('encoder' in k or 'head' in k)},'wall_seconds':time.time()-start,'peak_gpu_mb':torch.cuda.max_memory_allocated()/2**20,'input_hashes':{k:ah(z) for k,z in a.items()},'schedule_hash':ah(schedule),'checkpoint_hash':host.sha(checkpoint),'configuration':v.p.b.NCFG[ds],'provenance':{**host.provenance(),'conditional_runner':host.sha(__file__),'h_cos':host.sha(h_cos.__file__)},'test_opened':False,'old_test_accessed':False,'confirmation_opened':False}
        write(target/'result.json',result);write(target/'progress.json',{'state':'COMPLETE','epoch':20,'test_opened':False});return result
    except BaseException:
        write(target/'progress.json',{'state':'FAILED','traceback':traceback.format_exc(),'test_opened':False});raise

def synthetic_audit():
    keys=np.arange(4);off=np.asarray([0,1,2,3,4]);tokens=np.arange(24,dtype=np.float32).reshape(4,6);support=np.asarray([1,2,3,4]);donor=np.asarray([1,0,3,2]);freq=np.asarray([[2,3,4],[2,3,4],[1,1,1],[1,1,1]])
    r=donor_audit(keys,off,tokens,support,donor,freq,0,'train');assert r['whole_R_changed_unique_fraction']==1
    class Fake:
        def lookup(self,pairs):return np.asarray(pairs)
    original=Fake();proxy=RDonorStore(original,donor)
    assert np.array_equal(proxy.lookup([0,2]),[1,3]) and np.array_equal(original.lookup([0,2]),[0,2])
    invalid=False
    try:donor_audit(keys,off,tokens,support,np.asarray([2,1,0,3]),freq,0,'train')
    except AssertionError:invalid=True
    assert invalid
    repeated=np.asarray([[1.,2.,3.,0,0,0],[4.,5.,6.,0,0,0],[1.,2.,3.,0,0,0]],np.float32)
    assert np.array_equal(r_signatures(np.asarray([0,3]),repeated,np.asarray([2.])),r_signatures(np.asarray([0,3]),repeated[[2,0,1]],np.asarray([2.])))
    import torch
    enc1=torch.nn.Linear(2,16);enc2=torch.nn.Linear(16,8);head=torch.nn.Linear(18,1)
    assert sum(p.numel() for m in (enc1,enc2,head) for p in m.parameters())==203
    c=torch.randn(20,2);h=torch.relu(enc2(torch.relu(enc1(c))));head(torch.cat((h,h,c),1)).square().mean().backward()
    assert all(p.grad is not None for m in (enc1,enc2,head) for p in m.parameters())
    output={'state':'PASS','donor_permutation_and_frequency_assertions':True,'whole_R_not_COS_remapped':True,'count203_parameter_and_connected_gradient_check':True,'test_opened':False}
    write(TASK/'SYNTHETIC_CONTROL_AUDIT.json',output);print(json.dumps(output))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=('train','synthetic-audit'));p.add_argument('--dataset',choices=('cora','pubmed','citeseer'));p.add_argument('--seed',type=int,default=0);p.add_argument('--arm',choices=ARMS);args=p.parse_args()
    if args.command=='synthetic-audit':synthetic_audit()
    else:
        assert args.dataset and args.arm
        train(args.dataset,args.seed,args.arm)
