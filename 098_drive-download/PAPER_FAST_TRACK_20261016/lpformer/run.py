"""Official LPFormer adapter: allowlisted train-derived inputs; validation only.

Model and PPR implementations remain verbatim in third_party. The loop is adapted
to common splits, sampled known-nonedge training negatives and fixed checkpoints.
"""
import os
os.environ.setdefault('OMP_NUM_THREADS','2')
os.environ.setdefault('NUMBA_NUM_THREADS','16')
from pathlib import Path
import sys,json,time,hashlib,random,argparse,traceback
import numpy as np
HERE=Path(__file__).resolve().parent
BASE=HERE.parent
UPSTREAM=HERE/'third_party/LPFormer_official'
sys.path.insert(0,str(UPSTREAM/'src'))
COMMIT='3ca80aba3bd1ba4903ec5c042608e4a034110c9f'

def write(p,o):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(o,indent=2),encoding='utf8');os.replace(tmp,p)

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def inputs(ds):
    p=BASE/'common_inputs'/f'{ds}.npz'
    with np.load(p,allow_pickle=False) as z:
        assert set(z.files)=={'x','train','valid_pos','valid_neg'},'INPUT_ALLOWLIST'
        a={k:z[k].copy() for k in z.files}
    assert a['train'].ndim==2 and a['train'].shape[1]==2
    return a

def config(ds):
    a=dict(dim=256,num_heads=1,gnn_layers=1,trans_layers=1,gcn_cache=False,
        residual=False,layer_norm=False,relu=False,lr=.001,weight_decay=0.,
        dropout=.1,gnn_drop=0.,pred_dropout=.3,att_drop=0.,feat_drop=0.,
        thresh_cn=0.,thresh_1hop=.01,thresh_non1hop=.01,decay=.975,batch=512,eps=1e-7)
    if ds=='pubmed':a.update(gnn_drop=.5,dropout=.3,att_drop=.3,feat_drop=.3,thresh_1hop=1.,thresh_non1hop=1.,decay=.99,batch=1024,eps=1e-5)
    elif ds=='citeseer':a.update(gnn_drop=.3,dropout=.2,pred_dropout=.2,att_drop=.2,feat_drop=.1,thresh_1hop=1.,thresh_non1hop=1.,decay=1.,batch=1024,eps=1e-7,layer_norm=True,relu=True)
    assert ds in ('cora','pubmed','citeseer')
    return a

def edge_index(a):
    import torch
    tr=torch.as_tensor(a['train'],dtype=torch.long)
    return torch.cat([tr.t(),tr.t().flip(0)],1)

def prepare(ds):
    import torch
    from util.calc_ppr_scores import get_ppr_matrix,create_sparse_ppr_matrix
    a=inputs(ds);folder=HERE/'runtime/cache'/ds;folder.mkdir(parents=True,exist_ok=True)
    source=sha(BASE/'common_inputs'/f'{ds}.npz');c=config(ds)
    if (folder/'READY.json').exists():
        ready=json.loads((folder/'READY.json').read_text());assert ready['input_sha256']==source;return ready
    started=time.time();write(folder/'progress.json',dict(state='BUILDING_PPR',pid=os.getpid(),test_opened=False))
    rows,values=get_ppr_matrix(edge_index(a),len(a['x']),alpha=.15,eps=c['eps'])
    ppr=create_sparse_ppr_matrix(rows,values).to_torch_sparse_coo_tensor().coalesce()
    assert torch.isfinite(ppr.values()).all()
    torch.save({'indices':ppr.indices(),'values':ppr.values(),'shape':tuple(ppr.shape)},folder/'ppr.pt')
    ready=dict(state='READY',seconds=time.time()-started,ppr_nnz=ppr._nnz(),ppr_file_bytes=(folder/'ppr.pt').stat().st_size,input_sha256=source,upstream_commit=COMMIT,test_opened=False,config=c)
    write(folder/'READY.json',ready);return ready

