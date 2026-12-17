"""Exact aggregate-per-timestamp clique decomposition audit; no future reader."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations
import argparse,hashlib,json,os,time,traceback
import numpy as np
HERE=Path(__file__).resolve().parent


def write(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(value,indent=2),encoding='utf8');os.replace(tmp,path)


class ResourceStop(Exception):pass


def solve(M,sizes,deadline,candidate_limit=200000):
    """Only M and size multiset enter candidate generation or search."""
    nodes=sorted({u for pair in M for u in pair})
    sizes=sorted([int(s) for s in sizes if s>=2],reverse=True)
    stats=dict(candidate_count=0,enumeration_states=0,cover_states=0)
    if not sizes:return dict(status='NO_INTERACTION',solutions=[],**stats)
    if len(nodes)>36:return dict(status='UNKNOWN',reason='NODE_UNION_CAP_36',solutions=[],**stats)
    if len(sizes)>3:return dict(status='UNKNOWN',reason='INTERACTION_EVENT_CAP_3',solutions=[],**stats)
    def check():
        if time.monotonic()>deadline:raise ResourceStop('TIME_LIMIT')
        if stats['candidate_count']>candidate_limit:raise ResourceStop('CANDIDATE_LIMIT')
        if stats['enumeration_states']+stats['cover_states']>2000000:raise ResourceStop('SEARCH_STATE_LIMIT')
    # The single-event shortcut derives its members from M, never from truth.
    if len(sizes)==1:
        good=len(nodes)==sizes[0] and len(M)==sizes[0]*(sizes[0]-1)//2 and all(v==1 for v in M.values())
        return dict(status='UNIQUE' if good else 'INCONSISTENT',solutions=[[nodes]] if good else [],**stats)
    neighbors={u:{v for v in nodes if v!=u and M.get(tuple(sorted((u,v))),0)>0} for u in nodes}
    candidates={}
    def enum(prefix,remaining,k,out):
        stats['enumeration_states']+=1;check()
        if len(prefix)==k:
            out.append(tuple(prefix));stats['candidate_count']+=1;check();return
        need=k-len(prefix)
        if len(remaining)<need:return
        for i,u in enumerate(remaining):
            if len(remaining)-i<need:break
            nxt=[v for v in remaining[i+1:] if v in neighbors[u]]
            enum(prefix+[u],nxt,k,out)
    try:
        for size in sorted(set(sizes),reverse=True):
            found=[];enum([],nodes,size,found);candidates[size]=found
        remaining=dict(M);solutions=[]
        def dfs(level,chosen,last_index):
            stats['cover_states']+=1;check()
            if len(solutions)>=2:return
            if level==len(sizes):
                if not any(remaining.values()):solutions.append([list(e) for e in chosen])
                return
            size=sizes[level]
            start=last_index if level and size==sizes[level-1] else 0
            for index in range(start,len(candidates[size])):
                check();edge=candidates[size][index];pairs=list(combinations(edge,2))
                if any(remaining.get(p,0)<1 for p in pairs):continue
                for p in pairs:remaining[p]-=1
                dfs(level+1,chosen+[edge],index)
                for p in pairs:remaining[p]+=1
                if len(solutions)>=2:return
        dfs(0,[],0)
        return dict(status='AMBIGUOUS' if len(solutions)>=2 else ('UNIQUE' if len(solutions)==1 else 'INCONSISTENT'),
                    solutions=solutions,exhausted=len(solutions)<2,**stats)
    except ResourceStop as error:
        return dict(status='UNKNOWN',reason=str(error),solutions=locals().get('solutions',[]),exhausted=False,**stats)


def selftest():
    def project(edges):return Counter(p for e in edges for p in combinations(sorted(e),2))
    a=[(0,1,2),(0,3,4),(1,3,5),(2,4,5)]
    one=solve(project([(0,1,2)]),[3],time.monotonic()+5)
    two=solve(project([(0,1,2),(0,1,3)]),[3,3],time.monotonic()+5)
    duplicate=solve(project([(0,1,2),(0,1,2)]),[3,3],time.monotonic()+5)
    inconsistent=solve(Counter({(0,1):1}),[3,3],time.monotonic()+5)
    assert one['status']==two['status']==duplicate['status']=='UNIQUE'
    assert inconsistent['status']=='INCONSISTENT'
    # Triangle 012 + edges 03,13 versus triangle 013 + edges 02,12.
    ambiguous=solve(project([(0,1,2),(0,3),(1,3)]),[3,2,2],time.monotonic()+5)
    assert ambiguous['status']=='AMBIGUOUS' and len(ambiguous['solutions'])==2
    # K4 has many ways to select one triangle plus three two-node events, but
    # this exceeds the cap: keep resource conservatism explicit.
    capped=solve(project(a),[3]*4,time.monotonic()+5)
    assert capped['status']=='UNKNOWN'
    timeout=solve(project([(0,1,2),(0,1,3)]),[3,3],time.monotonic()-1)
    assert timeout['status']=='UNKNOWN'
    return dict(state='PASS',checks=['single_event','overlapping_events','duplicate_events','inconsistent','two_exact_solutions','event_cap','timeout_never_unique'])


def main(seconds=600,group_seconds=5):
    started=time.monotonic();deadline=started+seconds;last=0.
    source=HERE/'runtime/history85.npz';manifest_path=HERE/'runtime/history85_manifest.json'
    manifest=json.loads(manifest_path.read_text(encoding='utf8'))
    source_hash=hashlib.sha256(source.read_bytes()).hexdigest();assert source_hash==manifest['sha256']
    with np.load(source,allow_pickle=False) as z:
        assert set(z.files)=={'flat_ids','offsets','times'}
        flat=z['flat_ids'];offsets=z['offsets'];times=z['times']
    assert len(offsets)==len(times)+1 and offsets[0]==0 and offsets[-1]==len(flat)
    assert len(times)==manifest['events'] and np.all(times<=manifest['cutoff'])
    groups=defaultdict(list)
    for i,t in enumerate(times):groups[int(t)].append(i)
    rows=[];totals=Counter();event_totals=Counter()
    for timestamp,indices in sorted(groups.items()):
        truth=[tuple(sorted(set(flat[int(offsets[i]):int(offsets[i+1])].tolist()))) for i in indices]
        singles=sum(len(e)==1 for e in truth);empty=sum(len(e)==0 for e in truth)
        interactions=[e for e in truth if len(e)>=2]
        M=Counter(p for e in interactions for p in combinations(e,2));sizes=[len(e) for e in interactions]
        # Solver gets only M and sizes. Truth members are consulted afterward.
        if time.monotonic()>=deadline:
            result=dict(status='UNKNOWN',reason='GLOBAL_TIME_LIMIT',solutions=[])
        elif len(indices)>3:
            result=dict(status='UNKNOWN',reason='TIMESTAMP_EVENT_CAP_3',solutions=[])
        else:result=solve(M,sizes,min(deadline,time.monotonic()+group_seconds))
        if result['status']=='UNIQUE':
            expected=Counter(tuple(e) for e in interactions)
            recovered=Counter(tuple(e) for e in result['solutions'][0])
            assert recovered==expected,'UNIQUE_DECOMPOSITION_TRUTH_MISMATCH'
            result['returned_unique_equals_actual']=True
        result.update(timestamp=timestamp,event_count=len(indices),interaction_event_count=len(interactions),
                      singleton_events=singles,empty_events=empty,pair_visible_nodes=len({v for p in M for v in p}),
                      sizes=sorted(sizes),pair_count=len(M),singleton_members_recoverable_from_pairs=False)
        rows.append(result);totals[result['status']]+=1;event_totals[result['status']]+=len(interactions)
        if time.monotonic()-last>=5:
            write(HERE/'runtime/COLLISION_PROGRESS.json',dict(state='RUNNING',groups_done=len(rows),groups_total=len(groups),
                group_status_counts=dict(totals),elapsed_seconds=time.monotonic()-started,pid=os.getpid(),training=False,sealed_accessed=False));last=time.monotonic()
    out=dict(state='COMPLETE_DIAGNOSTIC_ONLY',selftest=selftest(),source_sha256=source_hash,history_manifest=manifest,
        operator='full timestamp-indexed weighted pair counts plus original event-size multiset per timestamp; stronger than aggregate M',
        candidate_generation='all size-compatible cliques of positive supplied M; actual members never supplied to solver',
        uniqueness='UNIQUE only after exhaustive one-solution exact-cover search, ignoring event permutations; two solutions=>AMBIGUOUS; caps=>UNKNOWN',
        source_events=len(times),timestamp_groups=len(groups),group_status_counts=dict(totals),interaction_event_status_counts=dict(event_totals),
        singleton_events=sum(row['singleton_events'] for row in rows),empty_events=sum(row['empty_events'] for row in rows),
        singleton_scope='pair projection cannot recover singleton membership; singleton ambiguity is not evidence of interaction mechanism',
        rows=rows,elapsed_seconds=time.monotonic()-started,test_opened=False,sealed_accessed=False,training=False,novelty='NOT_CLAIMED')
    write(HERE/'runtime/COLLISION_RECONSTRUCTION.json',out)
    write(HERE/'runtime/COLLISION_PROGRESS.json',dict(state='COMPLETE_DIAGNOSTIC_ONLY',groups_done=len(rows),groups_total=len(groups),elapsed_seconds=time.monotonic()-started))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--seconds',type=int,default=600);parser.add_argument('--group-seconds',type=int,default=5);parser.add_argument('--selftest',action='store_true');args=parser.parse_args()
    assert 1<=args.seconds<=600 and 1<=args.group_seconds<=5
    try:
        if args.selftest:print(json.dumps(selftest()))
        else:main(args.seconds,args.group_seconds)
    except Exception as error:
        write(HERE/'runtime/COLLISION_FAILURE.json',dict(error=repr(error),traceback=traceback.format_exc(),training=False,sealed_accessed=False));raise
