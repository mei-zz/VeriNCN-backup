"""History-only Pasch-trade information audit. No labels, training, or novelty claim."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','2')
os.environ.setdefault('OMP_NUM_THREADS','2')
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations
import argparse, hashlib, json, math, time, traceback
import numpy as np

HERE=Path(__file__).resolve().parent
START=time.monotonic()
LAST_PROGRESS=0.


def write(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(value,indent=2),encoding='utf8');os.replace(tmp,path)


def progress(**kw):
    global LAST_PROGRESS
    if time.monotonic()-LAST_PROGRESS>=5 or kw.pop('force',False):
        write(HERE/'runtime/TRADE_PROGRESS.json',dict(elapsed_seconds=time.monotonic()-START,pid=os.getpid(),training=False,sealed_accessed=False,**kw))
        LAST_PROGRESS=time.monotonic()


def invariants(H):
    pairs=Counter();sized=Counter();degree=Counter();incidence_sizes=Counter();sizes=Counter()
    for e,m in H.items():
        sizes[len(e)]+=m
        for u in e:degree[u]+=m;incidence_sizes[(u,len(e))]+=m
        for u,v in combinations(e,2):pairs[u,v]+=m;sized[len(e),u,v]+=m
    return dict(pairs=pairs,by_size_pairs=sized,node_hyperdegree=degree,node_size_cdf=incidence_sizes,edge_sizes=sizes)


def size_tokens(H,u,v):
    eu=[(e,m) for e,m in H.items() if u in e]
    ev=[(e,m) for e,m in H.items() if v in e]
    out=defaultdict(Counter)
    for e,me in eu:
        for f,mf in ev:
            for w in set(e)&set(f)-{u,v}:
                out[w][tuple(sorted((len(e),len(f))))]+=me*mf
    return dict(out)


def direct_j(H,u,v):
    def choose2(k):return k*(k-1)//2
    return sum(me*mf*choose2(len(set(e)&set(f)-{u,v}))
               for e,me in H.items() if u in e for f,mf in H.items() if v in f)


def overlap_sum(H,u,v):
    return sum(me*mf*(len(set(e)&set(f)-{u,v})-1)
               for e,me in H.items() if u in e for f,mf in H.items() if v in f
               for w in set(e)&set(f)-{u,v})


def pasch(a,b,c,d,e,f):
    plus=[tuple(sorted(t)) for t in [(a,b,c),(a,d,e),(b,d,f),(c,e,f)]]
    minus=[tuple(sorted(t)) for t in [(a,b,d),(a,c,e),(b,c,f),(d,e,f)]]
    return plus,minus


def toy():
    plus,minus=pasch(1,2,3,4,5,6)
    A=Counter(plus+[(1,2,4,7)]);B=Counter(minus+[(1,2,4,7)])
    ia,ib=invariants(A),invariants(B)
    checks={key:ia[key]==ib[key] for key in ia}
    checks['per_support_size_pair_tokens']=size_tokens(A,1,6)==size_tokens(B,1,6)
    checks['no_root_history_cooccurrence']=ia['pairs'][1,6]==ib['pairs'][1,6]==0
    checks['j_one_vs_zero']=direct_j(A,1,6)==1 and direct_j(B,1,6)==0
    checks['nhmc_overlap_exact_equivalence']=all(2*direct_j(H,1,6)==overlap_sum(H,1,6) for H in (A,B))
    assert all(checks.values()),checks
    result=dict(state='PASS',checks=checks,H_plus=[list(e) for e in A],H_minus=[list(e) for e in B],
                root=[1,6],J_plus=direct_j(A,1,6),J_minus=direct_j(B,1,6),
                overlap_sum_plus=overlap_sum(A,1,6),overlap_sum_minus=overlap_sum(B,1,6),
                per_support_size_tokens={str(w):[{ 'sizes':list(k),'multiplicity':v} for k,v in c.items()] for w,c in size_tokens(A,1,6).items()},
                theorem_scope='existence witness only; does not imply real-data variation or predictive gain',
                novelty='NOT_CONFIRMED_HIGH_OVERLAP_RISK')
    write(HERE/'runtime/TOY_TRADE_AUDIT.json',result)
    return result


def build(H,n,paircol,deadline):
    F=np.zeros((n,n*(n-1)//2),dtype=np.int64)
    M=np.zeros((n,n),dtype=np.int64)
    operations=0
    for ii,(e,m) in enumerate(H.items()):
        for w,z in combinations(e,2):
            M[w,z]+=m;M[z,w]+=m
            others=[u for u in e if u!=w and u!=z]
            if others:F[others,paircol[w,z]]+=m
            operations+=len(others)
        if ii%100==0:
            progress(state='BUILDING_INCIDENCE',groups_done=ii,groups_total=len(H),incidence_updates=operations)
            if time.monotonic()>deadline:raise TimeoutError('PREPROCESS_RESOURCE_TIME_LIMIT_NO_TRUNCATION')
    return F,M,operations


def delta_invariants(plus,minus):
    a,b=invariants(Counter(plus)),invariants(Counter(minus))
    assert all(a[k]==b[k] for k in a),'INVALID_PASCH_INVARIANTS'
    return {k:True for k in a}


def search_mode(H,n,paircol,mode,rng,deadline,limit):
    F,M,operations=build(H,n,paircol,deadline)
    triples={e for e,m in H.items() if len(e)==3 and m>0}
    bynode=defaultdict(list);bypair=defaultdict(set)
    for e in sorted(triples):
        for a in e:bynode[a].append(e)
        for p in combinations(e,2):bypair[p].add(next(x for x in e if x not in p))
    roots=np.array([u for u in sorted(bynode) if len(bynode[u])>=2],dtype=int)
    missing_total=int(np.triu(M==0,1).sum())
    seen=set();tested_roots=set();changed_roots=set();witnesses=[];attempts=0
    while len(seen)<limit and time.monotonic()<deadline and len(roots):
        attempts+=1
        progress(state='SEARCHING',mode=mode,attempts=attempts,verified_trades=len(seen),
                 tested_missing_roots=len(tested_roots),changed_missing_roots=len(changed_roots),
                 missing_root_population=missing_total)
        a=int(rng.choice(roots));ix=rng.choice(len(bynode[a]),2,replace=False)
        t1,t2=bynode[a][int(ix[0])],bynode[a][int(ix[1])]
        if len(set(t1)&set(t2))!=1:continue
        bc=list(set(t1)-{a});de=list(set(t2)-{a});rng.shuffle(bc);rng.shuffle(de)
        b,c=bc;d,e=de
        possible=bypair[tuple(sorted((b,d)))]&bypair[tuple(sorted((c,e)))]-{a,b,c,d,e}
        for f in sorted(possible):
            plus,minus=pasch(a,b,c,d,e,f)
            signature=(tuple(sorted(plus)),tuple(sorted(minus)))
            if signature in seen:continue
            if any(H[t]<1 for t in plus):continue
            if mode=='unique_simple' and any(H[t]>0 for t in minus):continue
            checks=delta_invariants(plus,minus)
            nodes=sorted({a,b,c,d,e,f});D=np.zeros_like(F[nodes])
            nodeindex={x:i for i,x in enumerate(nodes)}
            for sign,edges in [(-1,plus),(1,minus)]:
                for u,v,w in edges:
                    D[nodeindex[u],paircol[tuple(sorted((v,w)))]]+=sign
                    D[nodeindex[v],paircol[tuple(sorted((u,w)))]]+=sign
                    D[nodeindex[w],paircol[tuple(sorted((u,v)))]]+=sign
            # Only pairs involving a changed row can change in F F^T.
            base=F[nodes]@F.T
            change=D@F.T
            cross=D@F[nodes].T
            dd=D@D.T
            for i,u in enumerate(nodes):
                for v in range(n):
                    if u==v or M[u,v]!=0:continue
                    pair=tuple(sorted((u,v)));tested_roots.add(pair)
                    change_uv=int(change[i,v])
                    if v in nodeindex:
                        j=nodeindex[v];change_uv+=int(cross[j,i]+dd[i,j])
                    if change_uv:
                        changed_roots.add(pair)
                        if len(witnesses)<10:
                            witnesses.append(dict(root=list(pair),J_before=int(base[i,v]),J_after=int(base[i,v])+change_uv,
                                removed=[list(x) for x in plus],added=[list(x) for x in minus],invariants=checks))
            seen.add(signature)
            if len(seen)>=limit:break
        progress(state='SEARCHING',mode=mode,attempts=attempts,verified_trades=len(seen),
                 tested_missing_roots=len(tested_roots),changed_missing_roots=len(changed_roots),
                 missing_root_population=missing_total)
    return dict(mode=mode,unique_history_groups=len(H),history_event_mass=sum(H.values()),size3_unique_groups=len(triples),
        attempts=attempts,verified_trades=len(seen),trade_limit=limit,missing_root_population=missing_total,
        examined_missing_roots=len(tested_roots),changed_missing_roots=len(changed_roots),
        examined_fraction=len(tested_roots)/max(1,missing_total),changed_fraction_lower_bound=len(changed_roots)/max(1,missing_total),
        conditional_changed_fraction=len(changed_roots)/max(1,len(tested_roots)),witnesses=witnesses,
        search_sampling='fixed-seed random incident-triple proposals; not exhaustive, no unbiased population estimator',
        incidence_updates=operations,F_bytes=F.nbytes,elapsed_seconds=time.monotonic()-START,
        preserves_full_timestamps=False,
        conclusion='REAL_HISTORY_PROJECTION_DISTINCTION_WITNESS' if changed_roots else 'NO_WITNESS_FOUND_NOT_IMPOSSIBILITY_PROOF')


def main(seconds=1200,max_trades=200):
    toy_result=toy()
    history=HERE/'runtime/history.npz'
    # Deliberately never open events.npz: it may contain future/sealed events.
    with np.load(history,allow_pickle=False) as z:
        assert set(z.files)=={'flat_ids','offsets','times'},'HISTORY_ALLOWLIST'
        flat=z['flat_ids'];off=z['offsets'];times=z['times']
    assert len(off)==len(times)+1 and off[0]==0 and off[-1]==len(flat)
    assert np.all(np.diff(off)>=0)
    manifest_path=HERE/'runtime/history_manifest.json'
    manifest=json.loads(manifest_path.read_text(encoding='utf8')) if manifest_path.exists() else {}
    # Input writer guarantees this file contains only the strict 70% timestamp history.
    assert manifest,'HISTORY_MANIFEST_REQUIRED'
    assert len(times)==manifest['events'] and np.all(times<=manifest['cutoff']),'HISTORY_CUTOFF_VIOLATION'
    history_hash=hashlib.sha256(history.read_bytes()).hexdigest()
    assert history_hash==manifest['sha256'],'HISTORY_MANIFEST_HASH_MISMATCH'
    ids=sorted(set(flat.tolist()));remap={u:i for i,u in enumerate(ids)};n=len(ids)
    if n>512:raise RuntimeError('DENSE_INCIDENCE_RESOURCE_GUARD_N512_NO_TRUNCATION')
    H=Counter()
    for lo,hi in zip(off[:-1],off[1:]):
        e=tuple(sorted({remap[int(x)] for x in flat[int(lo):int(hi)]}))
        if len(e)>=2:H[e]+=1
    paircol={p:i for i,p in enumerate(combinations(range(n),2))}
    rng=np.random.RandomState(20261017);deadline=START+seconds;results=[]
    for mode,counter in [('event_multiset',H),('unique_simple',Counter({e:1 for e in H}))]:
        if time.monotonic()>=deadline:
            results.append(dict(mode=mode,state='NOT_EXECUTED_RESOURCE_TIME_LIMIT'));continue
        # Reserve half the global proposal-time budget for each mode.
        mode_deadline=min(deadline,time.monotonic()+max(1,(deadline-time.monotonic())/(2-len(results))))
        try:results.append(search_mode(counter,n,paircol,mode,rng,mode_deadline,max_trades//2))
        except TimeoutError as error:results.append(dict(mode=mode,state='RESOURCE_STOP',error=str(error)))
    out=dict(state='COMPLETE_DIAGNOSTIC_ONLY',seed=20261017,nodes=n,original_node_ids=ids,
        history_sha256=history_hash,history_manifest=manifest,
        history_events=len(times),toy=toy_result,results=results,training=False,test_opened=False,sealed_accessed=False,
        timestamp_scope='history only; trades preserve aggregate projection, not event chronology',
        J_equivalence='J=sum_e,f binom(overlap(e,f),2)=0.5*sum_NHMC_tokens o; not a new overlap mechanism',
        predictive_effect='NOT_TESTED',novelty='NOT_CONFIRMED_HIGH_OVERLAP_RISK',
        stopping='low coverage or no trade cannot justify neural training or renewed closed-family claims')
    write(HERE/'runtime/TRADE_SEARCH_RESULT.json',out)
    progress(state='COMPLETE_DIAGNOSTIC_ONLY',force=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--seconds',type=int,default=1200);parser.add_argument('--max-trades',type=int,default=200);parser.add_argument('--toy-only',action='store_true');args=parser.parse_args()
    assert 1<=args.seconds<=1200 and 2<=args.max_trades<=200
    try:
        if args.toy_only:toy()
        else:main(args.seconds,args.max_trades)
    except Exception as error:
        write(HERE/'runtime/TRADE_FAILURE.json',dict(error=repr(error),traceback=traceback.format_exc(),training=False,sealed_accessed=False));raise
