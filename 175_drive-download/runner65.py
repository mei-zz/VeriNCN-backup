"""Fixed-protocol 2x2 context attribution; no new architecture or loss.

Mij: i chooses router r versus cosine; j chooses head r versus cosine.
Historical runner64 remains read-only and owns input/cache/schedule paths.
"""
import os
for key in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(key, '2')
os.environ.setdefault('NUMBA_NUM_THREADS', '12')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG', ':4096:8')
import argparse, hashlib, importlib.util, json, sys, time, traceback, types
from pathlib import Path
import numpy as np
import torch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
assert ROOT.name == 'DCDLP-main', 'Wrong workspace'
spec = importlib.util.spec_from_file_location('attribution65_base', ROOT/'FIXED_MODEL_CONVERGENCE_20261025/runner64.py')
r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
ARMS = ('M00', 'M10', 'M01', 'M11')
write = r.write


def verify_sources():
    freeze = json.loads((HERE/'SOURCE_FREEZE.json').read_text())
    for rel, expected in freeze['files'].items():
        assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest() == expected, 'SOURCE_CHANGED '+rel


def statehash(model, pred):
    h = hashlib.sha256()
    for prefix, obj in [('model', model), ('pred', pred)]:
        for key, value in obj.state_dict().items():
            h.update((prefix+'.'+key).encode()); h.update(value.detach().cpu().contiguous().numpy().tobytes())
    return h.hexdigest()


def cosine_head(k, ds, seed, pred, stores):
    norm = k.f.read(k.f.cache(ds, 'train').parent/('norm_seed%d.json'%seed))
    mu, sd = float(norm['mean'][0]), float(norm['std'][0]); values = {}
    for tag, store in stores.items():
        with np.load(k.f.cache(ds, store.context_split), allow_pickle=False) as z:
            assert np.array_equal(z['keys'], store.keys.cpu().numpy())
            cos = z['raw'][:, 0].astype(np.float64)
        values[id(store)] = torch.tensor(np.column_stack(((cos-mu)/sd, (cos-mu)/sd)).astype(np.float32), device='cuda')
    def set_store(self, store):
        self.store = store; self.values = values[id(store)]; self.base.set_store(store)
    pred.set_store = types.MethodType(set_store, pred)
    return dict(head='[cos,cos]',head_cos_mean=mu,head_cos_std=sd)


def build(ds, seed, arm):
    assert arm in ARMS
    z = r.build_original(ds, seed, 'FULL')
    model, pred, opt, data, tr, scope, a, stores, audit = z
    initial = statehash(model, pred); original = audit.copy()
    router_on, head_on = arm[1] == '1', arm[2] == '1'
    changes = {}
    if ds in r.CIT:
        k = r.load('attribution65_joint', ROOT/'L2_JOINT_OPTIMIZATION_20261019/runner.py')
        if not router_on:
            pred.base.gate_values, norm = k.gate_arrays(ds, seed, 'RICH_JOINT', stores)
            changes['router_norm'] = norm
        if not head_on:
            changes.update(cosine_head(k, ds, seed, pred, stores))
    else:
        host = r.HERE/'datasets/hgb_pubmed/host' if ds == 'hgb_pubmed' else ROOT/'PAPER_OGBL_COLLAB_20261019'
        raw = np.load(host/'cache/raw.npy', mmap_mode='r')
        norm = json.loads((host/'cache'/('norm_seed%d.json'%seed)).read_text())
        if not router_on:
            mu, sd = np.asarray(norm['mean']), np.asarray(norm['std'])
            pred.values[:, 14] = torch.as_tensor(((raw[:, 5].astype(np.float64)-mu[5])/sd[5]).astype(np.float32), device='cuda')
        if not head_on:
            pred.values[:, 28] = pred.values[:, 27]
    assert statehash(model, pred) == initial, 'Feature switch changed model initialization'
    audit = dict(original_audit=original, arm=arm, initial_full_state_sha256=initial,
                 router_context='r' if router_on else 'cosine', head_context='[cos,r]' if head_on else '[cos,cos]',
                 same_architecture_parameters_optimizer=True, changes=changes)
    return model, pred, opt, data, tr, scope, a, stores, audit


def feature_signature(ds, pred, stores):
    if stores:
        out = {}
        for tag, store in stores.items():
            pred.set_store(store)
            out[tag] = dict(router=r.ah(pred.base.gate_values[id(store)].detach().cpu().numpy()),
                            head=r.ah(pred.values.detach().cpu().numpy()), keys=r.ah(store.keys.cpu().numpy()))
        return out
    return dict(router=r.ah(pred.values[:,4:27].detach().cpu().numpy()),
                head=r.ah(pred.values[:,27:29].detach().cpu().numpy()), keys=r.ah(pred.k.cpu().numpy()))


