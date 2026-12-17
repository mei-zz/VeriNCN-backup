"""No-training exact-pooling correctness and bounded real/synthetic profiling."""
import argparse,json,os,time,traceback,hashlib
from pathlib import Path
import numpy as np
import torch
from pool import naive,chunked,unique_weighted,range_pool,candidate_pool

HERE=Path(__file__).resolve().parent
METHODS={'naive':naive,'chunked':chunked,'unique_weighted':unique_weighted,'range':range_pool}
def save(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(obj,indent=2),encoding='utf8');tmp.replace(path)
def sync(device):
    if device.type=='cuda':torch.cuda.synchronize(device)
def correctness(device,cases):
    rows=[];torch.manual_seed(20261016)
    for dtype in (torch.float64,torch.float32):
        for mode in ('random','duplicates','zero','constant','kink','max_ties','empty'):
            err=ge=0.
            for i in range(cases):
                a=torch.randint(0,17,(1+i%13,),device=device).to(dtype)/16
                b=torch.randint(0,17,(1+i%19,),device=device).to(dtype)/16
                w=torch.randn(8,4,device=device,dtype=dtype)
                if mode=='duplicates':a[:]=.5;b[::2]=.5
                if mode=='zero':w.zero_()
                if mode=='constant':w[:,:3]=0
                if mode=='kink':w[:,[0,2,3]]=0
                if mode=='max_ties':a[:]=.5;w[:,[0,2]]=0;w[:,1]=1;w[:,3]=.25
                if mode=='empty':a=a[:0]
                coef=torch.randn(2,8,device=device,dtype=dtype)
                wr=w.clone().requires_grad_();ref=naive(a,b,wr)
                rg=torch.autograd.grad(sum((x*c).sum() for x,c in zip(ref,coef)),wr)[0]
                for name,fn in METHODS.items():
                    ww=w.clone().requires_grad_();out=fn(a,b,ww)
                    gg=torch.autograd.grad(sum((x*c).sum() for x,c in zip(out,coef)),ww)[0]
                    e=max(float((x-y).abs().max()) for x,y in zip(ref,out));g=float((gg-rg).abs().max())
                    err=max(err,e);ge=max(ge,g)
                    tol=2e-10 if dtype==torch.float64 else 5e-5
                    if e>tol or g>tol:raise AssertionError((str(dtype),mode,i,name,e,g,tol))
                    sw=w.clone().requires_grad_();sv=fn(b,a,sw)
                    sg=torch.autograd.grad(sum((x*c).sum() for x,c in zip(sv,coef)),sw)[0]
                    se=max(float((x-y).abs().max()) for x,y in zip(out,sv));sge=float((gg-sg).abs().max())
                    if se>tol or sge>tol:raise AssertionError(('endpoint_swap',str(dtype),mode,i,name,se,sge))
            rows.append({'dtype':str(dtype),'mode':mode,'cases':cases,'max_forward_error':err,'max_weight_gradient_error':ge})
    candidate_rows=[]
    for dtype in (torch.float64,torch.float32):
        err=ge=0.
        for i in range(cases):
            supports=[(torch.randint(0,9,(1+(i+j)%7,),device=device).to(dtype)/8,torch.randint(0,9,(1+(i+2*j)%11,),device=device).to(dtype)/8) for j in range(4)]
            w=torch.randn(8,4,device=device,dtype=dtype)
            if i%3==0:w[:,:3]=0
            if i%3==1:w[:,[0,2,3]]=0
            coef=torch.randn(2,8,device=device,dtype=dtype)
            ww=w.clone().requires_grad_();ref=candidate_pool(supports,ww,'naive');rg=torch.autograd.grad(sum((x*c).sum() for x,c in zip(ref,coef)),ww)[0]
            for method in METHODS:
                ww=w.clone().requires_grad_();val=candidate_pool(supports,ww,method);gg=torch.autograd.grad(sum((x*c).sum() for x,c in zip(val,coef)),ww)[0]
                e=max(float((x-y).abs().max()) for x,y in zip(ref,val));g=float((gg-rg).abs().max());err=max(err,e);ge=max(ge,g)
                tol=2e-10 if dtype==torch.float64 else 5e-5
                if e>tol or g>tol:raise AssertionError(('candidate',str(dtype),i,method,e,g))
        candidate_rows.append({'dtype':str(dtype),'cases':cases,'max_forward_error':err,'max_weight_gradient_error':ge})
    return {'status':'PASS','rows':rows,'candidate_global_pooling':candidate_rows,'gradient_scope':'four active affine parameters only; padded frozen input coordinates remain identically zero','relu_zero_derivative':0,'max_tie_policy':'equal derivative per original token, multiplicities retained'}

