"""Frozen48-checkpoint evaluation. Test access requires this task's explicit marker."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(k,'2')
os.environ.setdefault('NUMBA_NUM_THREADS','4')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
import types
import numpy as np
import torch
from torch import nn

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
RAM=Path('/dev/shm/DCDLP_FINAL_TEST_20261019')


def write(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding='utf8');os.replace(tmp,path)


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def canonical_hash(array):
    # Same convention as V6.1 array_hash / the canonical FROZEN_AUDIT manifest.
    value=np.ascontiguousarray(np.asarray(array));digest=hashlib.sha256()
    digest.update(str(value.dtype).encode('ascii'))
    digest.update(json.dumps(value.shape).encode('ascii'))
    digest.update(value.tobytes())
    return digest.hexdigest()


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m


def manifest():return json.loads((HERE/'CHECKPOINT_MANIFEST.json').read_text())


def verify():
    lock=json.loads((HERE/'SOURCE_FREEZE.json').read_text())
    assert sha(HERE/'CHECKPOINT_MANIFEST.json')==lock['manifest_sha256']
    for rel,h in lock['files'].items():assert sha(ROOT/rel)==h,'SOURCE_CHANGED '+rel


def require_auth():
    p=HERE/'AUTHORIZATION.json'
    assert p.is_file(),'USER_AUTHORIZATION_REQUIRED_FOR_NEW_TEST_BATCH'
    a=json.loads(p.read_text())
    assert a['scope']=='FROZEN_48_CHECKPOINTS_ONCE' and a['count']==48
    assert a['manifest_sha256']==sha(HERE/'CHECKPOINT_MANIFEST.json')
    assert set(a['job_ids'])=={j['id'] for j in manifest()['jobs']}
    assert a['test_driven_tuning'] is False


def common():
    # Import prior tested loader source, but add the new authorization gate.
    old=load('frozen_test20_loader',ROOT/'TEST20_20261018/test20_common.py')
    f=old.f;original=f.inputs
    def guarded(phase,ds):
        if phase=='TEST':require_auth()
        return original(phase,ds)
    f.inputs=guarded
    return f


def prepared_path(ds):return RAM/'gate_features'/(ds+'.npz')


def prepare(ds):
    verify();require_auth();f=common();a=f.inputs('TEST',ds)
    expected=manifest()['canonical_test_metadata'][ds]
    assert canonical_hash(a['valid_pos'])==expected['test_positive_hash']
    assert canonical_hash(a['valid_neg'])==expected['test_negative_hash']
    candidates=RAM/'candidates'/(ds+'.npz');candidates.parent.mkdir(parents=True,exist_ok=True)
    if not candidates.exists():
        tmp=candidates.with_suffix('.tmp')
        with tmp.open('wb') as handle:
            np.savez_compressed(handle,positive=a['valid_pos'],negative=a['valid_neg'])
        os.replace(tmp,candidates)
    p=prepared_path(ds)
    if p.exists():return dict(dataset=ds,state='EXISTS',path=str(p))
    sys.path.insert(0,str(ROOT/'LINKMOE_ROUTING_20261018'))
    import linkmoe_routing as lm
    import scipy.sparse as sp
    with np.load(f.OLD/'data/TEST'/ds/'valid_features.npz',allow_pickle=False) as z:keys=z['keys'].copy()
    with np.load(f.OLD/'router_features/TEST'/ds/'valid_context_raw.npz',allow_pickle=False) as z:
        assert np.array_equal(z['keys'],keys)
        fields={k:z[k].copy() for k in ('degree_u','degree_v','P3','P4','token_count','support')}
    n=len(a['x']);pairs=np.column_stack((keys//n,keys%n));tr=a['train']
    graph=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n))
    graph.sum_duplicates();graph.data[:]=1;graph.sort_indices()
    degree=np.asarray(graph.sum(1)).ravel().astype(np.float64)
    cn,aa,ra=lm._cn_aa_ra(graph.indptr,graph.indices,degree,pairs[:,0],pairs[:,1])
    du,dv=fields['degree_u'],fields['degree_v'];p3,p4=fields['P3'],fields['P4']
    structural=np.column_stack((np.log1p(cn),np.log1p(aa),np.log1p(ra),np.log1p(du),np.log1p(dv),
        np.log1p(du+dv),np.log1p(np.abs(du-dv)),np.log1p(p3),np.log1p(p4),np.log1p(fields['token_count']),
        np.log1p(fields['support']),np.where(cn>0,2,np.where(p3>0,3,np.where(p4>0,4,5))))).astype(np.float32)
    pair=lm.pair_summary(a['x'],pairs)
    with np.load(f.cache(ds,'test'),allow_pickle=False) as z:
        assert np.array_equal(z['keys'],keys);r=z['raw'][:,4].copy()
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix('.tmp')
    with tmp.open('wb') as handle:np.savez_compressed(handle,keys=keys,pair=pair,struct=structural,r=r)
    os.replace(tmp,p)
    row=dict(dataset=ds,state='COMPLETE',keys=len(keys),feature_sha256=sha(p),
        test_positive_sha256=canonical_hash(a['valid_pos']),test_negative_sha256=canonical_hash(a['valid_neg']),
        queries=len(a['valid_pos']),negatives_per_query=a['valid_neg'].shape[1],labels_used_for_features=False)
    expected=manifest()['canonical_test_metadata'][ds]
    assert row['test_positive_sha256']==expected['test_positive_hash']
    assert row['test_negative_sha256']==expected['test_negative_hash']
    write(HERE/'reports'/('PREPARED_'+ds+'.json'),row)
    return row


class Gate(nn.Module):
    def __init__(self):
        super().__init__()
        self.feat=nn.Sequential(nn.Linear(11,16),nn.ReLU(),nn.Linear(16,16),nn.ReLU())
        self.struct=nn.Sequential(nn.Linear(12,16),nn.ReLU(),nn.Linear(16,16),nn.ReLU())
        self.score=nn.Sequential(nn.Linear(32,16),nn.ReLU(),nn.Linear(16,3))

    def forward(self,x):return torch.softmax(self.score(torch.cat((self.feat(x[:,:11]),self.struct(x[:,11:])),1)),1)


def main_model(job,test):
    if test:require_auth()
    f=common();ds=job['dataset'];seed=job['seed']
    v,model,pred,opt,data,tr,scope,a,stores,audit=f.make(ds,seed,'D_CONTEXT',test=test)
    if test:
        with np.load(prepared_path(ds),allow_pickle=False) as z:
            keys=z['keys'].copy();raw=np.column_stack((z['pair'],z['r'],z['struct']))
    else:
        # Validation-only replay uses the original training-stage cache.
        with np.load(ROOT/'L2_JOINT_OPTIMIZATION_20261019/cache'/ds/'valid.npz',allow_pickle=False) as z:
            keys=z['keys'].copy();pair=z['pair'].copy();structural=z['struct'].copy()
        with np.load(f.cache(ds,'valid'),allow_pickle=False) as z:
            assert np.array_equal(z['keys'],keys);raw=np.column_stack((pair,z['raw'][:,4],structural))
    assert np.array_equal(keys,stores['valid'].keys.cpu().numpy())
    norm=job['gate_norm'];values=torch.as_tensor(((raw.astype(np.float64)-np.asarray(norm['mean']))/np.asarray(norm['std'])).astype(np.float32),device='cuda')
    dsr=pred.base;dsr.router=Gate().cuda();target_store=stores['valid']
    def alpha(self,pairs):
        assert self.store is target_store,'INFERENCE_EXPECTS_VALID_STORE_ONLY'
        return self.router(values[self.store.lookup(pairs)])
    dsr.alpha=types.MethodType(alpha,dsr)
    state=torch.load(job['remote_checkpoint'],map_location='cuda',weights_only=True)
    model.load_state_dict(state['model']);pred.load_state_dict(state['predictor'])
    pred.set_store(stores['valid'])
    arrays=f.inputs('TEST' if test else 'FINAL',ds)
    return f,v,model,pred,data,arrays


def run(jobid,mode):
    verify();test=mode=='test'
    if test:require_auth()
    job=next(j for j in manifest()['jobs'] if j['id']==jobid)
    assert sha(job['remote_checkpoint'])==job['checkpoint_sha256']
    dest=HERE/('results' if test else 'validation_sanity')/job['dataset']/jobid
    if (dest/'result.json').is_file():return json.loads((dest/'result.json').read_text())
    dest.mkdir(parents=True,exist_ok=True);start=time.perf_counter()
    if job['method']=='MAIN':
        f,v,model,pred,data,a=main_model(job,test)
        metric,ps,ns=v.evaluate(model,pred,data,a);metric=f.metric_extras(metric,ps,ns)
        np.savez_compressed(dest/'scores.npz',positive=ps,negative=ns)
        input_hashes=dict(positive=canonical_hash(a['valid_pos']),negative=canonical_hash(a['valid_neg']))
    else:
        e=load('frozen_elph_evaluation',ROOT/'PAPER_ELPH_BASELINE_20261019/runner.py')
        a=e.arrays(job['dataset'])
        if test:
            require_auth()
            with np.load(RAM/'candidates'/(job['dataset']+'.npz'),allow_pickle=False) as z:
                a.update(valid_pos=z['positive'].copy(),valid_neg=z['negative'].copy())
        c=e.config(job['dataset']);graph=e.Graph(a);model=e.ELPH(c,graph.x.shape[1]).cuda()
        with gzip.open(job['remote_checkpoint'],'rb') as handle:state=torch.load(handle,map_location='cuda',weights_only=True)
        model.load_state_dict(state['model'])
        metric,_=e.evaluate(model,graph,a,dest,job['epoch'])
        source=dest/('validation_epoch'+str(job['epoch'])+'.npz');source.rename(dest/'scores.npz')
        with np.load(dest/'scores.npz',allow_pickle=False) as z:ps=z['positive'];ns=z['negative']
        input_hashes=dict(positive=canonical_hash(a['valid_pos']),negative=canonical_hash(a['valid_neg']))
    row=dict(state='COMPLETE',job_id=jobid,method=job['method'],dataset=job['dataset'],seed=job['seed'],epoch=job['epoch'],
        split=mode,metrics=metric,checkpoint_sha256=job['checkpoint_sha256'],candidate_hashes=input_hashes,
        queries=len(ps),negatives_per_query=ns.shape[1],seconds=time.perf_counter()-start,test_opened=test,no_tuning=True)
    if test:
        expected=manifest()['canonical_test_metadata'][job['dataset']]
        assert input_hashes['positive']==expected['test_positive_hash']
        assert input_hashes['negative']==expected['test_negative_hash']
        assert ns.shape[1]==expected['test_negatives']==20
    else:
        with np.load(job['validation_reference'],allow_pickle=False) as z:
            diff=max(float(np.max(np.abs(ps-z['positive']))),float(np.max(np.abs(ns-z['negative']))))
        row['validation_replay_max_abs_score_error']=diff
        assert diff<3e-5,('VALIDATION_REPLAY_FAILED',jobid,diff)
    write(dest/'result.json',row)
    return row


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=('prepare','score'))
    ap.add_argument('--dataset',choices=('cora','pubmed','citeseer'),default='cora')
    ap.add_argument('--job');ap.add_argument('--mode',choices=('validation','test'),default='validation')
    args=ap.parse_args();print(json.dumps(prepare(args.dataset) if args.command=='prepare' else run(args.job,args.mode)))