def smoke_symmetry(model, pred, data, a, stores):
    model.eval(); pred.eval()
    if stores: pred.set_store(stores['valid'])
    cpu, gpu = torch.get_rng_state(), torch.cuda.get_rng_state()
    with torch.no_grad():
        h = model(data.x, data.adj_t)
        pairs = torch.tensor(np.asarray(a['valid_pos'][:32]).T.copy(), device='cuda')
        p = pred(h, data.adj_t, pairs); q = pred(h, data.adj_t, pairs.flip(0))
        error = float((p-q).abs().max()); assert torch.allclose(p,q,atol=2e-5,rtol=1e-5), error
    torch.set_rng_state(cpu); torch.cuda.set_rng_state(gpu)
    grads = [p.grad for obj in (model,pred) for p in obj.parameters() if p.grad is not None]
    assert grads and all(torch.isfinite(g).all() for g in grads)
    assert any(bool((g != 0).any()) for g in grads)
    return dict(endpoint_swap_max_error=error,finite_nonzero_gradients=True)


def run(ds, seed, arm, smoke=False):
    verify_sources(); started=time.time()
    dest=HERE/('smokes' if smoke else 'results')/ds/arm/('seed%d'%seed)
    dest.mkdir(parents=True,exist_ok=True)
    if (dest/'result.json').exists(): return json.loads((dest/'result.json').read_text())
    if (dest/'ERROR.json').exists(): raise RuntimeError('Preserved failed attempt; explicit recovery path required')
    torch.set_num_threads(2)
    model,pred,opt,data,tr,scope,a,stores,audit=build(ds,seed,arm)
    audit['feature_signature']=feature_signature(ds,pred,stores)
    torch.cuda.reset_peak_memory_stats()
    params=sum(q.numel() for obj in (model,pred) for q in obj.parameters())
    reference=json.loads((HERE/'MATCHING_REFERENCES.json').read_text())[ds][str(seed)]
    hashes={k:r.ah(v) for k,v in a.items()}
    for expected in reference:
        assert params==expected['parameters'], 'Parameter budget mismatch'
        for key,value in expected['input_hashes'].items():
            if key in hashes:assert hashes[key]==value, 'Input mismatch '+key
    history=[];trace=[];batch=r.cfg(ds)['batch'];context={}
    original_iterator=scope['PermIterator']
    def iterator(*args,**kwargs):
        it=original_iterator(*args,**kwargs);context['permutation_hash']=r.ah(it.idx.cpu().numpy());return it
    scope['PermIterator']=iterator
    for epoch in range(1,2 if smoke else 21):
        neg=r.schedule(ds,seed,epoch)
        for expected in reference:
            if expected['negative_trace']:
                assert r.ah(neg)==expected['negative_trace'][epoch-1], 'Negative schedule mismatch'
        if stores:pred.set_store(stores['train'])
        start=time.time()
        if smoke or ds=='hgb_pubmed':
            loss=r.common_train(model,pred,opt,data,tr,scope,neg,batch,ds,smoke)
        else:
            scope['negative_sampling']=lambda *args,**kwargs:torch.tensor(neg.T.copy(),device='cuda')
            loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,batch,True,[],None)
        torch.cuda.synchronize();assert np.isfinite(loss)
        history.append(dict(epoch=epoch,loss=float(loss),seconds=time.time()-start))
        trace.append(dict(epoch=epoch,negative_hash=r.ah(neg),permutation_hash=context.get('permutation_hash'),
                          cpu_rng_hash=r.ah(torch.get_rng_state().numpy()),cuda_rng_hash=r.ah(torch.cuda.get_rng_state().cpu().numpy())))
        write(dest/'progress.json',dict(state='TRAINING',dataset=ds,arm=arm,seed=seed,epoch=epoch,epochs=1 if smoke else 20,loss=float(loss),elapsed_seconds=time.time()-started,test_opened=False))
        print('ATTRIBUTION65',ds,arm,seed,epoch,float(loss),flush=True)
    if smoke:audit['smoke_checks']=smoke_symmetry(model,pred,data,a,stores)
    metric=r.evaluate(model,pred,data,a,ds,stores,dest,epoch,limit=64 if smoke else None)
    if not smoke:torch.save(dict(model=model.state_dict(),predictor=pred.state_dict(),dataset=ds,arm=arm,seed=seed,epoch=20),dest/'final.pt')
    result=dict(state='PASS' if smoke else 'COMPLETE',dataset=ds,arm=arm,seed=seed,epochs=1 if smoke else 20,validation=metric,
                history=history,trace=trace,parameters=params,parameter_audit=audit,seconds=time.time()-started,
                training_batch=batch,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,torch_version=torch.__version__,
                gpu=torch.cuda.get_device_name(),input_hashes={k:r.ah(v) for k,v in a.items()},test_opened=False,
                original_architecture_modified=False,loss_modified=False)
    write(dest/'result.json',result);return result


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--dataset',required=True);ap.add_argument('--arm',choices=ARMS,required=True)
    ap.add_argument('--seed',type=int,choices=range(3),default=0);ap.add_argument('--smoke',action='store_true');args=ap.parse_args()
    try: print(json.dumps(run(args.dataset,args.seed,args.arm,args.smoke)))
    except BaseException:
        d=HERE/('smokes' if args.smoke else 'results')/args.dataset/args.arm/('seed%d'%args.seed)
        write(d/'ERROR.json',dict(state='FAILED',traceback=traceback.format_exc(),test_opened=False));raise