def bench(a,b,w,repeats,device,supports=None):
    records={}
    for name,fn in METHODS.items():
        try:
            if supports is not None:fn=lambda a,b,ww,method=name:candidate_pool(supports,ww,method)
            ww=w.clone().requires_grad_()
            for _ in range(1):
                out=fn(a,b,ww);sum(x.sum() for x in out).backward();ww.grad=None
            sync(device)
            if device.type=='cuda':torch.cuda.reset_peak_memory_stats(device)
            start=time.perf_counter()
            for _ in range(repeats):
                out=fn(a,b,ww);sum(x.sum() for x in out).backward();ww.grad=None
            sync(device)
            records[name]={'forward_backward_seconds':(time.perf_counter()-start)/repeats,'peak_allocated_bytes':torch.cuda.max_memory_allocated(device) if device.type=='cuda' else None,'status':'PASS'}
        except RuntimeError as exc:
            records[name]={'status':'FAILED','error':str(exc)}
            if device.type=='cuda':torch.cuda.empty_cache()
    return records

def real_supports(path,limit):
    start=time.perf_counter()
    with np.load(path,allow_pickle=False) as z:
        assert set(z.files)=={'x','train','valid_pos','valid_neg'},z.files
        n=len(z['x']);train=np.asarray(z['train']).reshape(-1,2);vp=np.asarray(z['valid_pos']).reshape(-1,2);vn=np.asarray(z['valid_neg']).reshape(-1,2)
    adj=[set() for _ in range(n)]
    for u,v in train:adj[int(u)].add(int(v));adj[int(v)].add(int(u))
    incident=[a|{i} if a else set() for i,a in enumerate(adj)]
    sizes=np.array([len(a)+1 for a in adj]);dist=np.sort(sizes[sizes>1])
    projected=[set().union(*(incident[e] for e in inc)) if inc else set() for inc in incident]
    rng=np.random.RandomState(20261016);samples=[];candidate_info=[]
    for name,pairs in [('train',train),('valid_pos',vp),('valid_neg',vn)]:
        ids=rng.choice(len(pairs),min(limit,len(pairs)),replace=False)
        for row in ids:
            u,v=map(int,pairs[row]);mask=v in adj[u];parts=0;tc=0;offset=len(samples)
            for node in sorted((projected[u]&projected[v])-{u,v}):
                es=incident[u]&incident[node];fs=incident[v]&incident[node]
                if mask:es.discard(v);fs.discard(u)
                sa=np.array([sizes[e]-int(mask and e in (u,v)) for e in sorted(es)])
                sb=np.array([sizes[e]-int(mask and e in (u,v)) for e in sorted(fs)])
                sa=sa[sa>1];sb=sb[sb>1]
                if len(sa) and len(sb):
                    aa=np.searchsorted(dist,sa,side='right')/len(dist);bb=np.searchsorted(dist,sb,side='right')/len(dist)
                    samples.append((aa,bb));parts+=1;tc+=len(aa)*len(bb)
            candidate_info.append({'population':name,'row':int(row),'masked':mask,'supports':parts,'tokens':tc,'support_offset':offset})
    return samples,{'construction_seconds':time.perf_counter()-start,'candidates':candidate_info,'support_count':len(samples),'rank_values_bytes':sum(a.nbytes+b.nbytes for a,b in samples),'never_cartesian_expanded_during_construction':True,'source_sha256':hashlib.sha256(Path(path).read_bytes()).hexdigest(),'input_keys':['x','train','valid_pos','valid_neg'],'test_opened':False}

