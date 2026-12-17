"""DSR V32 finite candidate-adaptive structural expert routing experiment."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ.setdefault(k,'2')
os.environ.setdefault('NUMBA_NUM_THREADS','24');os.environ.setdefault('PYTHONDONTWRITEBYTECODE','1')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import sys,time,json,hashlib,importlib.util,gc,signal,traceback,random,itertools,math
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'HYPERGRAPH_RESEARCH/DSR_V32';ART=ROOT/'result/innovation2/DSR_V32'
os.environ.setdefault('NUMBA_CACHE_DIR',str(OUT/'numba_cache'))
spec=importlib.util.spec_from_file_location('v30b_runtime',ROOT/'HYPERGRAPH_RESEARCH/PBD_V30B/scripts/run30b.py')
b=importlib.util.module_from_spec(spec);sys.modules[spec.name]=b;spec.loader.exec_module(b)
p=b.p;s=b.s;np=b.np;torch=b.torch;nn=b.nn;METRICS=('ce','mrr','hits10','hits20','auc')
HIST_B=ROOT/'HYPERGRAPH_RESEARCH/PBD_V30B';HIST_COMMON=ROOT/'HYPERGRAPH_RESEARCH/PAPER_SPRINT_01'
ARMS=('A0','A1','A2','A3','A4','A5','A6','A7','A8','A9','A10')
ROUTED=('A4','A5','A6','A7','A8','A9','A10')
COMPATIBLE_RUNNERS={'c3dc2c2c3c3d2a1398fa1b5ba06def6ec26b8e3dc8c1ed51dafffe27c8ed06a6':'Only retrospective diagnostic label-vector length is corrected; architecture, features, optimizer, sampling, training and checkpoint evaluation are unchanged.'}
EXPERTS={'A0':(),'A1':('R',),'A2':('G',),'A3':('P',),'A4':('R','G','P'),'A5':('R','G','P'),
 'A6':('R','G','P'),'A7':('G','G','G'),'A8':('R','R','R'),'A9':('R','G','P'),'A10':('R','G','P')}
PROTOCOL={'id':'DSR_V32_FIXED_FINAL5_V1','workspace':'DCDLP-main','datasets':['cora','pubmed'],
 'path_expert':'PBD selected before V32 from V30B paired validation: mean MRR gains over GRAPH-duplicate were +0.001614 Cora / +0.003272 PubMed and over static P3/P4 were +0.001196 / +0.004301; V30B completed seed replication and inner validation. The exact fixed PBD feature is reused.',
 'experts':'R=unchanged frozen75-parameter R-HSPE slot; G=exact PAPER-SPRINT/V30B 75-parameter GRAPH adapter; P=exact PBD_V30B 75-parameter adapter.',
 'router':'Linear(6,8),ReLU,Linear(8,3),softmax; last layer weight/bias zero so initial logits0 and alpha=1/3. Context six symmetric candidate-masked structural scalars per request.',
 'context':['log1p(R token count)','log1p(R support count)','log1p(P3)','log1p(P4)','log1p(deg_u+deg_v)','log1p(abs(deg_u-deg_v))'],
 'context_scaling':'Occurrence-weighted mean/std fit on each seed actual five-epoch train occurrence schedule only; endpoints masked individually; undirected symmetric.',
 'arms':{'A0':'NCNC','A1':'NCNC+R','A2':'NCNC+G','A3':'NCNC+P','A4':'R+G+P fixed 1/3','A5':'R+G+P three globally learned logits','A6':'R+G+P candidate router','A7':'G+G+G candidate router independent slots','A8':'R+R+R candidate router independent slots','A9':'R+G+P with context correspondence cycle-shuffled inside fixed projected-degree/P3/P4 strata','A10':'R+G+P candidate router with zero context'},
 'parameterization':'A4-A10 each exactly308 added trainable parameters:225 expert parameters plus83 router/capacity parameters. A4 has an unreadable83-parameter trainable pad; A5 has3 active global logits plus80 unreadable trainable pad. These pads cannot access candidate data and receive no gradients. A6-A10 use the83-parameter specified router. A0 has0; A1-A3 each75.',
 'slot_initialization':'Common source-specific slot initialization based on3100100+100*seed+slot: R primary slot0, G primary slot1, P primary slot2; duplicate G uses slots1,3,4; duplicate R slots0,5,6. Matched branch copies are exactly initialized equal; duplicate branches independent.',
 'epochs':5,'checkpoint':'final epoch only','primary_metric':'validation MRR','secondary':['CE','Hits@10','Hits@20','AUC'],
 'phase_A_seeds':[0,1,2],'phase_B_seeds':[3,4,5,6,7],
 'replication_gate':'A6-A7 or A6-A4 positive mean MRR with at least2/3 paired wins on either Cora/PubMed; any eligible contrast triggers fixed seed3-7 replication.',
 'phase_B_arms':'A4,A5,A6,A7,A9 plus strongest single A1/A2/A3 chosen by phase-A validation mean per dataset; six distinct arms maximum.',
 'transfer':'If phase B triggers, Citeseer seeds0-2 fixed validation protocol; compare A0,A1,A2,A4,A6,A7.',
 'inner':'If independent seed3-7 nominated A6-A7 or A6-A4 mean>0 and>=3/5 wins, run exactly one 10% original TRAIN-derived split for the first eligible pair in fixed order Cora then PubMed, A7 then A4; seeds0-2, arms A4,A6,A7,A9.',
 'test_opened':False,'innovation1_modified':False,'no_tuning':True,'workers':6,'cpu_preprocessing_threads':24}

def write(name,x):p.write(ART/name,x)
def md(name,text):ART.mkdir(parents=True,exist_ok=True);(ART/name).write_text(text+'\n',encoding='utf8')
def sha(x):return p.sha(x)

def inputs(phase,ds):
    if ds=='citeseer':
        path=OUT/'sealed_inputs/citeseer.npz'
        with np.load(path) as z:return {k:z[k] for k in ('x','train','valid_pos','valid_neg')}
    if phase=='INNER':
        with np.load(OUT/'inner'/f'{ds}.npz') as z:return {k:z[k] for k in ('x','train','valid_pos','valid_neg')}
    with np.load(HIST_B/'sealed_inputs'/f'{ds}.npz') as z:return {k:z[k] for k in ('x','train','valid_pos','valid_neg')}

def common(phase,ds):
    if phase in ('SCREEN','CHECK0','CHECK1') and ds in ('cora','pubmed'):return HIST_COMMON/'data/SCREEN'/ds
    if phase=='INNER':return OUT/'data/INNER'/ds
    if phase=='REPLICATION':return OUT/'data/REPLICATION'/ds
    return OUT/'data/SCREEN'/ds
def pbd_folder(phase,ds):
    if phase in ('SCREEN','CHECK0','CHECK1') and ds in ('cora','pubmed'):return HIST_B/'features/SCREEN'/ds
    return OUT/'features'/phase/ds
def ctx_folder(phase,ds):return OUT/'router_features'/('SCREEN' if phase in ('CHECK0','CHECK1') else phase)/ds
def job(phase,ds,seed,arm):return OUT/'training'/phase/ds/f'seed_{seed}'/arm
def target_present(keys,train,n):
    edge=np.sort(np.asarray(train,dtype=np.int64),axis=1);train_keys=np.sort(edge[:,0]*n+edge[:,1]);idx=np.searchsorted(train_keys,keys)
    present=idx<len(train_keys)
    if present.any():present[present]&=train_keys[idx[present]]==keys[present]
    return present

def install_paths():
    # Reuse V30B's exact PBD preparation and subprocess manager, scoped to new output.
    b.OUT=OUT;b.ART=ART;b.OLD_OUT=ROOT/'HYPERGRAPH_RESEARCH/DA_NBR_V30A'
    b.inputs=inputs;b.cp=common;b.fp=pbd_folder;b.job=job;b.integrity=integrity
    v=b.v;v.OUT=OUT;v.ART=ART;p.OUT=OUT;p.ART=ART;p.inputs=inputs

def source_records():
    m=p.read(HIST_B/'../..'/'result/innovation2/PBD_V30B/LOCAL_SOURCE_MANIFEST.json')
    assert m['logical_workspace']=='DCDLP-main'
    rows=[]
    for rel,expected in m['source_sha256'].items():
        actual=sha(ROOT/rel);rows.append({'path':rel,'historical_sha256':expected,'actual_sha256':actual,'match':actual==expected})
    assert all(r['match'] for r in rows),'FROZEN_SOURCE_MISMATCH'
    assert ROOT==Path('/home/zhoulihui/DCDLP-main') and (ROOT/'src/dcdlp').is_dir()
    b.s.assert_frozen()
    return m,rows

def integrity():
    m=p.read(ART/'LOCAL_SOURCE_MANIFEST.json')
    assert m['logical_workspace']=='DCDLP-main' and ROOT==Path('/home/zhoulihui/DCDLP-main')
    for rel,h in m['source_sha256'].items():assert sha(ROOT/rel)==h,'SOURCE_MUTATION '+rel
    for rel,h in p.read(ART/'SOURCE_FREEZE.json').items():assert sha(OUT/rel)==h,'DSR_SOURCE_MUTATION '+rel
    b.s.assert_frozen()

def masked_context(phase,ds,seeds):
    from paths import adjacency,has
    a=inputs(phase,ds);n=len(a['x']);ptr,mem=adjacency(n,a['train']);degree=np.diff(ptr)
    cp=common(phase,ds);pf=pbd_folder(phase,ds)
    with np.load(cp/'train_features.npz') as z:tk=z['keys'];tgraph=z['graph'];toff=z['offsets'];tfreq=z['frequency']
    with np.load(cp/'valid_features.npz') as z:vk=z['keys'];vgraph=z['graph'];voff=z['offsets'];vsupport=z['support'];vfreq=z['frequency']
    ans={};dest=ctx_folder(phase,ds);dest.mkdir(parents=True,exist_ok=True)
    for split,keys,graph,off,support,freq in [('train',tk,tgraph,toff,None,tfreq),('valid',vk,vgraph,voff,vsupport,vfreq)]:
        with np.load(cp/f'{split}_features.npz') as z:
            # support is needed for both train and valid.
            support=z['support']
        with np.load(pf/f'{split}.npz') as z:
            assert np.array_equal(keys,z['keys']);P=z['static'][:,0].astype(np.float64)
            P=np.rint(np.expm1(P)).astype(np.int64);P4=np.rint(np.expm1(z['static'][:,1].astype(np.float64))).astype(np.int64)
        u=keys//n;v=keys%n;present=target_present(keys,a['train'],n)
        du=degree[u]-present;dv=degree[v]-present
        raw=np.c_[np.log1p(np.diff(off)),np.log1p(support),np.log1p(P),np.log1p(P4),np.log1p(du+dv),np.log1p(np.abs(du-dv))]
        assert np.isfinite(raw).all() and (du>=0).all() and (dv>=0).all()
        bits=graph.astype(np.float32).view(np.uint32);cn=np.rint(np.expm1(graph[:,0].astype(np.float64))).astype(np.int64)
        db=np.sort(np.floor(np.log2(np.c_[du,dv]+1)).astype(np.int64),axis=1)
        # All six coordinates move together; no candidate labels or occurrence
        # multiplicity enter this fixed degree/GRAPH/P3/P4 stratum permutation.
        groups={}
        shuffle_phase='SCREEN' if phase in ('CHECK0','CHECK1') else phase
        for i in range(len(keys)):
            key=(int(db[i,0]+db[i,1]),int(abs(db[i,1]-db[i,0])),int(np.floor(np.log2(cn[i]+1))),int(np.floor(np.log2(P[i]+1))),int(np.floor(np.log2(P4[i]+1))))
            groups.setdefault(key,[]).append(i)
        donor=np.arange(len(keys),dtype=np.int64);import hashlib as _hh
        for ids in groups.values():
            if len(ids)>1:
                order=sorted(ids,key=lambda i:_hh.sha256((f'DSR32/{shuffle_phase}/{ds}/{split}/'+str(int(keys[i]))).encode()).digest())
                donor[order]=np.roll(order,1)
        assert np.array_equal(np.sort(donor),np.arange(len(keys)))
        changed=np.any(raw!=raw[donor],axis=1)
        np.savez_compressed(dest/f'{split}_context_raw.npz',keys=keys,context=raw,donor=donor,degree_u=du,degree_v=dv,cn=cn,P3=P,P4=P4,token_count=np.diff(off),support=support,frequency=freq,changed=changed)
        ans[split]={'keys':keys,'context':raw,'donor':donor,'frequency':freq,'changed':changed,
          'n':n,'input_hashes':{k:p.ah(vv) for k,vv in a.items()},'cache_hash':sha(dest/f'{split}_context_raw.npz')}
    # Per seed train-occurrence scaling, no valid statistics enter fit.
    for j,seed in enumerate(seeds):
        x=ans['train']['context'].astype(np.float64);w=ans['train']['frequency'][:,j].astype(np.float64)
        assert w.sum()>0
        mu=(x*w[:,None]).sum(0)/w.sum();sd=np.sqrt(((x-mu)**2*w[:,None]).sum(0)/w.sum()).clip(1e-6)
        p.write(dest/f'norm_seed{seed}.json',{'mean':mu.tolist(),'std':sd.tolist(),'fit':'actual train occurrences only; no validation labels/features'})
    occurrence_change={}
    for j,seed in enumerate(seeds):
        w=ans['train']['frequency'][:,j].astype(np.float64);ch=ans['train']['changed']
        occurrence_change[str(seed)]={'changed_scheduled_occurrence_fraction':float((w*ch).sum()/w.sum()),'train_unique_candidate_fraction':float(ch.mean())}
    p.write(dest/'READY.json',{'state':'PASS','phase':phase,'dataset':ds,'feature':'six symmetric target-masked structures','label_free_shuffle':True,
       'changed_unique_fraction':{k:float(v['changed'].mean()) for k,v in ans.items()},'train_occurrence_change_by_seed':occurrence_change,'context_hashes':{k:v['cache_hash'] for k,v in ans.items()},
       'input_hashes':ans['train']['input_hashes'],'test_opened':False})
    return ans

class Store(p.Store):
    def __init__(self,phase,ds,split,seed):
        self.n=len(inputs(phase,ds)['x']);cp=common(phase,ds);folder=pbd_folder(phase,ds)
        with np.load(cp/f'{split}_features.npz') as z:
            for nm in ('keys','offsets','tokens_rank','support'):setattr(self,nm,torch.as_tensor(z[nm],device='cuda'))
            graph=z['graph'];gn=p.read(cp/f'graph_norm_seed{seed}.json')
            self.graph=torch.as_tensor(((graph.astype(np.float64)-gn['mean'])/gn['std']).astype(np.float32),device='cuda')
        norm=p.read(folder/f'norm_seed{seed}.json')
        with np.load(folder/f'{split}.npz') as z:
            assert np.array_equal(z['keys'],self.keys.cpu().numpy())
            means=norm['pbd']['mean'];std=norm['pbd']['std'];pv=((z['pbd'].astype(np.float64)-means)/std).astype(np.float32)
            self.path=torch.as_tensor(pv,device='cuda')
        ctx=ctx_folder(phase,ds);cnorm=p.read(ctx/f'norm_seed{seed}.json')
        with np.load(ctx/f'{split}_context_raw.npz') as z:
            assert np.array_equal(z['keys'],self.keys.cpu().numpy())
            self.raw_context=z['context'].astype(np.float32);self.donor_context=torch.as_tensor(z['donor'],device='cuda')
            cv=((self.raw_context.astype(np.float64)-cnorm['mean'])/cnorm['std']).astype(np.float32)
            self.context=torch.as_tensor(cv,device='cuda');self.changed_fraction=float(z['changed'].mean())

class Expert(p.Branch):
    def forward(self,pairs):
        if self.kind=='R':return super().forward(pairs)
        st=self.store;rows=st.lookup(pairs)
        if self.kind=='P':values=st.path[rows]
        else:values=st.graph[rows]
        xx=values.new_zeros((len(pairs),6));xx[:,:2]=values
        emb=torch.relu(self.encoder(xx));summary=torch.cat((emb,emb,emb.new_zeros((len(pairs),2))),1)
        return self.head(summary).flatten()

class Router(nn.Module):
    def __init__(self,seed):
        super().__init__()
        with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
            torch.manual_seed(3203200+seed);self.net=nn.Sequential(nn.Linear(6,8),nn.ReLU(),nn.Linear(8,3))
        nn.init.zeros_(self.net[2].weight);nn.init.zeros_(self.net[2].bias)
    def forward(self,x):return torch.softmax(self.net(x),dim=-1)

class CapacityPad(nn.Module):
    """Trainable matched-capacity parameters that are intentionally unreadable."""
    def __init__(self,n):
        super().__init__();self.value=nn.Parameter(torch.zeros(n))

class DSR(nn.Module):
    def __init__(self,base,branches,arm,seed):
        super().__init__();self.base=base;self.branches=nn.ModuleList(branches);self.arm=arm;self.store=None
        if arm=='A4':self.capacity_pad=CapacityPad(83)
        elif arm=='A5':self.global_logits=nn.Parameter(torch.zeros(3));self.capacity_pad=CapacityPad(80)
        elif arm in ROUTED:self.router=Router(seed)
    def setalpha(self,a):return self.base.setalpha(a)
    def set_store(self,store):
        self.store=store
        for q in self.branches:q.store=store
    def alpha(self,pairs):
        if self.arm=='A4':return pairs.new_full((len(pairs),3),1/3,dtype=torch.float32)
        if self.arm=='A5':return torch.softmax(self.global_logits,0).expand(len(pairs),3)
        if self.arm=='A10':x=self.store.context.new_zeros((len(pairs),6))
        else:
            ix=self.store.lookup(pairs);x=self.store.context[ix]
            if self.arm=='A9':x=self.store.context[self.store.donor_context[ix]]
        return self.router(x)
    def residual(self,pairs):
        if len(self.branches)==1:return self.branches[0](pairs)
        alpha=self.alpha(pairs);vals=torch.stack([e(pairs) for e in self.branches],dim=1)
        return (alpha*vals).sum(1)
    def forward(self,x,adj,edge,*args,**kwargs):
        base=self.base(x,adj,edge,*args,**kwargs)
        if not self.branches:return base
        return base+self.residual(edge.T).reshape((-1,)+(1,)*(base.ndim-1))
    def multidomainforward(self,x,adj,edge,*args,**kwargs):
        base=self.base.multidomainforward(x,adj,edge,*args,**kwargs)
        if not self.branches:return base
        return base+self.residual(edge.T).reshape((-1,)+(1,)*(base.ndim-1))

def instances(arm):
    if arm=='A7':return [('G',1),('G',3),('G',4)]
    if arm=='A8':return [('R',0),('R',5),('R',6)]
    types=EXPERTS[arm];idx={'R':0,'G':1,'P':2}
    return [(kind,idx[kind]) for kind in types]

def make(phase,ds,seed,arm,stores):
    old=s.input_data;s.input_data=lambda dataset,test=False:inputs(phase,dataset) if not test else (_ for _ in ()).throw(AssertionError('TEST_SEAL'))
    try:model,base,_,_,data,tr,scope,a,initial=s.make_models(ds,seed,'C0')
    finally:s.input_data=old
    baseparams=sum(q.numel() for m in (model,base) for q in m.parameters());branches=[];hashes=[]
    for kind,slot in instances(arm):
        br=Expert(SimpleNamespace(features=a['x']),ds,seed,slot).to('cuda');br.kind=kind
        hashes.append({'kind':kind,'slot':slot,'sha256':hashlib.sha256(b''.join(q.detach().cpu().numpy().tobytes() for q in br.parameters())).hexdigest()});branches.append(br)
    pred=base if arm=='A0' else DSR(base,branches,arm,seed).to('cuda')
    if arm!='A0':pred.set_store(stores['valid'])
    optimizer=torch.optim.Adam([{'params':model.parameters(),'lr':p.b.NCFG[ds]['gnnlr']},{'params':pred.parameters(),'lr':p.b.NCFG[ds]['prelr']}])
    return model,pred,optimizer,data,tr,scope,a,initial,baseparams,hashes

@torch.no_grad()
def evaluate(model,pred,data,a):
    model.eval();pred.eval()
    return p.evaluate(model,pred,data,a)

def batch(tasks,stage,workers=6):
    old=(b.v.OUT,b.v.ART,b.v.__file__)
    b.v.OUT=OUT;b.v.ART=ART;b.v.__file__=__file__
    try:b.v.batch(tasks,stage,workers)
    finally:b.v.OUT,b.v.ART,b.v.__file__=old

def prepare(phase,ds,seeds):
    if not (phase in ('SCREEN','CHECK0','CHECK1') and ds in ('cora','pubmed')):
        b.OUT=OUT;b.ART=ART;b.OLD_OUT=ROOT/'HYPERGRAPH_RESEARCH/DA_NBR_V30A';b.inputs=inputs;b.cp=common;b.fp=pbd_folder;b.job=job;b.integrity=integrity
        p.OUT=OUT;p.ART=ART;p.inputs=inputs
        b.prepare(phase,ds,seeds)
    # SCREEN's PBD feature cache is historical V30B and is read-only.
    if phase in ('SCREEN','CHECK0','CHECK1') and ds in ('cora','pubmed'):
        b.verify_ready(common(phase,ds));b.verify_ready(pbd_folder(phase,ds))
    if phase in ('CHECK0','CHECK1') and (ctx_folder(phase,ds)/'READY.json').is_file():
        route={'train':{'cache_hash':sha(ctx_folder(phase,ds)/'train_context_raw.npz')},'valid':{'cache_hash':sha(ctx_folder(phase,ds)/'valid_context_raw.npz')}}
    else:route=masked_context(phase,ds,seeds)
    print('DSR_CONTEXT_READY',phase,ds,route['train']['cache_hash'],route['valid']['cache_hash'],flush=True)

def audit_router_context():
    from paths import adjacency,has
    records={}
    for ds in ('cora','pubmed'):
        a=inputs('SCREEN',ds);n=len(a['x']);ptr,mem=adjacency(n,a['train']);deg=np.diff(ptr);rows={}
        for split in ('train','valid'):
            cp=common('SCREEN',ds);cf=ctx_folder('SCREEN',ds)
            with np.load(cp/f'{split}_features.npz') as z:cache_keys=z['keys']
            with np.load(cf/f'{split}_context_raw.npz') as z:
                keys=z['keys'];context=z['context'];du=z['degree_u'];dv=z['degree_v'];token=z['token_count'];support=z['support'];p3=z['P3'];p4=z['P4']
            assert np.array_equal(keys,cache_keys) and context.shape==(len(keys),6)
            u=keys//n;v=keys%n;present=target_present(keys,a['train'],n)
            sample=np.arange(min(128,len(keys)));ref=np.fromiter((has(ptr,mem,int(u[i]),int(v[i])) for i in sample),dtype=bool,count=len(sample))
            assert np.array_equal(present[sample],ref)
            assert np.array_equal(du,deg[u]-present) and np.array_equal(dv,deg[v]-present)
            expected=np.c_[np.log1p(token),np.log1p(support),np.log1p(p3),np.log1p(p4),np.log1p(du+dv),np.log1p(np.abs(du-dv))]
            assert np.array_equal(context,expected) and np.isfinite(context).all()
            rows[split]={'candidate_count':len(keys),'target_edge_present_before_mask_count':int(present.sum()),
              'target_edge_removed_from_endpoint_degrees':True,'symmetric_degree_coordinates_exact':True,
              'cache_keys_equal':True,'raw_context_sha256':sha(cf/f'{split}_context_raw.npz')}
        scaling={}
        with np.load(ctx_folder('SCREEN',ds)/'train_context_raw.npz') as z:raw=z['context'];freq=z['frequency']
        for j,seed in enumerate((0,1,2)):
            w=freq[:,j].astype(np.float64);mu=(raw*w[:,None]).sum(0)/w.sum();sd=np.sqrt(((raw-mu)**2*w[:,None]).sum(0)/w.sum()).clip(1e-6);saved=p.read(ctx_folder('SCREEN',ds)/f'norm_seed{seed}.json')
            assert np.allclose(mu,saved['mean'],rtol=0,atol=1e-12) and np.allclose(sd,saved['std'],rtol=0,atol=1e-12)
            scaling[str(seed)]={'fit_occurrences':float(w.sum()),'mean_matches_recomputed':True,'std_matches_recomputed':True}
        records[ds]={'splits':rows,'train_only_scaling':scaling,'allowed_input_keys':list(a),'test_input_requested':False}
    audit={'state':'PASS_BEFORE_MODEL_TRAINING','candidate_masking':'PASS','endpoint_symmetry':'PASS','validation_feature_labels_used':False,
      'test_graph_or_labels_loaded':False,'only_explicit_inputs_loaded':['x','train','valid_pos','valid_neg'],
      'router_architecture_parameters':83,'initial_weights':[1/3,1/3,1/3],'datasets':records}
    write('03_ROUTER_SANITY.json',audit)
    return audit

def train(phase,ds,seed,arm):
    integrity();target=job(phase,ds,seed,arm);target.mkdir(parents=True,exist_ok=True)
    expected=0 if arm=='A0' else 75 if arm in ('A1','A2','A3') else 308
    if (target/'result.json').exists():
        row=p.read(target/'result.json');source_ok=row['source_sha256']==sha(Path(__file__)) or row['source_sha256'] in COMPATIBLE_RUNNERS
        assert source_ok and row['state']=='COMPLETE' and row['test_opened'] is False
        assert (row['phase'],row['dataset'],row['seed'],row['arm'],row['epochs'],row['added_parameters'])==(phase,ds,seed,arm,5,expected)
        assert sha(target/'final.pt')==row['checkpoint_sha256'] and sha(target/'validation_scores.npz')==row['scores_sha256']
        return
    torch.set_num_threads(2);stores={sp:Store(phase,ds,sp,seed) for sp in ('train','valid')}
    model,pred,opt,data,tr,scope,a,initial,baseparams,shashes=make(phase,ds,seed,arm,stores)
    added=sum(q.numel() for obj in (model,pred) for q in obj.parameters())-baseparams
    assert added==expected,(arm,added,expected)
    model.eval();pred.eval();init_alpha=None;swap_error=0.;zero_error=0.
    if arm!='A0':
        with torch.no_grad():
            e=torch.as_tensor(a['valid_pos'][:64],dtype=torch.long,device='cuda').T
            if arm in ROUTED:
                init_alpha=pred.alpha(e.T);assert torch.allclose(init_alpha,torch.full_like(init_alpha,1/3),atol=1e-7,rtol=0)
                assert torch.allclose(init_alpha.sum(1),torch.ones(len(init_alpha),device='cuda'),atol=1e-7,rtol=0)
                swap_error=float((pred.alpha(e.T)-pred.alpha(e.flip(0).T)).abs().max());assert swap_error==0
            h=model(data.x,data.adj_t)
            zero_error=float((pred.base(h,data.adj_t,e)-pred(h,data.adj_t,e)).abs().max());assert zero_error==0
            for ex in pred.branches:assert torch.equal(ex(e.T),ex(e.flip(0).T))
    # Evaluate sanity forwards without consuming the paired training RNG stream.
    del model,pred,opt;gc.collect();model,pred,opt,data,tr,scope,a,initial2,_,shashes2=make(phase,ds,seed,arm,stores);assert initial==initial2 and shashes==shashes2
    if arm!='A0':pred.set_store(stores['train'])
    schedule=np.load(common(phase,ds)/f'negatives_seed{seed}.npy',mmap_mode='r');sampler=scope['negative_sampling'];iterator=scope['PermIterator'];ctx={};trace=[];history=[]
    def checked_neg(*args,**kw):
        z=sampler(*args,**kw);arr=z.T.cpu().numpy();assert np.array_equal(arr,schedule[ctx['epoch']-1]);ctx['negative_hash']=p.ah(arr);return z
    def checked_iter(*args,**kw):
        z=iterator(*args,**kw);ctx['perm_hash']=p.ah(z.idx.cpu().numpy());return z
    scope['negative_sampling']=checked_neg;scope['PermIterator']=checked_iter
    torch.cuda.reset_peak_memory_stats();start=time.perf_counter()
    for epoch in range(1,6):
        ctx['epoch']=epoch
        loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,p.b.NCFG[ds]['batch'],True,[],None);assert np.isfinite(loss)
        trace.append({'epoch':epoch,'negative_hash':ctx['negative_hash'],'permutation_hash':ctx['perm_hash'],'cpu_rng_hash':p.ah(torch.get_rng_state().numpy()),'cuda_rng_hash':p.ah(torch.cuda.get_rng_state().cpu().numpy())})
        history.append({'epoch':epoch,'loss':float(loss),'elapsed_seconds':time.perf_counter()-start})
        p.write(target/'progress.json',{'state':'RUNNING','epoch':epoch,'phase':phase,'dataset':ds,'seed':seed,'arm':arm,'test_opened':False})
        print('TRAIN',phase,ds,seed,arm,epoch,float(loss),flush=True)
    if arm!='A0':pred.set_store(stores['valid'])
    metrics,ps,ns=evaluate(model,pred,data,a)
    np.savez_compressed(target/'validation_scores.npz',positive=ps,negative=ns)
    route_alpha=None
    if arm in ROUTED:
        pred.set_store(stores['valid']);keys=stores['valid'].keys;buf=[]
        for i in range(0,len(keys),4096):
            pairs=torch.stack((keys[i:i+4096]//len(a['x']),keys[i:i+4096]%len(a['x'])),1)
            buf.append(pred.alpha(pairs).detach().cpu().numpy())
        route_alpha=np.concatenate(buf);np.savez_compressed(target/'router_alpha_unique.npz',keys=keys.cpu().numpy(),alpha=route_alpha)
    torch.save({'model':model.state_dict(),'pred':pred.state_dict(),'epoch':5,'arm':arm},target/'final.pt')
    grad={}
    for i,br in enumerate(getattr(pred,'branches',[])):
        grad[str(i)]={nm:None if q.grad is None else int(torch.count_nonzero(q.grad)) for nm,q in br.named_parameters()}
    capacity_grad={nm:{'grad_is_none':q.grad is None,'nonzero_elements':None if q.grad is None else int(torch.count_nonzero(q.grad))}
      for nm,q in pred.named_parameters() if 'capacity_pad' in nm}
    assert all(v['grad_is_none'] for v in capacity_grad.values())
    with torch.no_grad():
        e=torch.as_tensor(a['valid_pos'][:128],dtype=torch.long,device='cuda').T
        if arm!='A0':
            pred.set_store(stores['valid']);h=model(data.x,data.adj_t);sw=float((pred(h,data.adj_t,e)-pred(h,data.adj_t,e.flip(0))).abs().max());assert sw<=5e-6
        else:sw=0.
    row={'state':'COMPLETE','phase':phase,'dataset':ds,'seed':seed,'arm':arm,'epochs':5,'validation':metrics,'trace':trace,'loss_history':history,
      'base_initial_state_sha256':initial,'expert_slot_sha256':shashes,'added_parameters':added,'zero_initialization_error':zero_error,
      'initial_router_alpha_error_from_uniform':float(np.max(np.abs(init_alpha.cpu().numpy()-1/3))) if init_alpha is not None else None,
      'router_sum_error':float((init_alpha.sum(1)-1).abs().max().item()) if init_alpha is not None else None,
      'endpoint_swap_router_error':swap_error,'final_endpoint_swap_score_error':sw,'last_gradient_nonzero_elements':grad,
      'unreadable_capacity_pad_gradient_audit':capacity_grad,
      'wall_seconds':time.perf_counter()-start,'peak_gpu_mb':torch.cuda.max_memory_allocated()/2**20,'source_sha256':sha(Path(__file__)),
      'checkpoint_sha256':sha(target/'final.pt'),'scores_sha256':sha(target/'validation_scores.npz'),'input_hashes':{k:p.ah(vv) for k,vv in a.items()},
      'test_opened':False}
    p.write(target/'result.json',row);print('COMPLETE',phase,ds,seed,arm,metrics,flush=True)

def stat(x):
    z=np.asarray(x,dtype=np.float64);return {'mean':float(z.mean()),'std':float(z.std(ddof=1)) if len(z)>1 else 0.,'wins':int((z>0).sum()),'n':len(z),'per_seed':z.tolist()}
def summarize(phase,datasets,seeds,arms):
    out={'state':'COMPLETE','phase':phase,'seeds':list(seeds),'datasets':{},'test_opened':False}
    for ds in datasets:
        dataset_arms=arms[ds] if isinstance(arms,dict) else arms
        rows=[{'seed':sd,'arms':{ar:p.read(job(phase,ds,sd,ar)/'result.json') for ar in dataset_arms}} for sd in seeds]
        for row in rows:
            r0=row['arms'][dataset_arms[0]]
            for ar,r in row['arms'].items():assert r['trace']==r0['trace'] and r['base_initial_state_sha256']==r0['base_initial_state_sha256'] and r['input_hashes']==r0['input_hashes']
            slot_hashes={}
            for ar,rr in row['arms'].items():
                for entry in rr['expert_slot_sha256']:
                    key=(entry['kind'],entry['slot']);prior=slot_hashes.setdefault(key,entry['sha256']);assert prior==entry['sha256'],'EXPERT_SLOT_INITIALIZATION_DRIFT'
        means={ar:{m:{'mean':float(np.mean([r['arms'][ar]['validation'][m] for r in rows])),'std':float(np.std([r['arms'][ar]['validation'][m] for r in rows],ddof=1)) if len(rows)>1 else 0.} for m in METRICS} for ar in dataset_arms}
        contrasts={ar:{m:stat([(r['arms']['A6']['validation'][m]-r['arms'][ar]['validation'][m]) if m!='ce' else (r['arms'][ar]['validation'][m]-r['arms']['A6']['validation'][m]) for r in rows]) for m in METRICS} for ar in dataset_arms if ar!='A6'}
        out['datasets'][ds]={'seed_results':rows,'metrics':means,'A6_minus_control':contrasts,'ce_contrast_sign':'control CE minus A6 CE; positive favors A6'}
    return out

def favorable(phase,ds,c):
    d=phase['datasets'][ds]['A6_minus_control'][c]['mrr'];return d['mean']>0 and d['wins']>=(d['n']*2+2)//3

def router_diagnostics(phase,datasets,seeds):
    allout={}
    for ds in datasets:
        vals=[]
        for seed in seeds:
            a=inputs(phase,ds);cnfolder=ctx_folder(phase,ds)
            with np.load(common(phase,ds)/'valid_features.npz') as z:keys=z['keys'];graph=z['graph']
            with np.load(cnfolder/'valid_context_raw.npz') as z:raw=z['context'];donor=z['donor'];changed=z['changed'];tc=z['token_count'] if 'token_count' in z else None
            if tc is None:
                with np.load(common(phase,ds)/'valid_features.npz') as z:tc=np.diff(z['offsets'])
            with np.load(cnfolder/'valid_context_raw.npz') as z:P3=z['P3'];P4=z['P4'];cn=z['cn'];support=z['support']
            n=len(a['x']);pairs=np.sort(np.vstack((a['valid_pos'],a['valid_neg'].reshape(-1,2))),axis=1);ix=np.searchsorted(keys,pairs[:,0]*n+pairs[:,1]);assert np.array_equal(keys[ix],pairs[:,0]*n+pairs[:,1])
            for arm in ('A6','A7','A8','A9','A10'):
                f=job(phase,ds,seed,arm)
                with np.load(f/'router_alpha_unique.npz') as z:alpha=z['alpha'][ix]
                vals.append({'seed':seed,'arm':arm,'alpha':alpha,'token':tc[ix],'p3':P3[ix],'cn':cn[ix],
                 'labels':np.r_[np.ones(len(a['valid_pos']),bool),np.zeros(len(a['valid_neg'].reshape(-1,2)),bool)],'changed':changed[ix],'candidate_indices':ix})
        arms={}
        for arm in ('A6','A7','A8','A9','A10'):
            rec=[r for r in vals if r['arm']==arm];alpha=np.concatenate([r['alpha'] for r in rec]);tok=np.concatenate([r['token'] for r in rec]);p3=np.concatenate([r['p3'] for r in rec]);cn=np.concatenate([r['cn'] for r in rec]);lab=np.concatenate([r['labels'] for r in rec])
            def summ(mask):
                x=alpha[mask];return {'n':len(x),'mean':x.mean(0).tolist(),'std':x.std(0).tolist(),'q05_q50_q95':np.quantile(x,[.05,.5,.95],axis=0).tolist() if len(x) else None}
            subsets={'all':summ(np.ones(len(alpha),bool)),'R_token_count_zero':summ(tok==0),'R_token_count_positive':summ(tok>0),
              'P3_zero':summ(p3==0),'P3_positive':summ(p3>0),'projected_CN_low':summ(cn<=np.median(cn)),
              'projected_CN_high':summ(cn>np.median(cn)),'positive_candidates_retrospective':summ(lab),'negative_candidates_retrospective':summ(~lab)}
            share=(alpha>.95).mean(0);collapse=bool(np.any(share>.95))
            arms[arm]={'subgroups':subsets,'expert_fraction_alpha_gt_095':share.tolist(),'router_collapse':collapse,
              'context_change_fraction':float(np.concatenate([r['changed'] for r in rec]).mean()) if arm=='A9' else 0.0}
        context_ready=p.read(cnfolder/'READY.json')
        arms['A9']['context_change_train_scheduled_occurrence_fraction_by_seed']=context_ready['train_occurrence_change_by_seed']
        allout[ds]=arms
    return allout

def main_supervise():
    ART.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
    manifest,rows=source_records()
    cite_manifest=p.read(OUT/'sealed_inputs/citeseer_manifest.json')
    assert cite_manifest['state']=='PASS' and cite_manifest['test_opened'] is False
    assert cite_manifest['fields_restored']==['x','train','valid_pos','valid_neg']
    assert cite_manifest['filtered_file_sha256']==sha(OUT/'sealed_inputs/citeseer.npz')
    write('LOCAL_SOURCE_MANIFEST.json',{'logical_workspace':'DCDLP-main','local_git_commit':manifest['git_commit'],'source_sha256':manifest['source_sha256'],'workspace_info':'Unavailable; previously authorized path/hash verification'})
    write('SOURCE_AUDIT.json',{'state':'PASS','method':'LOCAL_GIT_AND_REMOTE_PATH','remote_path':str(ROOT),'local_git_commit':manifest['git_commit'],'remote_git':'Runtime deployment has no .git; source SHA256 exact-match used','source_hashes':rows,'frozen_R_HSPE':'PASS','citeseer_filtered_input':cite_manifest,'test_opened':False})
    write('RUNNER_COMPATIBILITY.json',{'current_runner_sha256':sha(Path(__file__)),'accepted_prior_runner_sha256':COMPATIBLE_RUNNERS,
      'reuse_checks':['result state COMPLETE','phase/dataset/seed/arm/epoch and parameter count match','checkpoint SHA256 matches','validation-score SHA256 matches'],
      'reason':'Resume already completed V32 jobs after correcting only the retrospective validation-label vector length; no training or scoring code changed.'})
    sources={str(Path(__file__).relative_to(OUT)):sha(Path(__file__))}
    write('SOURCE_FREEZE.json',sources);write('PROTOCOL.json',PROTOCOL);md('00_PROTOCOL.md','# DSR V32 predeclared protocol\n\n'+json.dumps(PROTOCOL,indent=2))
    write('01_SOURCE_AUDIT.json',p.read(ART/'SOURCE_AUDIT.json'))
    md('01_SOURCE_AUDIT.md','# Source audit\n\nWorkspace DCDLP-main verified against local Git identity, server path and V30B frozen source manifest. R-HSPE frozen sources matched and were not modified. PBD was selected before V32 from completed V30B paired evidence. V30A/V30B/V30C/V31, V17.4, PAPER-SPRINT and the frozen R definition were read only. Test remains sealed.')
    write('02_PARAMETER_AUDIT.json',{'state':'PREDECLARED','added_parameters':{'A0':0,'A1':75,'A2':75,'A3':75,**{a:308 for a in ROUTED}},'breakdown':{'A4':{'experts':225,'unreadable_trainable_pad':83},'A5':{'experts':225,'global_logits':3,'unreadable_trainable_pad':80},'A6-A10':{'experts':225,'router':83}},'matched':'A4-A10 exactly308; independently parameterized duplicate expert slots','initialization':'Matched R/G/P primary slots common across relevant arms; duplicate extras use independent slot seeds'})
    write('RUN_STATUS.json',{'state':'RUNNING','stage':'PHASE_A_FEATURES','test_opened':False})
    for ds in ('cora','pubmed'):
        prepare('SCREEN',ds,[0,1,2])
        ready=p.read(ctx_folder('SCREEN',ds)/'READY.json');
        assert ready['state']=='PASS'
    router_audit=audit_router_context()
    # Routing sanity and duplicate runs are run before the main screen.
    sanity=[]
    d='pubmed';seed=0
    prepare('CHECK0',d,[0]);prepare('CHECK1',d,[0])
    for arm in ('A6','A7','A9'):
        batch([('train',phase,d,seed,arm) for phase in ('CHECK0','CHECK1')],'DETERMINISM_PREFLIGHT',workers=2)
        a0=p.read(job('CHECK0',d,seed,arm)/'result.json');a1=p.read(job('CHECK1',d,seed,arm)/'result.json')
        same={'arm':arm,'checkpoint_hash_equal':a0['checkpoint_sha256']==a1['checkpoint_sha256'],'validation_score_hash_equal':a0['scores_sha256']==a1['scores_sha256'],'trace_equal':a0['trace']==a1['trace']}
        assert all(same[k] for k in ('checkpoint_hash_equal','validation_score_hash_equal','trace_equal')),'EXACT_DETERMINISM_FAILURE'
        sanity.append(same)
    write('04_DETERMINISM.json',{'state':'PASS','runs':sanity,'hash_rule':'exact checkpoint, validation-score vector, training trace hashes'})
    row=p.read(job('CHECK0','pubmed',0,'A6')/'result.json')
    router_audit['initial_model']={'alpha_uniform_max_error':row['initial_router_alpha_error_from_uniform'],'alpha_sum_max_error':row['router_sum_error'],
      'endpoint_swap_router_max_error':row['endpoint_swap_router_error'],'zero_initialized_full_score_max_error':row['zero_initialization_error']}
    assert all(router_audit['initial_model'][k]==0 for k in router_audit['initial_model'])
    router_audit['state']='PASS';write('03_ROUTER_SANITY.json',router_audit)
    batch([('train','SCREEN',ds,seed,arm) for seed in (0,1,2) for ds in ('cora','pubmed') for arm in ARMS],'PHASE_A',workers=6)
    primary=summarize('SCREEN',('cora','pubmed'),(0,1,2),ARMS);write('05_PHASE_A_RESULTS.json',primary)
    gate={ds:[c for c in ('A7','A4') if favorable(primary,ds,c)] for ds in ('cora','pubmed')};write('PHASE_A_GATE.json',{'triggered':any(gate.values()),'nominated':gate,'rule':PROTOCOL['replication_gate']})
    diagnostics=router_diagnostics('SCREEN',('cora','pubmed'),(0,1,2));write('07_ROUTER_DIAGNOSTICS.json',diagnostics)
    rep=transfer=inner=None
    if any(gate.values()):
        singles={ds:max(('A1','A2','A3'),key=lambda ar:primary['datasets'][ds]['metrics'][ar]['mrr']['mean']) for ds in ('cora','pubmed')}
        arms_by_ds={ds:tuple(dict.fromkeys(('A4','A5','A6','A7','A9',singles[ds]))) for ds in ('cora','pubmed')}
        for ds in ('cora','pubmed'):prepare('REPLICATION',ds,[3,4,5,6,7])
        batch([('train','REPLICATION',ds,seed,arm) for ds in ('cora','pubmed') for seed in range(3,8) for arm in arms_by_ds[ds]],'PHASE_B',workers=6)
        rep=summarize('REPLICATION',('cora','pubmed'),range(3,8),arms_by_ds);write('08_PHASE_B_RESULTS.json',rep)
        write('REPLICATION_SINGLE_EXPERT_SELECTION.json',{'phase_A_validation_choice':singles,'note':'Selected from phase-A validation mean as specified strongest single; independent new seeds evaluate it.'})
        # Citeseer is prepared only if all four allowed members have been restored.
        cite=OUT/'sealed_inputs/citeseer.npz'
        if cite.is_file():
            prepare('TRANSFER','citeseer',[0,1,2]);transfer_arms=('A0','A1','A2','A4','A6','A7')
            batch([('train','TRANSFER','citeseer',seed,arm) for seed in (0,1,2) for arm in transfer_arms],'CITESEER_TRANSFER',workers=6)
            transfer=summarize('TRANSFER',('citeseer',),(0,1,2),transfer_arms);write('09_CITESEER_TRANSFER.json',transfer)
        else:write('09_CITESEER_TRANSFER.json',{'state':'NOT_RUN','reason':'Sealed Citeseer four-member x/train/valid input is not present in V32 workspace; no test data opened'})
        qualifies=[]
        for ds,cs in gate.items():
            for c in cs:
                if rep['datasets'][ds]['A6_minus_control'][c]['mrr']['mean']>0 and rep['datasets'][ds]['A6_minus_control'][c]['mrr']['wins']>=3:qualifies.append((ds,c))
        if qualifies:
            qualifies=qualifies[:1]
            create_inner(qualifies);qualds=tuple(dict.fromkeys(ds for ds,c in qualifies));
            for ds in qualds:prepare('INNER',ds,[0,1,2])
            batch([('train','INNER',ds,seed,arm) for ds in qualds for seed in (0,1,2) for arm in ('A4','A6','A7','A9')],'INNER_VALIDATION',workers=6)
            inner=summarize('INNER',qualds,(0,1,2),('A4','A6','A7','A9'));write('10_INNER_VALIDATION.json',inner)
        else:write('10_INNER_VALIDATION.json',{'state':'NOT_RUN','reason':'Independent seeds did not meet the same nominated contrast replication criterion'})
    else:
        write('08_PHASE_B_RESULTS.json',{'state':'NOT_RUN','reason':'Phase A gate failed'})
        write('09_CITESEER_TRANSFER.json',{'state':'NOT_RUN','reason':'Phase B was not triggered'})
        write('10_INNER_VALIDATION.json',{'state':'NOT_RUN','reason':'Independent replication was not triggered'})
    finalize(primary,rep,transfer,inner,gate,diagnostics)

def create_inner(qualifies):
    from paths import adjacency
    OUT.joinpath('inner').mkdir(parents=True,exist_ok=True)
    audits={}
    for j,ds in enumerate(dict.fromkeys(ds for ds,c in qualifies)):
        a=inputs('SCREEN',ds);rng=np.random.RandomState(320032+j);order=rng.permutation(len(a['train']));nval=max(1,round(.1*len(order)))
        pos=a['train'][order[:nval]];tr=a['train'][order[nval:]];n=len(a['x']);known={tuple(sorted(map(int,e))) for e in a['train']};neg=[]
        for u,v in pos:
            used=set();row=[]
            while len(row)<20:
                w=int(rng.randint(n));e=tuple(sorted((int(u),w)))
                if u==w or e in known or e in used:continue
                used.add(e);row.append(e)
            neg.append(row)
        data={'x':a['x'],'train':tr,'valid_pos':pos,'valid_neg':np.asarray(neg,np.int64)};np.savez_compressed(OUT/'inner'/f'{ds}.npz',**data)
        audits[ds]={'source':'original train positives only','train_size':len(tr),'inner_valid_size':len(pos),'negative_filter':'original train edges only','hashes':{k:p.ah(v) for k,v in data.items()},'test_opened':False}
    write('INNER_SPLIT_AUDIT.json',{'state':'PASS','split_seed':320032,'datasets':audits})

def finalize(primary,rep,transfer,inner,gate,diag):
    integrity();replicated=[]
    if rep:
        for ds,cs in gate.items():
            for c in cs:
                e=rep['datasets'][ds]['A6_minus_control'][c]['mrr']
                if e['mean']>0 and e['wins']>=3:replicated.append((ds,c))
    exploratory=any(gate.values());dyn='REPLICATED' if replicated else 'EXPLORATORY' if exploratory else 'NONE'
    multi='REPLICATED' if any(ds in {q[0] for q in replicated} and 'A7' in [c for c in gate[ds]] for ds in gate) else 'EXPLORATORY' if any('A7' in cs for cs in gate.values()) else 'NONE'
    beats='YES' if any(d['A6_minus_control']['A7']['mrr']['mean']>0 and d['A6_minus_control']['A7']['mrr']['wins']>=2 for d in primary['datasets'].values()) else 'NO'
    correspondence='SUPPORTED' if any(d['A6_minus_control']['A9']['mrr']['mean']>0 and d['A6_minus_control']['A9']['mrr']['wins']>=2 for d in primary['datasets'].values()) else 'UNRESOLVED' if exploratory else 'UNSUPPORTED'
    collapse={ds:any(d['A6']['router_collapse'] for a,d in rows.items() if a=='A6') for ds,rows in diag.items()}
    transfer_status='NOT_RUN'
    transfer_effects=None
    if transfer:
        td=transfer['datasets']['citeseer'];delta=td['A6_minus_control']['A0']['mrr']['mean'];rdelta=td['A6_minus_control']['A1']['mrr']['mean']
        transfer_status='IMPROVED' if delta>0 else 'WORSE' if delta<0 else 'SAME'
        transfer_effects={'A6_DSR_minus_NCNC_mrr':td['A6_minus_control']['A0']['mrr'],
          'A6_DSR_minus_R_only_mrr':rdelta,'A1_R_only_minus_NCNC_mrr':td['A6_minus_control']['A0']['mrr']['mean']-rdelta,
          'A1_R_only_minus_NCNC_per_seed':[row['arms']['A1']['validation']['mrr']-row['arms']['A0']['validation']['mrr'] for row in td['seed_results']],
          'A6_DSR_minus_NCNC_per_seed':[row['arms']['A6']['validation']['mrr']-row['arms']['A0']['validation']['mrr'] for row in td['seed_results']]}
    records=[r for phase in (primary,rep,transfer,inner) if phase for d in phase['datasets'].values() for row in d['seed_results'] for r in row['arms'].values()]
    write('02_PARAMETER_AUDIT.json',{'state':'PASS','added_parameters':{'A0':0,'A1':75,'A2':75,'A3':75,**{a:308 for a in ROUTED}},'verified_jobs':len(records),
      'observed_added_parameter_values':sorted(set(r['added_parameters'] for r in records)),'capacity_pad_gradients':{r['phase']+'/'+r['dataset']+'/'+str(r['seed'])+'/'+r['arm']:r['unreadable_capacity_pad_gradient_audit'] for r in records if r['unreadable_capacity_pad_gradient_audit']},
      'pads_are_unreadable':True,'limitation':'Nominal counts matched; global mixture uses3 candidate-independent logits. Pad parameters are trainable but disconnected and remain gradient-free as explicitly authorized; dynamic router and expert input rank differ functionally.'})
    # Paired contrasts already retain every requested metric; top-level decision is explicit.
    write('06_PHASE_A_CONTRASTS.json',{ds:d['A6_minus_control'] for ds,d in primary['datasets'].items()})
    decision={'DYNAMIC_ROUTING_GAIN':dyn,'MULTI_SOURCE_GAIN':multi,'BEATS_DUP_GRAPH':beats,'ROUTER_CORRESPONDENCE':correspondence,'ROUTER_COLLAPSE':collapse,
      'CITESEER_TRANSFER':transfer_status,'CITESEER_TRANSFER_EFFECTS':transfer_effects,'phase_A_nominated':gate,'replicated_contrasts':replicated,'test_opened':False,'innovation1_modified':False,'novelty_status':'NOT_AUDITED'}
    lines=['# DSR V32 decision','\n'.join(f'{k}: {v}' for k,v in decision.items()),
      'Novelty is not evaluated in this performance sprint. Mixture-of-experts and softmax gating are established methods. Positive performance would show a result relative to these controls, not a novelty proof.']
    md('11_DECISION.md','\n\n'.join(lines));md('FINAL_REPORT.md','\n\n'.join(['# DSR V32 final report','STATUS: EXECUTED\nTASK: DSR_V32\nWORKSPACE: DCDLP-main',
      'PARAMETER_MATCH: A4-A10 308 trainable parameters (with disconnected matched pads in A4/A5); A1-A3 75 each; A0 0',
      'DETERMINISM: '+p.read(ART/'04_DETERMINISM.json')['state'],
      'ROUTER_COLLAPSE: '+json.dumps(collapse),
      'CORA_A6_VS_A4: '+json.dumps(primary['datasets']['cora']['A6_minus_control']['A4']['mrr']),
      'CORA_A6_VS_A7: '+json.dumps(primary['datasets']['cora']['A6_minus_control']['A7']['mrr']),
      'PUBMED_A6_VS_A4: '+json.dumps(primary['datasets']['pubmed']['A6_minus_control']['A4']['mrr']),
      'PUBMED_A6_VS_A7: '+json.dumps(primary['datasets']['pubmed']['A6_minus_control']['A7']['mrr']),
      'NEW_SEED_REPLICATION: '+json.dumps(replicated),'INNER_VALIDATION: '+('COMPLETE' if inner else 'NOT_TRIGGERED'),
      'CITESEER_TRANSFER: '+transfer_status,'DYNAMIC_ROUTING_GAIN: '+dyn,'MULTI_SOURCE_GAIN: '+multi,
      'CITESEER_TRANSFER_EFFECTS: '+json.dumps(transfer_effects),
      'BEATS_DUP_GRAPH: '+beats,'ROUTER_CORRESPONDENCE: '+correspondence,'NOVELTY_STATUS: NOT_AUDITED',
      'TEST_OPENED: NO','INNOVATION_1_MODIFIED: NO','NEXT_EXPECTED_STEP: RESEARCH_REVIEW',
      '## Phase A','\n'.join(report_phase(primary)),
      '## Phase B','\n'.join(report_phase(rep)) if rep else 'Not triggered.',
      '## Citeseer','\n'.join(report_phase(transfer)) if transfer else 'Not triggered or sealed validation input unavailable.',
      '## Inner validation','\n'.join(report_phase(inner)) if inner else 'Not triggered.',
      '## Citeseer transfer interpretation','CITESEER_TRANSFER is DSR A6 versus NCNC A0. Per-seed A6−A0 and R-only A1−A0 MRR changes are listed above; this within-protocol comparison shows whether routing reduces the negative-transfer behavior. Historical absolute scores are not directly compared.',
      '## Router diagnostics','Full subset distributions and A9 correspondence rates are in 07_ROUTER_DIAGNOSTICS.json. Positive/negative groups are retrospective only; router inputs never use labels.',
      '## Interpretation','Small seed counts are screening/replication evidence on fixed validation populations. A candidate-conditioned router gain must be separated from the duplicate GRAPH router and shuffled-context control. Novelty was not audited in this sprint.']))
    integrity();write('FINAL_INTEGRITY.json',{'state':'PASS','all_training_finished':True,'test_opened':False,'innovation1_modified':False,'historical_results_modified':False})
    write('RUN_STATUS.json',{'state':'COMPLETE','finished_at':time.time(),'decision':decision,'test_opened':False})

def report_phase(phase):
    if not phase:return ['Not run.']
    lines=['| Dataset | Arm | CE | MRR | Hits@10 | Hits@20 | AUC |','|---|---|---:|---:|---:|---:|---:|']
    for ds,d in phase['datasets'].items():
        for arm,mm in d['metrics'].items():lines.append('| '+ds+' | '+arm+' | '+' | '.join(f"{mm[m]['mean']:.8f} ± {mm[m]['std']:.8f}" for m in METRICS)+' |')
        lines+=['','ΔMRR is A6−control; ΔCE is control−A6 (positive favors A6).','', '| A6 − control | ΔMRR mean | wins | ΔCE mean | ΔAUC mean |','|---|---:|---:|---:|---:|']
        for c,e in d['A6_minus_control'].items():lines.append(f"| {c} | {e['mrr']['mean']:.8f} | {e['mrr']['wins']}/{e['mrr']['n']} | {e['ce']['mean']:.8f} | {e['auc']['mean']:.8f} |")
    return lines

if __name__=='__main__':
    try:
        install_paths()
        if sys.argv[1]=='supervise':main_supervise()
        elif sys.argv[1]=='prepare':prepare(sys.argv[2],sys.argv[3],[int(x) for x in sys.argv[4].split(',')])
        elif sys.argv[1]=='train':train(sys.argv[2],sys.argv[3],int(sys.argv[4]),sys.argv[5])
    except BaseException as exc:
        ART.mkdir(parents=True,exist_ok=True);write('RUN_STATUS.json',{'state':'EXECUTION_FAILED','error':repr(exc),'traceback':traceback.format_exc(),'test_opened':False});raise