def load_data(ds,device):
    import torch
    from torch_sparse import SparseTensor
    a=inputs(ds);n=len(a['x']);ei=edge_index(a).to(device)
    adj=SparseTensor.from_edge_index(ei,torch.ones(ei.shape[1],device=device),sparse_sizes=(n,n)).coalesce()
    pp=torch.load(HERE/'runtime/cache'/ds/'ppr.pt',map_location='cpu',weights_only=True)
    ppr=torch.sparse_coo_tensor(pp['indices'],pp['values'],pp['shape']).coalesce().to(device)
    d=dict(x=torch.tensor(a['x'],dtype=torch.float32,device=device),num_nodes=n,
        train_pos=torch.tensor(a['train'],dtype=torch.long,device=device),
        adj_t=adj,adj_mask=adj.to_torch_sparse_coo_tensor().coalesce().bool().int(),ppr=ppr,
        degree=torch.bincount(ei[0],minlength=n).float(),dataset=ds)
    return a,d

def negatives(ds,a,seed,epochs):
    shared=BASE/'common_inputs'/f'{ds}_negatives_seed{seed}.npy'
    z=np.load(shared,allow_pickle=False)
    assert z.shape[0]>=epochs and z.shape[1:]==(len(a['train']),2)
    n=len(a['x']);known=set((np.minimum(a['train'][:,0],a['train'][:,1])*n+np.maximum(a['train'][:,0],a['train'][:,1])).tolist())
    flat=z[:epochs].reshape(-1,2)
    assert np.all(flat[:,0]!=flat[:,1])
    assert not known.intersection((np.minimum(flat[:,0],flat[:,1])*n+np.maximum(flat[:,0],flat[:,1])).tolist())
    return z[:epochs]

def metrics(ps,ns):
    from sklearn.metrics import roc_auc_score
    ranks=1.+((ns>=ps[:,None]).sum(1)+(ns>ps[:,None]).sum(1))/2.
    tiny=1e-7
    return dict(mrr=float(np.mean(1/ranks)),hits10=float(np.mean(ranks<=10)),hits20=float(np.mean(ranks<=20)),
        ce=float(-(np.log(ps.clip(tiny,1-tiny)).sum()+np.log((1-ns).clip(tiny,1-tiny)).sum())/(ps.size+ns.size)),
        auc=float(roc_auc_score(np.r_[np.ones(ps.size),np.zeros(ns.size)],np.r_[ps,ns.ravel()])))