def main():
    p=argparse.ArgumentParser();p.add_argument('--device',default='cuda');p.add_argument('--cases',type=int,default=30);p.add_argument('--repeats',type=int,default=3);p.add_argument('--input-dir',type=Path);p.add_argument('--real-candidates',type=int,default=32);p.add_argument('--max-real-supports',type=int,default=32);p.add_argument('--output',type=Path,default=HERE/'runtime');p.add_argument('--correctness-only',action='store_true');args=p.parse_args()
    device=torch.device(args.device);torch.set_num_threads(2);out=args.output;out.mkdir(parents=True,exist_ok=True)
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False
    result={'test_opened':False,'new_training':False,'device':str(device),'torch':torch.__version__,'pid':os.getpid(),'started':time.time()}
    try:
        save(out/'STATUS.json',dict(state='CORRECTNESS_RUNNING',**result))
        result['correctness']=correctness(device,args.cases);save(out/'CORRECTNESS.json',result['correctness'])
        if not args.correctness_only:
            save(out/'STATUS.json',dict(state='BENCHMARK_RUNNING',**result));torch.manual_seed(20261016);w=torch.randn(8,4,device=device)
            result['synthetic']=[]
            for size in (8,32,128,512):
                for unique in (False,True):
                    aa=torch.rand(size,device=device);bb=torch.rand(size,device=device)
                    if not unique:aa=(aa*16).floor()/16;bb=(bb*16).floor()/16
                    result['synthetic'].append({'m':size,'n':size,'unique_ranks':unique,'timings':bench(aa,bb,w,args.repeats,device)})
                    save(out/'RESULTS.json',result)
            result['real']={}
            if args.input_dir:
                for ds in ('cora','pubmed'):
                    samples,meta=real_supports(args.input_dir/f'{ds}.npz',args.real_candidates)
                    # Fixed sampled supports; cost quantiles remain over all sampled candidates.
                    ids=np.linspace(0,len(samples)-1,min(args.max_real_supports,len(samples)),dtype=int) if samples else []
                    rows=[]
                    for idx in ids:
                        a,b=samples[idx];aa=torch.as_tensor(a,device=device,dtype=w.dtype);bb=torch.as_tensor(b,device=device,dtype=w.dtype)
                        rows.append({'support_index':int(idx),'m':len(a),'n':len(b),'timings':bench(aa,bb,w,args.repeats,device)})
                    candidate_rows=[]
                    selected=[c for population in ('train','valid_pos','valid_neg') for c in [r for r in meta['candidates'] if r['population']==population][:3]]
                    for ci in selected:
                        ss=samples[ci['support_offset']:ci['support_offset']+ci['supports']]
                        tensors=[(torch.as_tensor(a,device=device,dtype=w.dtype),torch.as_tensor(b,device=device,dtype=w.dtype)) for a,b in ss]
                        candidate_rows.append(dict(ci,timings=bench(None,None,w,args.repeats,device,supports=tensors)))
                    result['real'][ds]={'construction':meta,'support_microbenchmarks':rows,'candidate_encoder_pool_microbenchmarks':candidate_rows,'limitation':'Exact candidate pooling measured including sorting and backward; whole NCNC/DSR train step not integrated. Data construction cost reported separately and does not require Cartesian expansion.'}
                    save(out/'RESULTS.json',result)
        result['state']='COMPLETE';result['finished']=time.time();save(out/'RESULTS.json',result);save(out/'STATUS.json',result);print(json.dumps({'state':'COMPLETE','output':str(out)}),flush=True)
    except Exception:
        result['state']='FAILED';result['traceback']=traceback.format_exc();save(out/'RESULTS.json',result);save(out/'STATUS.json',result);raise
if __name__=='__main__':main()
