"""PAPER-SPRINT-01: sealed, finite NCNC x frozen R-HSPE x GRAPH factorial."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(key,'2')
os.environ.setdefault('NUMBA_NUM_THREADS','6')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
os.environ.setdefault('PYTHONDONTWRITEBYTECODE','1')
os.environ.setdefault('NUMBA_CACHE_DIR',os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'numba_cache'))
import sys, json, time, random, hashlib, importlib.util, gc, subprocess, signal, traceback, uuid, itertools
from pathlib import Path
from types import SimpleNamespace
OUT=Path(__file__).resolve().parents[1]; ROOT=OUT.parent; REPO=ROOT.parent
ART=REPO/'result/PAPER_SPRINT_01'
spec=importlib.util.spec_from_file_location('sprint_frozen174',ROOT/'R_HSPE_STRONG_BACKBONE_V17_4/scripts/strong174.py')
s=importlib.util.module_from_spec(spec);sys.modules[spec.name]=s;spec.loader.exec_module(s)
b,f,np,torch,nn=s.b,s.f,s.np,s.torch,s.nn
CANONICAL_INPUT=s.input_data
torch.use_deterministic_algorithms(True)
torch.backends.cudnn.benchmark=False
torch.backends.cuda.matmul.allow_tf32=False
sys.path.insert(0,str(ROOT/'HDP2_V27/scripts'));import hdp_kernel as kernel
from numba import njit,prange
from sklearn.metrics import roc_auc_score
from scipy.stats import t as student_t
EPOCHS=5; METRICS=('ce','mrr','hits10','hits20','auc'); CHILDREN=[]
LAYOUT={'B0':None,'B0_CAP':('Z','Z'),'B1':('R','Z'),'B2':('Z','G'),
        'B3':('R','G'),'D_RR':('R','R'),'D_GG':('G','G'),
        'S_R':('RS','G'),'S_G':('R','GS'),'S_RG':('RS','GS')}
ARMS=tuple(LAYOUT); MARGIN=2*1024**3
PROTOCOL={'id':'PAPER_SPRINT_01_NCNC_FINAL5_V1','backbone':'official NCNC jointly trained from scratch',
 'configs':b.NCFG,'epochs':5,'checkpoint':'fixed final5, evaluate validation once after final5',
 'screen_seeds':[0,1,2],'replication_seeds':[3,4,5,6,7],'inner_seeds':[8,9,10],
 'inner_split_seed':310016,'inner_fraction':.1,'citeseer_seeds':[0,1,2],
 'primary_metric':'MRR','promotion':'B3 mean paired MRR strictly above BOTH B1 and B2 on each of Cora and PubMed; no added wins/CE threshold',
 'preserve_lead':'positive mean paired MRR over both single branches on either dataset; preserve secondary CE signals separately',
 'test':'sealed; only x/train/valid_pos/valid_neg decompressed from canonical archive',
 'negative_sampler':'unchanged official PyG negative_sampling; no validation or test label filter; identical per-seed schedules',
 'backbone_mask':'unchanged official maskinput=True batch-positive removal',
 'auxiliary_mask':'frozen single-target removal for training positives; training-only raw stars for validation',
 'R':'frozen constructor, right-continuous train-active ECDF, Linear6-8 ReLU mean/max log1p(T/S) zero Linear18-1;75 parameters',
 'G':'exact V28 log1p(lambda_G),lambda_G/max(min(projected_degree_u,projected_degree_v),1); train-occurrence standardization',
 'G_adapter':'one zero-padded six-dimensional token; same75param encoder/head; repeated mean=max, zero count slots',
 'layout':LAYOUT,'matched_capacity':'all arms except pure B0 have two identical75param branch templates;150 added params',
 'duplicate_controls':'D_RR two frozen R branches; D_GG two GRAPH branches; independent paired slot initializations',
 'shuffle':'fixed candidate derangements within exact per-seed scheduled occurrence-multiplicity strata; R whole multiset+T+S moves together; G whole vector moves together; no labels',
 'decision':'SUPPORTED needs screening lead on both datasets, independent+inner positive mean and strict-majority paired MRR gains over both singles, both duplicates and each effective R/G shuffle; NO_SIGNAL screen => UNSUPPORTED; otherwise UNRESOLVED',
 'no_sweeps':True,'no_rescue_tuning':True,'test_opened':False}
PROTOCOL['numeric_backend']='deterministic algorithms=True, fixed CUBLAS workspace, TF32 off; validated before screening; architecture/optimizer unchanged'

def sha(p):
    hh=hashlib.sha256()
    with Path(p).open('rb') as fh:
        for buf in iter(lambda:fh.read(1<<20),b''):hh.update(buf)
    return hh.hexdigest()
def ah(x):return s.ah(np.asarray(x))
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.tmp-'+uuid.uuid4().hex)
    def safe(x):
        if isinstance(x,np.generic):return x.item()
        if isinstance(x,np.ndarray):return x.tolist()
        if isinstance(x,Path):return str(x)
        raise TypeError(type(x).__name__)
    tmp.write_text(json.dumps(x,indent=2,allow_nan=False,default=safe)+'\n',encoding='utf8');os.replace(tmp,p)
def md(name,text):
    p=ART/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text+'\n',encoding='utf8')
def storage():
    st=os.statvfs(REPO);available=st.f_bavail*st.f_frsize
    assert available>MARGIN,'DISK_MARGIN_STOP '+str(available)
    return available
def phasepath(phase,ds):return OUT/'data'/('SCREEN' if phase=='TRANSFER' or phase.startswith('CHECK') else phase)/ds
def job(phase,ds,seed,arm):return OUT/'training'/phase/ds/f'seed_{seed}'/arm
def inputs(phase,ds):
    assert ds in ('cora','pubmed','citeseer')
    if phase=='INNER':
        with np.load(OUT/'inner'/f'{ds}.npz') as z:return {k:z[k] for k in ('x','train','valid_pos','valid_neg')}
    if ds=='citeseer':
        # The historical deployment's Citeseer archive was cleaned after backup.
        # Use a new sealed four-member copy restored into this sprint only.
        with np.load(OUT/'sealed_inputs/citeseer.npz') as z:return {k:z[k] for k in ('x','train','valid_pos','valid_neg')}
    return CANONICAL_INPUT(ds,False)

def historical_hashes():
    folders=[ROOT/'R_HSPE_FINAL_FROZEN',ROOT/'R_HSPE_FROZEN',ROOT/'PAPER_PREP/INNOVATION_1_R_HSPE',
             REPO/'result/innovation2/TOPOLOGY_V28',REPO/'result/innovation2/HDP_ZERO_V29']
    return {str(p.relative_to(REPO)):sha(p) for folder in folders for p in folder.rglob('*') if p.is_file()}
def check_identity():
    manifest=read(ART/'LOCAL_SOURCE_MANIFEST.json');rows=[]
    assert manifest['logical_workspace']=='DCDLP-main' and Path(manifest['local_project'].replace('\\','/')).name=='DCDLP-main'
    assert REPO.resolve()==Path('/home/ubuntu/lchr_v2') and (REPO/'src').is_dir()
    if (REPO/'pyproject.toml').exists():assert 'name = "dcdlp"' in (REPO/'pyproject.toml').read_text()
    for path,expected in manifest['source_sha256'].items():
        actual=sha(REPO/path) if (REPO/path).is_file() else None
        rows.append({'path':path,'local_sha256':expected,'remote_sha256':actual,'match':actual==expected,
            'difference_class':'DEPLOYMENT_METADATA_OMITTED' if path=='pyproject.toml' and actual is None else None})
    assert all(x['match'] or x['difference_class']=='DEPLOYMENT_METADATA_OMITTED' for x in rows),'SOURCE_DIFFERENCE_STOP: existing files must not be overwritten'
    s.assert_frozen()
    result={'state':'PASS','workspace':'DCDLP-main','verification_method':'LOCAL_GIT_AND_REMOTE_PATH',
     'local_git_commit':manifest['local_git_commit'],'local_git_root':manifest['local_git_root'],
     'local_remote':manifest['local_git_remote'],'remote_path':str(REPO),'remote_git_commit':None,
     'difference':'Server is a runtime deployment without .git or pyproject.toml metadata; a remote commit cannot be asserted. Local Python project identity, server src/dcdlp and all scoped executable/protocol hashes establish identity. Metadata omissions are recorded, not filled or overwritten.',
     'sources':rows,'frozen_runtime_check':'PASS','test_opened':False}
    write(ART/'WORKSPACE_AUDIT.json',result);return result

def construct_theory():
    stage0=f.m.p.v16.stage0
    graphs=[[(0,2),(2,1),(1,3),(3,0)],[(0,2),(2,1),(1,3),(3,0),(2,3)]]
    records=[]
    for edges in graphs:
        train=np.asarray(edges,np.int64);struct=stage0.build_structure(stage0.build_adjacency(4,train))
        sizes=struct['degree']+1;dist=np.sort(sizes[sizes>1]);saved=f.G
        f.G={'struct':struct,'pairs':np.asarray([[0,1]],np.int64),'targets':set(),'dist':dist}
        try:_,raw,rank,support=f.feature_piece((0,1))[0]
        finally:f.G=saved
        co=struct['co'].toarray();projection=(co>0);np.fill_diagonal(projection,False)
        degree=projection.sum(1);common=int(np.sum(projection[0]&projection[1]))
        graph_feature=[float(np.log1p(common)),float(common/max(min(degree[0],degree[1]),1))]
        records.append({'root_graph_edges':edges,'raw_star_sizes':sizes.tolist(),'unweighted_two_section':projection.astype(int).tolist(),
                        'weighted_incidence_Gram':co.tolist(),'candidate':[0,1],'target_is_absent':True,
                        'R_tokens_rank':rank.tolist(),'T':len(rank),'S':support,'GRAPH':graph_feature})
    assert records[0]['unweighted_two_section']==records[1]['unweighted_two_section']
    assert records[0]['GRAPH']==records[1]['GRAPH'] and records[0]['T']!=records[1]['T']
    proof={'state':'PASS','THEORETICAL_DISTINCTION_PROVED':'YES','scope':'exact unweighted raw-star two-section and hence the V28 GRAPH summary',
      'records':records,'distinguishing_frozen_coordinate':'log1p(T); selecting its residual head coordinate separates the graphs',
      'restriction':'This pair does not prove distinction from the weighted incidence Gram: it differs. R is deterministic in the original train graph and adds no information beyond that full source graph. Nonrecoverability from a projection does not establish conditional performance or novelty.'}
    write(ART/'THEORY_COUNTEREXAMPLE.json',proof)
    md('REPRESENTATION_THEORY_AUDIT.md',
      '# Representation theory audit\n\nTHEORETICAL_DISTINCTION_PROVED: YES, limited to the exact unweighted two-section.\n\n'
      'For V={u,v,a,b}, G1 has edges ua,av,vb,bu (C4); G2 adds ab (K4 minus uv). '
      'The candidate uv is absent in BOTH training graphs, so no target-status confound occurs. '
      'Their raw-star hypergraphs have exactly the same complete unweighted two-section K4, hence the same entire projected adjacency and the same GRAPH vector [log(3),2/3]. '
      'The frozen constructor gives T=8 versus T=18 and S=2 in each. G1 size ranks are all1; G2 has size3 ranks1/2 and size4 ranks1. '
      'Therefore no function of that unweighted projected adjacency alone recovers the frozen R representation. A head selecting log1p(T) separates them. '
      'The executable construction uses the unmodified frozen token routine; matrices and all tokens are in THEORY_COUNTEREXAMPLE.json.\n\n'
      'The weighted Gram matrices differ, so this is NOT a proof against a weighted projection. '
      'Furthermore H_raw(G)={closed train neighborhoods} is deterministic in the ORIGINAL train adjacency. '
      'R is thus exactly recoverable from that original graph, candidate and the training ECDF recipe. NCNC already receives the original graph. '
      'A performance gain would establish a useful representation or inductive bias relative to tested models, not new external/native hypergraph information. '
      'This distinction is mathematical, independent of observed scores, and proves neither priority nor scientific novelty.')

@njit(parallel=True,cache=True)
def graph_values(keys,n,ptr,mem,degree):
    result=np.zeros((len(keys),2),np.float32)
    for i in prange(len(keys)):
        u,v=keys[i]//n,keys[i]%n
        aa,cc,du,dv,lg=kernel.assemble(u,v,ptr,mem,degree)
        result[i,0]=np.log1p(lg);result[i,1]=lg/max(min(du,dv),1)
    return result

def schedules(a,seeds):
    from torch_geometric.utils import negative_sampling
    ei=torch.as_tensor(a['train'].T,dtype=torch.long);ei=torch.cat((ei,ei.flip(0)),1)
    state=random.getstate();result={}
    try:
        for seed in seeds:
            random.seed(seed);result[seed]=np.stack([negative_sampling(ei,len(a['x'])).T.numpy() for _ in range(EPOCHS)])
    finally:random.setstate(state)
    return result

def derangement(keys,frequency,stream):
    groups={}
    for i,row in enumerate(frequency):groups.setdefault(tuple(row),[]).append(i)
    donor=np.arange(len(keys),dtype=np.int64)
    for ids in groups.values():
        if len(ids)<2:continue
        order=sorted(ids,key=lambda i:hashlib.sha256(f'{stream}/{int(keys[i])}'.encode()).digest());donor[order]=np.roll(order,1)
    assert np.array_equal(frequency,frequency[donor]);return donor

def prepare(phase,ds,seeds):
    dest=phasepath(phase,ds);dest.mkdir(parents=True,exist_ok=True)
    if (dest/'READY.json').exists():verify_data(phase,ds);return
    storage();a=inputs(phase,ds);n=len(a['x']);num=len(a['train']);view=SimpleNamespace(num_nodes=n,train_pos=a['train'])
    plans=schedules(a,seeds);allpairs=[a['train']]
    for seed,neg in plans.items():np.save(dest/f'negatives_seed{seed}.npy',neg);allpairs.extend(neg)
    write(dest/'SOURCE_HASHES.json',read(ROOT/'R_HSPE_FROZEN/SOURCE_HASHES.json'))
    ptr,members,degree=make_stars(n,a['train']);audit={}
    old=f.OUT;f.OUT=dest
    try:
        for split,pp,targets in [('train',np.vstack(allpairs),a['train']),('valid',np.vstack((a['valid_pos'],a['valid_neg'].reshape(-1,2))),np.empty((0,2),np.int64))]:
            cache,meta=f.make_features(ds,split,view,pp,targets,24)
            keys=cache['keys'];graph=graph_values(keys,n,ptr,members,degree)
            frequency=np.ones((len(keys),1),np.int64) if split=='valid' else np.zeros((len(keys),len(seeds)),np.int64)
            if split=='train':
                for j,seed in enumerate(seeds):
                    for epoch in range(EPOCHS):
                        scheduled=np.vstack((a['train'],plans[seed][epoch,:num]));wanted=np.sort(scheduled,1);wanted=wanted[:,0]*n+wanted[:,1]
                        frequency[:,j]+=np.bincount(np.searchsorted(keys,wanted),minlength=len(keys))
            donorR=derangement(keys,frequency,f'31041/{phase}/{ds}/{split}/R')
            donorG=derangement(keys,frequency,f'31042/{phase}/{ds}/{split}/G')
            counts=np.diff(cache['offsets']);tokenhash=[]
            rank=cache['tokens_rank'];offsets=cache['offsets']
            for i in range(len(keys)):tokenhash.append(hashlib.blake2b(rank[offsets[i]:offsets[i+1]].tobytes()+np.asarray([cache['support'][i]],np.float32).tobytes(),digest_size=8).digest())
            tokenhash=np.asarray(tokenhash,dtype='S8');changedR=tokenhash!=tokenhash[donorR];changedG=np.any(graph!=graph[donorG],1)
            occupied=frequency.sum(1)>0;eligible=donorR!=np.arange(len(keys));weight=frequency.sum(1)
            audit[split]={'pairs':len(keys),'tokens':len(rank),'frozen_feature_metadata':meta,
                'R_changed_fraction':float(changedR[occupied].mean()),'G_changed_fraction':float(changedG[occupied].mean()),
                'eligible_fraction':float(eligible[occupied].mean()),'scheduled_R_change':float(np.sum(weight*changedR)/weight.sum()),
                'scheduled_G_change':float(np.sum(weight*changedG)/weight.sum()),'multiplicity_marginal_preserved_for_every_seed':True,
                'labels_used':False,'warning':'occurrence strata can implicitly separate repeated positives from rare negatives; validation derangement has no label strata',
                'status':'VALID' if changedR[occupied].mean()>=.1 and changedG[occupied].mean()>=.1 and eligible[occupied].mean()>=.8 else 'WEAK'}
            np.savez_compressed(dest/f'{split}_features.npz',keys=keys,offsets=offsets,tokens_rank=rank,support=cache['support'],
                                graph=graph,donor_R=donorR,donor_G=donorG,frequency=frequency)
            if split=='train':
                for j,seed in enumerate(seeds):
                    ww=frequency[:,j].astype(np.float64);values=graph.astype(np.float64);mean=(values*ww[:,None]).sum(0)/ww.sum()
                    std=np.sqrt(((values-mean)**2*ww[:,None]).sum(0)/ww.sum()).clip(1e-6)
                    write(dest/f'graph_norm_seed{seed}.json',{'mean':mean.tolist(),'std':std.tolist(),'fit':'exact used train-positive+first-N-negative occurrences from all5 epochs of this seed only'})
            # Disposable raw/rank duplicate produced by the frozen routine; the compressed
            # rank store above is its verified successor, never a historical cache.
            written=dest/f'{split}_features.npz'
            with np.load(written) as saved:assert np.array_equal(saved['tokens_rank'],rank) and np.array_equal(saved['offsets'],offsets)
            scratch=dest/'features'/ds/split/'cache.npz';assert scratch.resolve().is_relative_to(OUT.resolve());scratch.unlink()
            del cache,rank,graph,tokenhash;gc.collect()
    finally:f.OUT=old
    hashes={p.name:sha(p) for p in dest.iterdir() if p.is_file() and p.name!='READY.json'}
    write(dest/'READY.json',{'state':'PASS','phase':phase,'dataset':ds,'seeds':list(seeds),'hashes':hashes,'shuffle':audit,
      'input_hashes':{k:ah(vv) for k,vv in a.items()},'test_opened':False})
    print('FEATURES_READY',phase,ds,audit['train']['tokens'],flush=True)

def make_stars(n,train):
    adj=[set() for _ in range(n)]
    for u,v in train:adj[int(u)].add(int(v));adj[int(v)].add(int(u))
    degree=np.asarray([len(x) for x in adj],np.int64);mem=[np.asarray(sorted({i,*x}),np.int64) if x else np.empty(0,np.int64) for i,x in enumerate(adj)]
    return np.r_[0,np.cumsum([len(x) for x in mem])].astype(np.int64),np.concatenate(mem),degree
def verify_data(phase,ds):
    p=phasepath(phase,ds);ready=read(p/'READY.json');assert ready['state']=='PASS'
    for name,digest in ready['hashes'].items():assert sha(p/name)==digest,'CACHE_CHANGED '+str(p/name)

class Store:
    def __init__(self,phase,ds,split,seed):
        self.n=len(inputs(phase,ds)['x']);p=phasepath(phase,ds)
        with np.load(p/f'{split}_features.npz') as z:arrays={k:z[k] for k in ('keys','offsets','tokens_rank','support','graph','donor_R','donor_G')}
        for name in ('keys','offsets','tokens_rank','support','donor_R','donor_G'):setattr(self,name,torch.as_tensor(arrays[name],device='cuda'))
        norm=read(p/f'graph_norm_seed{seed}.json');self.graph=torch.as_tensor(((arrays['graph'].astype(np.float64)-norm['mean'])/norm['std']).astype(np.float32),device='cuda')
    def lookup(self,pairs):
        pair=pairs.sort(1).values;key=pair[:,0]*self.n+pair[:,1];ix=torch.searchsorted(self.keys,key)
        assert torch.all(ix<len(self.keys)) and torch.equal(self.keys[ix],key),'MISSING_CANDIDATE'
        return ix

class Branch(nn.Module):
    def __init__(self,view,ds,seed,slot):
        super().__init__()
        with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
            torch.manual_seed(3100100+100*seed+slot);ref=s.Residual(view,ds,False)
            self.encoder=ref.encoder;self.head=ref.head
        assert sum(x.numel() for x in self.parameters())==75
        self.kind='Z';self.store=None
    def forward(self,pairs):
        st=self.store;rows=st.lookup(pairs)
        if self.kind in ('R','RS'):
            if self.kind=='RS':rows=st.donor_R[rows]
            mean,maximum=f.m.p.v16._pool_nhmc(st.tokens_rank,st.offsets,rows,self.encoder)
            count=(st.offsets[rows+1]-st.offsets[rows]).to(mean.dtype)
            summary=torch.cat((mean,maximum,torch.log1p(count)[:,None],torch.log1p(st.support[rows])[:,None]),1)
        else:
            xx=pairs.new_zeros((len(pairs),6),dtype=torch.float32)
            if self.kind in ('G','GS'):
                if self.kind=='GS':rows=st.donor_G[rows]
                xx[:,:2]=st.graph[rows]
            embedded=torch.relu(self.encoder(xx));summary=torch.cat((embedded,embedded,embedded.new_zeros((len(pairs),2))),1)
        return self.head(summary).flatten()

class Wrapper(nn.Module):
    def __init__(self,base,branches):super().__init__();self.base=base;self.branches=nn.ModuleList(branches)
    def setalpha(self,alpha):return self.base.setalpha(alpha)
    def delta(self,edge):
        values=[branch(edge.T) for branch in self.branches]
        return values[0]+values[1]
    def forward(self,x,adj,edge,*args,**kw):
        result=self.base(x,adj,edge,*args,**kw);return result+self.delta(edge).reshape((-1,)+(1,)*(result.ndim-1))
    def multidomainforward(self,x,adj,edge,*args,**kw):
        result=self.base.multidomainforward(x,adj,edge,*args,**kw);return result+self.delta(edge).reshape((-1,)+(1,)*(result.ndim-1))

def make_models(phase,ds,seed,arm,stores):
    a=inputs(phase,ds)
    original=s.input_data;s.input_data=lambda dataset,test=False:inputs(phase,dataset) if not test else (_ for _ in ()).throw(AssertionError('TEST_SEAL'))
    try:model,pred,_,_,data,train,scope,a,initial=s.make_models(ds,seed,'C0')
    finally:s.input_data=original
    baseparams=sum(p.numel() for mod in (model,pred) for p in mod.parameters());branches=[]
    if LAYOUT[arm]:
        for slot,kind in enumerate(LAYOUT[arm]):
            branch=Branch(SimpleNamespace(features=a['x']),ds,seed,slot).to('cuda');branch.kind=kind;branch.store=stores['valid'];branches.append(branch)
        pred=Wrapper(pred,branches)
    optimizer=torch.optim.Adam([{'params':model.parameters(),'lr':b.NCFG[ds]['gnnlr']},{'params':pred.parameters(),'lr':b.NCFG[ds]['prelr']}])
    return model,pred,optimizer,data,train,scope,a,initial,baseparams

@torch.no_grad()
def evaluate(model,pred,data,a):
    model.eval();pred.eval();h=model(data.x,data.adj_t)
    def score(pairs):
        chunks=[]
        for start in range(0,len(pairs),512):
            edge=torch.as_tensor(pairs[start:start+512],dtype=torch.long,device='cuda').T
            chunks.append(pred(h,data.adj_t,edge).flatten().cpu().numpy())
        return np.concatenate(chunks)
    ps=score(a['valid_pos']);ns=score(a['valid_neg'].reshape(-1,2)).reshape(a['valid_neg'].shape[:2])
    metric=b.ranking_metrics(ps,ns);scores=np.r_[ps,ns.ravel()].astype(np.float64);label=np.r_[np.ones(len(ps)),np.zeros(ns.size)]
    metric={k:float(metric[k]) for k in ('mrr','hits10','hits20')}
    metric['ce']=float((np.logaddexp(0,scores)-label*scores).mean());metric['auc']=float(roc_auc_score(label,scores))
    return metric,ps,ns

def train(phase,ds,seed,arm):
    target=job(phase,ds,seed,arm);target.mkdir(parents=True,exist_ok=True)
    if (target/'result.json').exists():
        row=read(target/'result.json');assert row['state']=='COMPLETE' and row['source_sha256']==sha(Path(__file__))
        assert sha(target/'final.pt')==row['checkpoint_sha256'] and sha(target/'valid_final5.npz')==row['scores_sha256'];return
    storage();stores={sp:Store(phase,ds,sp,seed) for sp in ('train','valid')};model,pred,opt,data,tr,scope,a,initial,baseparams=make_models(phase,ds,seed,arm,stores)
    params=sum(p.numel() for obj in (model,pred) for p in obj.parameters());assert params-baseparams==(0 if arm=='B0' else 150)
    model.eval();pred.eval()
    with torch.no_grad():
        h=model(data.x,data.adj_t);edge=torch.as_tensor(a['valid_pos'][:32],device='cuda',dtype=torch.long).T
        base=pred.base if arm!='B0' else pred;plain=base(h,data.adj_t,edge);combined=pred(h,data.adj_t,edge)
        zero=float((plain-combined).abs().max());assert zero==0
        if arm!='B0':
            for branch in pred.branches:assert torch.equal(branch(edge.T),branch(edge.flip(0).T))
    heads={str(i):s.statehash(branch) for i,branch in enumerate(pred.branches)} if arm!='B0' else {}
    # The audit forward must not shift the official training/dropout random stream.
    scope['set_seed'](seed);random.seed(seed)
    # Reconstruct base consumes the exact original initialization RNG; saving this
    # state before audit would be more direct, so reinstantiate the paired model.
    del model,pred,opt;gc.collect();model,pred,opt,data,tr,scope,a,initial2,_=make_models(phase,ds,seed,arm,stores);assert initial==initial2
    schedule=np.load(phasepath(phase,ds)/f'negatives_seed{seed}.npy',mmap_mode='r');sampler=scope['negative_sampling'];iterator=scope['PermIterator'];ctx={};trace=[];history=[]
    def checked_neg(*args,**kwargs):
        negative=sampler(*args,**kwargs);array=negative.T.cpu().numpy();assert np.array_equal(array,schedule[ctx['epoch']-1]),'SAMPLING_DRIFT'
        ctx['negative_hash']=ah(array);return negative
    def checked_iter(*args,**kwargs):
        result=iterator(*args,**kwargs);ctx['permutation_hash']=ah(result.idx.cpu().numpy());return result
    scope['negative_sampling']=checked_neg;scope['PermIterator']=checked_iter
    torch.cuda.reset_peak_memory_stats();start=time.perf_counter()
    for epoch in range(1,EPOCHS+1):
        ctx['epoch']=epoch
        if arm!='B0':
            for branch in pred.branches:branch.store=stores['train']
        loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,b.NCFG[ds]['batch'],True,[],None);assert np.isfinite(loss)
        trace.append({'epoch':epoch,'negative_hash':ctx['negative_hash'],'permutation_hash':ctx['permutation_hash'],
          'cpu_rng_hash':ah(torch.get_rng_state().numpy()),'cuda_rng_hash':ah(torch.cuda.get_rng_state().cpu().numpy())})
        history.append({'epoch':epoch,'loss':float(loss)})
        write(target/'progress.json',{'state':'RUNNING','epoch':epoch,'epochs':5,'phase':phase,'dataset':ds,'seed':seed,'arm':arm,'test_opened':False})
        print('TRAIN',phase,ds,seed,arm,epoch,float(loss),flush=True)
    if arm!='B0':
        for branch in pred.branches:branch.store=stores['valid']
    metrics,ps,ns=evaluate(model,pred,data,a);np.savez_compressed(target/'valid_final5.npz',positive=ps,negative=ns)
    torch.save({'model':model.state_dict(),'predictor':pred.state_dict(),'epoch':5,'arm':arm,'protocol':PROTOCOL['id']},target/'final.pt')
    row={'state':'COMPLETE','phase':phase,'dataset':ds,'seed':seed,'arm':arm,'epochs':5,'validation':metrics,'history':history,
     'checkpoint_sha256':sha(target/'final.pt'),'scores_sha256':sha(target/'valid_final5.npz'),'base_initial_state_sha256':initial,
     'slot_initial_states':heads,'initial_logit_max_error':zero,'parameters':params,'added_parameters':params-baseparams,
     'trace':trace,'source_sha256':sha(Path(__file__)),'input_hashes':{k:ah(x) for k,x in a.items()},
     'wall_seconds':time.perf_counter()-start,'peak_gpu_mb':torch.cuda.max_memory_allocated()/1024**2,
     'protocol':PROTOCOL['id'],'test_opened':False}
    write(target/'result.json',row);print('COMPLETE',phase,ds,seed,arm,metrics,flush=True)

def stat(values):
    x=np.asarray(values,np.float64);n=len(x);mean=float(x.mean());std=float(x.std(ddof=1)) if n>1 else 0.
    signs=np.asarray(list(itertools.product((-1,1),repeat=n)),np.float64)
    p=float((np.abs((signs*x).mean(1))>=abs(mean)-1e-14).mean())
    half=float(student_t.ppf(.975,n-1)*std/np.sqrt(n)) if n>1 else None
    return {'mean':mean,'median':float(np.median(x)),'std':std,'wins':int((x>0).sum()),'ties':int((x==0).sum()),'n':n,
            'per_seed':x.tolist(),'paired_exact_signflip_two_sided_p':p,'t_95ci':[mean-half,mean+half] if half is not None else None}
def summarize(phase,datasets,seeds):
    result={'state':'COMPLETE','phase':phase,'seeds':list(seeds),'datasets':{},'test_opened':False}
    for ds in datasets:
        rows=[{'seed':seed,'arms':{arm:read(job(phase,ds,seed,arm)/'result.json') for arm in ARMS}} for seed in seeds]
        for row in rows:
            ref=row['arms']['B0']
            for arm,r in row['arms'].items():
                assert r['test_opened'] is False and r['epochs']==5
                assert r['base_initial_state_sha256']==ref['base_initial_state_sha256'] and r['trace']==ref['trace'],'PAIRED_RNG_OR_ORDER_DRIFT'
                assert r['input_hashes']==ref['input_hashes']
                if arm!='B0':assert r['added_parameters']==150 and r['slot_initial_states']==row['arms']['B3']['slot_initial_states']
        effects={}
        for control in ('B0','B0_CAP','B1','B2','D_RR','D_GG','S_R','S_G','S_RG'):
            effects[f'B3_vs_{control}']={m:stat([(r['arms'][control]['validation'][m]-r['arms']['B3']['validation'][m]) if m=='ce' else (r['arms']['B3']['validation'][m]-r['arms'][control]['validation'][m]) for r in rows]) for m in METRICS}
        interaction={m:stat([(r['arms']['B1']['validation'][m]+r['arms']['B2']['validation'][m]-r['arms']['B3']['validation'][m]-r['arms']['B0_CAP']['validation'][m]) if m=='ce' else (r['arms']['B3']['validation'][m]-r['arms']['B1']['validation'][m]-r['arms']['B2']['validation'][m]+r['arms']['B0_CAP']['validation'][m]) for r in rows]) for m in METRICS}
        means={arm:{m:{'mean':float(np.mean([r['arms'][arm]['validation'][m] for r in rows])),
                       'std':float(np.std([r['arms'][arm]['validation'][m] for r in rows],ddof=1))} for m in METRICS} for arm in ARMS}
        result['datasets'][ds]={'seed_results':rows,'metrics':means,'paired_effects':effects,'factorial_interaction':interaction,
          'primary_screen_lead':all(effects[f'B3_vs_{ctrl}']['mrr']['mean']>0 for ctrl in ('B1','B2')),'capacity_and_trace_audit':'PASS'}
    write(ART/f'{phase}_RESULTS.json',result);return result

def inner_split():
    audits={};folder=OUT/'inner';folder.mkdir(exist_ok=True)
    for j,ds in enumerate(('cora','pubmed')):
        a=s.input_data(ds,False);rng=np.random.RandomState(PROTOCOL['inner_split_seed']+j);order=rng.permutation(len(a['train']));count=max(1,round(.1*len(order)))
        pos=a['train'][order[:count]];train=a['train'][order[count:]];n=len(a['x']);known={tuple(sorted(map(int,p))) for p in a['train']};neg=[]
        for u,v in pos:
            used=set();row=[]
            while len(row)<20:
                w=int(rng.randint(n));pair=tuple(sorted((int(u),w)))
                if w==u or pair in known or pair in used:continue
                used.add(pair);row.append(pair)
            neg.append(row)
        data={'x':a['x'],'train':train,'valid_pos':pos,'valid_neg':np.asarray(neg,np.int64)}
        np.savez_compressed(folder/f'{ds}.npz',**data);audits[ds]={'hashes':{k:ah(x) for k,x in data.items()},
         'train_size':len(train),'inner_valid_size':len(pos),'canonical_validation_used':False,'test_opened':False,
         'graph_R_ECDF_and_G_statistics_fit':'rebuilt on inner train only','negative_filter':'canonical TRAIN edge pool only; no outer validation/test label filter'}
    write(ART/'INNER_SPLIT_AUDIT.json',{'state':'PASS','datasets':audits,'split_seed':PROTOCOL['inner_split_seed']})

def batch(tasks,label,workers=6):
    pending=list(tasks);active=[];done=0;total=len(pending);storage();logs=OUT/'logs';logs.mkdir(exist_ok=True)
    try:
        while pending or active:
            while pending and len(active)<workers:
                storage();args=pending.pop(0);log=logs/('_'.join(map(str,args))+'.log');fh=log.open('w')
                proc=subprocess.Popen([sys.executable,'-B','-u',str(Path(__file__)),*map(str,args)],cwd=REPO,stdout=fh,stderr=subprocess.STDOUT,start_new_session=True)
                fh.close();CHILDREN.append(proc);active.append((proc,args,log))
            for proc,args,log in active[:]:
                if proc.poll() is not None:
                    active.remove((proc,args,log));assert proc.returncode==0,f'JOB_FAILED {args}: {log}';done+=1
            write(ART/'RUN_STATUS.json',{'state':'RUNNING','stage':label,'supervisor_pid':os.getpid(),'completed':done,'total':total,
                 'queued':len(pending),'active':[{'pid':p.pid,'args':args,'log':str(log)} for p,args,log in active],
                 'updated_at':time.time(),'available_bytes':storage(),'test_opened':False})
            if pending or active:time.sleep(3)
    except BaseException:
        for proc,args,log in active:
            if proc.poll() is None:
                try:os.killpg(proc.pid,signal.SIGTERM)
                except ProcessLookupError:pass
        raise

def numerical_precheck():
    records=[]
    for ds in ('cora','pubmed'):
        p=[job(phase,ds,0,'B3') for phase in ('CHECK0','CHECK1')]
        r=[read(path/'result.json') for path in p]
        assert r[0]['trace']==r[1]['trace'] and r[0]['base_initial_state_sha256']==r[1]['base_initial_state_sha256']
        scores=[]
        for path in p:
            with np.load(path/'valid_final5.npz') as z:scores.append(np.r_[z['positive'],z['negative'].ravel()])
        error=float(np.max(np.abs(scores[0]-scores[1])))
        assert error<=5e-6,'NUMERICAL_REPRODUCTION_FAILURE '+str(error)
        records.append({'dataset':ds,'independent_process_repeats':2,'paired_rng_and_sampler_exact':True,
             'score_vector_bitwise_equal':bool(np.array_equal(scores[0],scores[1])),
             'score_max_abs_drift':error,'predeclared_tolerance':5e-6,
             'metric_drift':{m:abs(r[0]['validation'][m]-r[1]['validation'][m]) for m in METRICS}})
    write(ART/'NUMERICAL_REPRODUCTION_AUDIT.json',{'state':'PASS','records':records,'test_opened':False})

def report(screen,transfer,rep=None,inner=None):
    any_lead=any(screen['datasets'][ds]['primary_screen_lead'] for ds in ('cora','pubmed'))
    controls=('B1','B2','D_RR','D_GG','S_R','S_G')
    confirmed=rep is not None and inner is not None
    if confirmed:
        for evidence in (rep,inner):
            for ds in ('cora','pubmed'):
                for ctrl in controls:
                    effect=evidence['datasets'][ds]['paired_effects'][f'B3_vs_{ctrl}']['mrr']
                    confirmed=confirmed and effect['mean']>0 and effect['wins']>effect['n']/2
                shuffle=read(phasepath(evidence['phase'],ds)/'READY.json')['shuffle']
                confirmed=confirmed and all(shuffle[split]['status']=='VALID' for split in shuffle)
    decision='COMPLEMENTARITY_SUPPORTED' if confirmed else ('MECHANISM_UNRESOLVED' if any_lead else 'COMPLEMENTARITY_UNSUPPORTED')
    transfer_lead=transfer['datasets']['citeseer']['primary_screen_lead']
    sections=[];all_evidence=[screen]+([rep] if rep else [])+([inner] if inner else [])+[transfer]
    for evidence in all_evidence:
        sections.append(f'## {evidence["phase"]}: seeds {evidence["seeds"]}\n\n| Dataset | Arm | CE | MRR | Hits10 | Hits20 | AUC |\n|---|---|---:|---:|---:|---:|---:|')
        for ds,data in evidence['datasets'].items():
            for arm,metric in data['metrics'].items():sections.append('| '+ds+' | '+arm+' | '+' | '.join(f'{metric[m]["mean"]:.9f} ± {metric[m]["std"]:.9f}' for m in METRICS)+' |')
            sections.append('\n| Paired B3 vs control | ΔCE | ΔMRR | MRR wins | exact sign-flip p |\n|---|---:|---:|---:|---:|')
            for control,effects in data['paired_effects'].items():
                effects_mrr=effects['mrr'];sections.append(f'| {ds} {control} | {effects["ce"]["mean"]:.9f} | {effects_mrr["mean"]:.9f} | {effects_mrr["wins"]}/{effects_mrr["n"]} | {effects_mrr["paired_exact_signflip_two_sided_p"]:.6f} |')
            sections.append('\nFactorial interaction (B3-B1-B2+B0_CAP), MRR: '+json.dumps(data['factorial_interaction']['mrr']))
    md('PERFORMANCE_EVIDENCE.md','# Performance evidence\n\nValidation only. Positive ΔCE means control CE minus B3 CE; positive ΔMRR/Hit/AUC means B3 minus control. '
       'Means ± sample SD. All paired per-seed values, t intervals and sign-flip p-values are in phase RESULT JSONs. '
       'Three screening seeds are exploratory. Repeated same canonical validation across earlier research induces selection bias; multiplicity is not corrected. '
       'Seed uncertainty does not quantify dataset/generalization uncertainty.\n\n'+'\n'.join(sections))
    shuffles={evidence['phase']:{ds:read(phasepath(evidence['phase'],ds)/'READY.json')['shuffle'] for ds in evidence['datasets']} for evidence in all_evidence}
    write(ART/'CONTROL_AUDIT.json',{'state':'PASS','matched_added_parameters':150,'R_frozen_parameters':75,'layouts':LAYOUT,'shuffles':shuffles,
          'effective_capacity_warning':'matching declared parameters does not equate effective function classes; NULL branches only learn intercepts and GRAPH singleton has redundant mean/max head weights. RR/GG are the active-feature controls. Do not treat NULL75 as definitive capacity exclusion.'})
    md('COMPLEMENTARITY_CONTROLS.md','# Complementarity controls\n\n'+json.dumps(read(ART/'CONTROL_AUDIT.json'),indent=2)+'\n\n'
       'B0 is the plain strong NCNC; B0_CAP is its +150 parameter constant-input control. B1/B2/B3 all have150 extra declared trainable parameters, identical module dimensions, base initialization, slot initializations, data, sampler, permutations, dropout RNG and optimizer groups. '
       'Frozen R produces its original 18D representation. G uses the same module template on a singleton zero-padded G token; no new statistic is added. '
       'D_RR and D_GG test whether two copies of one information source explain the joint score. S_R/S_G move the entire candidate representation (including R token count/support) while preserving exact per-seed scheduled occurrence marginals. '
       'The permutation is broad across candidates, not conditional on the other structural source; it tests candidate correspondence, not causal independence. Weak changes cannot falsify a mechanism.\n\n'
       'Training on identical RNG/data trajectories is checked; parameter trajectories are expected to differ under different inputs. Initial scores have exact zero correction. '
       'GPU atomic reductions may prevent strict bitwise repeatability; a numerical repeatability audit is reported separately.')
    novelty='# Novelty risks\n\nPerformance is not novelty. The GRAPH block is classical projected common-neighbor count plus degree normalization. '
    novelty+='R retains its frozen CONTEXT_DRIVEN interpretation; size causality remains NOT_SUPPORTED. Deep Sets already establishes invariant set aggregation; NCN/NCNC already learns common-neighbor candidate structures. '
    novelty+='The raw-star hypergraph is computed from the original graph, so this sprint cannot establish extra native hypergraph information beyond that graph. '
    novelty+='The mathematical counterexample concerns a lossy unweighted projection; it is not a priority claim or a weighted-projection separation. '
    novelty+='The earlier focused novelty audit remains scoped and incomplete. This sprint performs no new exhaustive literature-priority audit.\n\n'
    novelty+='Primary references: [Deep Sets](https://arxiv.org/abs/1703.06114), [Neural Common Neighbor with Completion](https://arxiv.org/abs/2302.00890). '
    novelty+='Canonical validation has influenced numerous previous candidate choices. A new inner TRAIN holdout, when the preregistered gate permits it, reduces but does not erase this risk. '
    novelty+='No test scores are generated. Citeseer is a fixed validation-only stress test and cannot be used for architecture selection.'
    md('NOVELTY_RISKS.md',novelty)
    result={'state':'EXECUTED','decision':decision,'performance_result':{ds:screen['datasets'][ds]['primary_screen_lead'] for ds in ('cora','pubmed')},
      'independent_replication_run':rep is not None,'inner_validation_run':inner is not None,'mechanism_result':decision,
      'THEORETICAL_DISTINCTION_PROVED':'YES','theory_scope':'exact unweighted raw-star projection only; not weighted projection and no extra information beyond original train graph',
      'citeseer_transfer':'POSITIVE_SCREEN_LEAD' if transfer_lead else 'NOT_SUPPORTED_BY_FIXED_SCREEN',
      'paper_readiness':'CONTROLLED_COMPLEMENTARITY_EVIDENCE_READY_FOR_REVIEW' if confirmed else 'COMBINED_CONTRIBUTION_NOT_CONFIRMED',
      'workspace_verification':'PASS','protocol_reconciliation':'PASS','test_opened':False,'innovation1_modified':False,
      'historical_results_modified':False,'next_expected_step':'PAPER_DECISION'}
    write(ART/'DECISION.json',result)
    md('PAPER_CONTRIBUTION_DECISION.md','# Paper contribution decision\n\n'+json.dumps(result,indent=2)+'\n\n'
      'The decision uses preregistered MRR screening and independent/inner controlled confirmation. CE, Hits and AUC are reported without post-hoc gate replacement. '
      'Any single-dataset or secondary-metric positive lead remains preserved in the JSON evidence, even if the joint mechanism is not confirmed. '
      'No subsequent candidate or parameter tuning is authorized by this outcome. Innovation1 historical claims remain protocol-specific.')
    handoff='\n'.join(['STATUS: EXECUTED','TASK: PAPER_SPRINT_01','WORKSPACE: DCDLP-main','WORKSPACE_VERIFICATION: PASS',
      'VERIFICATION_METHOD: LOCAL_GIT_AND_REMOTE_PATH','PROTOCOL_RECONCILIATION: PASS',
      'PERFORMANCE_RESULT: '+json.dumps(result['performance_result']),'MECHANISM_RESULT: '+decision,
      'THEORY_RESULT: YES_FOR_UNWEIGHTED_PROJECTION_ONLY; NO_EXTRA_INFORMATION_BEYOND_SOURCE_GRAPH',
      'THEORETICAL_DISTINCTION_PROVED: YES (unweighted projection only)','CITESEER_TRANSFER: '+result['citeseer_transfer'],
      'PAPER_READINESS: '+result['paper_readiness'],'TEST_OPENED: NO','INNOVATION_1_MODIFIED: NO','NEXT_EXPECTED_STEP: PAPER_DECISION'])
    md('C2C_HANDOFF.md',handoff)
    md('FINAL_REPORT.md','# PAPER-SPRINT-01 final report\n\n'+handoff+'\n\n'
       'Completed from-scratch unified NCNC final5 protocol. Historical V17.4/V28/V29 absolute scores were not pooled or compared. '
       'Read PERFORMANCE_EVIDENCE.md for every requested metric, COMPLEMENTARITY_CONTROLS.md for control power, '
       'REPRESENTATION_THEORY_AUDIT.md for the exact separation and its limits, NOVELTY_RISKS.md for claim limits, '
       'and PAPER_CONTRIBUTION_DECISION.md for the finite decision. Full per-seed records and paired contrasts accompany these documents.')
    write(ART/'RUN_STATUS.json',{'state':'COMPLETE','decision':result,'test_opened':False,'supervisor_finished_at':time.time()})

def supervise():
    lock=OUT/'SUPERVISOR_LOCK';fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY);os.write(fd,str(os.getpid()).encode());os.close(fd)
    try:
        storage();check_identity();frozen=historical_hashes();write(ART/'FROZEN_BEFORE.json',frozen)
        write(ART/'PREREGISTERED_PROTOCOL.json',PROTOCOL);write(ART/'NEW_SOURCE_FREEZE.json',{'script_sha256':sha(Path(__file__)),'protocol':PROTOCOL['id'],'frozen_before_training':time.time()})
        md('PROTOCOL_RECONCILIATION.md','# Protocol reconciliation\n\nPASS\n\n'
           'V17.4 jointly trains official NCNC+75param frozen R from scratch, two-group Adam, official uniform sampler, batch maskinput=True, dataset-specific frozen NCFG, fixed final10 in the formal protocol. '
           'V28 freezes NCNC after10 epochs, caches train/valid pair scores, and jointly trains SHARED (30529 params) plus a65param structural residual for5/10 epochs on a different decoder/sampler representation. '
           'These historical absolute scores are not comparable. This experiment trains a NEW NCNC model from scratch for5 epochs in every arm, keeps the V17.4 backbone configs and official sampler, and applies both candidate residuals to the same backbone logit. '
           'R construction, ECDF, dimensions75, pooling and zero residual are unmodified. GRAPH statistics are exactly V28, but its adapter now shares the frozen75param module dimensions for fair two-slot controls. '
           'The optimizer uses the same NCNC predictor learning rate for every auxiliary parameter, same epochs and candidates. '
           'B0_CAP rather than plain B0 supplies the capacity-controlled factorial intercept; both baselines are reported. All new results are validation only. '
           'Citeseer uses its pre-existing fixed official NCFG without changing architecture or selection rules.')
        construct_theory()
        batch([('prepare','SCREEN',ds,'0,1,2') for ds in ('cora','pubmed','citeseer')],'FEATURE_PREPARATION',workers=1)
        batch([('train',phase,ds,0,'B3') for ds in ('cora','pubmed') for phase in ('CHECK0','CHECK1')],'NUMERICAL_PRECHECK',workers=2)
        numerical_precheck()
        batch([('train','SCREEN',ds,seed,arm) for ds in ('cora','pubmed') for seed in (0,1,2) for arm in ARMS],'PAIRED_SCREENING')
        screen=summarize('SCREEN',('cora','pubmed'),(0,1,2));both=all(screen['datasets'][ds]['primary_screen_lead'] for ds in ('cora','pubmed'))
        write(ART/'PROMOTION_GATE.json',{'state':'PASS' if both else 'NO_PROMOTION','rule':PROTOCOL['promotion'],
          'per_dataset':{ds:screen['datasets'][ds]['primary_screen_lead'] for ds in screen['datasets']},'secondary_metrics_do_not_change_gate':True})
        batch([('train','SCREEN','citeseer',seed,arm) for seed in (0,1,2) for arm in ARMS],'FIXED_CITESEER_TRANSFER')
        transfer=summarize('SCREEN',('citeseer',),(0,1,2))
        # Preserve the main screen report: Citeseer is deliberately a separate fixed transfer record.
        write(ART/'SCREEN_RESULTS.json',screen);transfer['phase']='TRANSFER';write(ART/'TRANSFER_RESULTS.json',transfer)
        rep=inner=None
        if both:
            batch([('prepare','REPLICATION',ds,'3,4,5,6,7') for ds in ('cora','pubmed')],'INDEPENDENT_FEATURES',workers=1)
            batch([('train','REPLICATION',ds,seed,arm) for ds in ('cora','pubmed') for seed in range(3,8) for arm in ARMS],'INDEPENDENT_REPLICATION')
            rep=summarize('REPLICATION',('cora','pubmed'),range(3,8));inner_split()
            batch([('prepare','INNER',ds,'8,9,10') for ds in ('cora','pubmed')],'INNER_TRAIN_ONLY_FEATURES',workers=1)
            batch([('train','INNER',ds,seed,arm) for ds in ('cora','pubmed') for seed in (8,9,10) for arm in ARMS],'INNER_VALIDATION')
            inner=summarize('INNER',('cora','pubmed'),(8,9,10))
        # Retain the frozen reference hash manifest. New data/train caches are isolated.
        after=historical_hashes();assert after==frozen,'HISTORICAL_MUTATION_STOP'
        check_identity();write(ART/'FINAL_INTEGRITY_AUDIT.json',{'state':'PASS','historical_hashes_unchanged':True,
          'source_sha256':sha(Path(__file__)),'training_records':sum(1 for _ in (OUT/'training').rglob('result.json')),
          'test_opened':False,'innovation1_modified':False,'report_time':time.time()})
        report(screen,transfer,rep,inner)
    except BaseException as exc:
        for proc in CHILDREN:
            if proc.poll() is None:
                try:os.killpg(proc.pid,signal.SIGTERM)
                except ProcessLookupError:pass
        write(ART/'RUN_STATUS.json',{'state':'EXECUTION_FAILED','error':repr(exc),'traceback':traceback.format_exc(),'test_opened':False});raise
    finally:lock.unlink(missing_ok=True)

if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='supervise':supervise()
    elif cmd=='preflight':check_identity();construct_theory()
    elif cmd=='prepare':prepare(sys.argv[2],sys.argv[3],[int(x) for x in sys.argv[4].split(',')])
    elif cmd=='train':train(sys.argv[2],sys.argv[3],int(sys.argv[4]),sys.argv[5])