def train(ds,seed,epochs=20,smoke=False):
    import torch
    from torch_sparse import SparseTensor
    from compatibility import LinkTransformer
    from models.other_models import mlp_score
    torch.set_num_threads(2);torch.manual_seed(seed);torch.cuda.manual_seed_all(seed);np.random.seed(seed);random.seed(seed)
    dest=HERE/'runtime/training'/ds/f'seed_{seed}';dest.mkdir(parents=True,exist_ok=True)
    if not smoke and (dest/'result.json').exists():return json.loads((dest/'result.json').read_text())
    prepare(ds);a,d=load_data(ds,'cuda');c=config(ds);m=LinkTransformer(c,d,device='cuda').cuda();score=mlp_score(m.out_dim,m.out_dim,1,2,c['pred_dropout']).cuda()
    params=list(m.parameters())+list(score.parameters());opt=torch.optim.Adam(params,lr=c['lr'],weight_decay=0.)
    sched=torch.optim.lr_scheduler.LambdaLR(opt,lambda e:c['decay']**e)
    ng=negatives(ds,a,seed,epochs);tr=d['train_pos'];n=len(a['x']);started=time.time();curve={};times=[];trace=[]
    for ep in range(epochs):
        m.train();score.train();order=torch.randperm(len(tr),device='cuda');losses=[];epstart=time.time()
        for bi in range(0,len(tr),c['batch']):
            ix=order[bi:bi+c['batch']];keep=torch.ones(len(tr),device='cuda',dtype=torch.bool);keep[ix]=False
            adj=SparseTensor.from_edge_index(tr[keep].t(),sparse_sizes=(n,n)).to_symmetric()
            adj_mask=adj.to_torch_sparse_coo_tensor().coalesce().bool().int()
            pos=tr[ix].t();neg=torch.as_tensor(ng[ep],device='cuda')[ix].t()
            opt.zero_grad();po=score(m(pos,adj_prop=adj,adj_mask=adj_mask));no=score(m(neg,adj_prop=adj,adj_mask=adj_mask))
            loss=-torch.log(po+1e-6).mean()-torch.log(1-no+1e-6).mean()
            assert torch.isfinite(loss),'NONFINITE_LOSS';loss.backward()
            torch.nn.utils.clip_grad_norm_(m.parameters(),1.);torch.nn.utils.clip_grad_norm_(score.parameters(),1.);opt.step();losses.append(float(loss))
            if smoke:break
        sched.step();times.append(time.time()-epstart)
        trace.append(dict(epoch=ep+1,negative_sha256=hashlib.sha256(ng[ep].tobytes()).hexdigest()))
        if smoke or ep+1 in (5,20,epochs):
            m.eval();score.eval()
            def predict(edges):
                ss=[]
                with torch.no_grad():
                    for st in range(0,len(edges),256):ss.append(score(m(torch.tensor(edges[st:st+256],device='cuda').t())).view(-1).cpu().numpy())
                return np.concatenate(ss)
            vp=a['valid_pos'];vn=a['valid_neg'];assert vn.ndim==3 and vn.shape[2]==2
            if smoke:vp=vp[:2];vn=vn[:2,:2]
            ps=predict(vp);ns=predict(vn.reshape(-1,2)).reshape(len(vn),-1);curve[str(ep+1)]=metrics(ps,ns)
            np.savez_compressed(dest/(f'validation_epoch{ep+1}'+('_smoke' if smoke else '')+'.npz'),positive=ps,negative=ns)
        write(dest/('smoke_progress.json' if smoke else 'progress.json'),dict(state='RUNNING',epoch=ep+1,loss=float(np.mean(losses)),elapsed_seconds=time.time()-started,curve=curve,test_opened=False))
        print('LPFORMER',ds,seed,ep+1,float(np.mean(losses)),curve.get(str(ep+1)),flush=True)
        if smoke:break
    result=dict(state='SMOKE_PASS' if smoke else 'COMPLETE',dataset=ds,seed=seed,epochs=1 if smoke else epochs,curve=curve,
        config=c,wall_seconds=time.time()-started,epoch_train_seconds=times,parameters=sum(p.numel() for p in params),peak_gpu_mb=torch.cuda.max_memory_allocated()/2**20,
        input_sha256=sha(BASE/'common_inputs'/f'{ds}.npz'),upstream_commit=COMMIT,official_source_sha256={str(p.relative_to(UPSTREAM)):sha(p) for p in (UPSTREAM/'src').rglob('*.py')},trace=trace,
        ppr_training_target_masked=False,adj_batch_masked=True,comparison_scope='matched_discovery_population_official_recipe_not_identical_training',
        compatibility_patch='get_ppr_vals coordinate-aligned sparse lookup; fixes upstream explicit-zero indexing bug under torch2.8; no model equations changed',
        compatibility_sha256=sha(HERE/'compatibility.py'),
        protocol_differences=['official model and HeaRT dataset configs; 20 rather than official 100 epochs','BCE uses fixed sampled nonedges instead of official unrestricted randint','batch targets removed from propagation and pair adjacency for BOTH positive/negative forwards; official global train PPR remains unchanged','validation negatives and pooled CE/tie-averaged rank metrics shared; fixed epochs 5/20, no best-checkpoint selection'],test_opened=False,old_test_accessed=False)
    write(dest/('smoke.json' if smoke else 'result.json'),result);return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['prepare','train','smoke']);p.add_argument('--dataset',required=True,choices=['cora','pubmed','citeseer']);p.add_argument('--seed',type=int,default=0);p.add_argument('--epochs',type=int,default=20);args=p.parse_args()
    try:
        if args.command=='prepare':print(json.dumps(prepare(args.dataset)))
        else:train(args.dataset,args.seed,args.epochs,args.command=='smoke')
    except Exception as e:
        write(HERE/'runtime'/'LAST_FAILURE.json',dict(error=repr(e),traceback=traceback.format_exc(),test_opened=False));raise
