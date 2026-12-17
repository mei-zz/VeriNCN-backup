"""Label-free support-binding feasibility. Never opens sealed historical arrays.

Input must be the newly created four-key train-derived discovery archive.
The sampled precheck is a feasibility estimate, not a training result.
"""
import os
for name in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(name,'2')
import argparse, hashlib, json, time, shutil
from pathlib import Path
from collections import defaultdict
import numpy as np

HERE=Path(__file__).resolve().parent

def write(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix('.tmp');temporary.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n',encoding='utf8');temporary.replace(path)

def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()

def graph(n,edges):
    ans=[set() for _ in range(n)]
    for u,v in edges:
        if u!=v:ans[int(u)].add(int(v));ans[int(v)].add(int(u))
    return ans

def rows(adj,u,v,ecdf):
    """Exact source raw-star center lists; no Cartesian token expansion."""
    if u>v:u,v=v,u
    masked=v in adj[u]
    nu=adj[u]-{v};nv=adj[v]-{u}
    def side(endpoint,neighbors):
        by_support=defaultdict(list)
        for center in sorted({endpoint}|neighbors):
            members=({center}|adj[center])-{u,v}
            size=len(adj[center])+1-int(masked and center in (u,v))
            if size<=1:continue
            rank=float(np.searchsorted(ecdf,size,side='right')/max(1,len(ecdf)))
            for w in members:by_support[w].append(rank)
        return by_support
    left=side(u,nu);right=side(v,nv)
    return [(w,np.asarray(left[w]),np.asarray(right[w])) for w in sorted(left.keys()&right.keys())]

def permutation(items,q,key):
    groups=defaultdict(list)
    for i,(_,a,b) in enumerate(items):groups[len(a)*len(b)].append(i)
    donor=np.arange(len(items))
    for ids in groups.values():
        if len(ids)>1:
            ids=sorted(ids,key=lambda i:hashlib.sha256(f'BIND/20261016/{key}/{items[i][0]}'.encode()).digest())
            donor[ids]=np.roll(ids,1)
    assert np.array_equal(np.sort(donor),np.arange(len(items)))
    multiplicity=np.asarray([len(a)*len(b) for _,a,b in items],np.int64)
    assert np.array_equal(multiplicity,multiplicity[donor])
    assert np.array_equal(np.sort(q),np.sort(q[donor]))
    assert np.isclose(np.dot(multiplicity,q),np.dot(multiplicity,q[donor]),atol=1e-10)
    return donor

def candidate(adj,x,ecdf,key):
    n=len(x);u=int(key)//n;v=int(key)%n
    items=rows(adj,u,v,ecdf)
    if not items:return np.zeros(9),None
    support=np.asarray([w for w,_,_ in items]);q=(x[support]@x[u])*(x[support]@x[v])
    donor=permutation(items,q,int(key));multiplicity=np.asarray([len(a)*len(b) for _,a,b in items],np.int64)
    # Mean token structural coordinate, algebraically computed without expansion.
    structural=np.asarray([a.mean()+b.mean() for _,a,b in items])
    total=multiplicity.sum();changed=np.abs(q-q[donor])>1e-8
    difference=float(np.dot(multiplicity,structural*(q-q[donor]))/total)
    summary=np.asarray([len(items),total,np.count_nonzero(q)/len(q),float(changed.any()),
        np.dot(multiplicity,changed)/total,np.std(q),np.std(structural),abs(difference),float(abs(difference)>1e-9)])
    evidence=None
    if summary[-1]:
        evidence={'candidate':[u,v],'support':support.tolist(),'rank_left':[a.tolist() for _,a,b in items],
            'rank_right':[b.tolist() for _,a,b in items],'q':q.tolist(),'donor':donor.tolist(),
            'multiplicity':multiplicity.tolist(),'joint_moment_difference':difference}
    return summary,evidence

def toy():
    # Real graph and real nonnegative attributes, not arbitrary unattainable tokens.
    rng=np.random.default_rng(20261016)
    for trial in range(100):
        n=12;upper=np.transpose(np.where(np.triu(rng.random((n,n))<.23,1)))
        adj=graph(n,upper);x=rng.random((n,5));x/=np.linalg.norm(x,axis=1,keepdims=True)
        ecdf=np.sort(np.asarray([len(z)+1 for z in adj if z]))
        for u in range(n):
            for v in range(u+1,n):
                value,evidence=candidate(adj,x,ecdf,u*n+v)
                if evidence:
                    # Exact candidate masking checked against physically deleted edge.
                    fresh=[s.copy() for s in adj];fresh[u].discard(v);fresh[v].discard(u)
                    aa=rows(adj,u,v,ecdf);bb=rows(fresh,u,v,ecdf);rev=rows(adj,v,u,ecdf)
                    encode=lambda z:json.dumps([(w,a.tolist(),b.tolist()) for w,a,b in z])
                    assert encode(aa)==encode(bb)==encode(rev)
                    return {'state':'PASS','edges':upper.tolist(),'attributes':x.tolist(),'example':evidence,
                        'target_mask_exact':True,'endpoint_swap_exact':True,
                        'same_token_count':True,'same_weighted_q_marginal':True,
                        'different_binding_moment':True,'scope':'graph-realizable label-free counterexample; not performance evidence'}
    raise AssertionError('No realizable counterexample')

def run(input_path,dataset,max_candidates=10000):
    started=time.time();out=HERE/'runtime'/dataset;out.mkdir(parents=True,exist_ok=True)
    assert shutil.disk_usage(HERE).free>5*1024**3,'GLOBAL_DISK_RESERVE'
    with np.load(input_path,allow_pickle=False) as z:
        assert set(z.files)=={'x','train','valid_pos','valid_neg'},'FOUR_KEY_INPUT_ONLY'
        # Valid candidate identities only; no truth vector used for feature design.
        a={k:z[k] for k in ('x','train','valid_pos','valid_neg')}
    x=np.asarray(a['x'],np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
    adj=graph(len(x),a['train']);ecdf=np.sort(np.asarray([len(s)+1 for s in adj if s]))
    input_hashes={k:digest(v) for k,v in a.items()};reports={};sample_cache={}
    for population in ('train','valid'):
        if population=='train':pairs=np.asarray(a['train']).reshape(-1,2)
        else:pairs=np.concatenate((a['valid_pos'].reshape(-1,2),a['valid_neg'].reshape(-1,2)))
        pairs=np.sort(pairs,axis=1);keys=np.unique(pairs[:,0]*len(x)+pairs[:,1]);population_n=len(keys)
        if len(keys)>max_candidates:
            keys=np.sort(np.random.default_rng(20261016).choice(keys,max_candidates,replace=False))
        metrics=[];examples=[]
        for i,key in enumerate(keys):
            values,ex=candidate(adj,x,ecdf,key);metrics.append(values)
            if ex and len(examples)<3:examples.append(ex)
            if i%250==0:
                write(out/'progress.json',{'state':'PRECHECK_RUNNING','population':population,'done':i,'total':len(keys),'seconds':time.time()-started,'test_opened':False})
                print(dataset,population,i,len(keys),flush=True)
        m=np.asarray(metrics);sample_cache[population+'_keys']=keys;sample_cache[population+'_diagnostics']=m
        active=m[:,0]>0
        reports[population]={'population_size':population_n,'sample_size':len(keys),'sampling':'fixed uniform seed20261016, labels unused',
            'support_nonzero_fraction':float(active.mean()),'q_nonzero_support_fraction_mean':float(m[:,2].mean()),
            'candidate_q_changed_fraction':float(m[:,3].mean()),'token_weighted_q_changed_mean':float(m[:,4].mean()),
            'joint_moment_changed_fraction':float(m[:,8].mean()),'support_count_quantiles':np.quantile(m[:,0],[0,.5,.9,.99,1]).tolist(),
            'token_count_quantiles':np.quantile(m[:,1],[0,.5,.9,.99,1]).tolist(),'counterexamples':examples}
    # Predeclared feasibility, not statistical significance. Require real control action.
    passed=reports['train']['joint_moment_changed_fraction']>=.05 and reports['valid']['joint_moment_changed_fraction']>=.05
    result={'state':'PASS_TRAINING_ELIGIBLE' if passed else 'STOP_CONTROL_POWER_TOO_WEAK','dataset':dataset,
        'gate':'train AND discovery-valid sampled candidate joint-moment change >=5%; fixed before reading features',
        'reports':reports,'input_hashes':input_hashes,'seconds':time.time()-started,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'test_opened':False,'labels_used_for_feature_design':False,'innovation1_modified':False,'innovation2_modified':False,
        'gate_interpretation':'only feasibility; neither gain nor novelty established'}
    np.savez_compressed(out/'sample_diagnostics.npz',**sample_cache)
    write(out/'PRECHECK.json',result);write(out/'progress.json',{'state':result['state'],'test_opened':False})
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path);p.add_argument('--dataset');p.add_argument('--max-candidates',type=int,default=10000);p.add_argument('--toy',action='store_true');args=p.parse_args()
    if args.toy:write(HERE/'TOY_COUNTEREXAMPLE.json',toy());print('TOY_PASS',flush=True)
    else:print(json.dumps(run(args.input,args.dataset,args.max_candidates)),flush=True)
