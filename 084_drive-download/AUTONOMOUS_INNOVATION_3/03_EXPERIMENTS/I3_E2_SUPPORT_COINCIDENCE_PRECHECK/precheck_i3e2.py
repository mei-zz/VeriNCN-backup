"""Label-blind precheck for cross-support star-incidence concordance (I3-E2)."""
import hashlib, json, itertools, math, random, time, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
RUN = Path(__file__).resolve().parent
V34 = ROOT / 'result/innovation_strengthening/V34A_RHSPE_STRUCTURAL_NECESSITY'
PROTO = V34 / '00_PROTOCOL'
FEATURES = V34 / '02_FEATURES'
DATASETS = {'cora':2708,'pubmed':19717,'citeseer':3327}
SPLITS = ('discovery','confirmation')
CONTROL_SAMPLE_MAX = 256
SWITCH_ATTEMPTS = 200
SWITCH_ACCEPTS = 16
RESEARCH_SEED = 'I3-E2-20261009-v1'
sys.path.insert(0,str(RUN.parent/'I3_A_SUPPORT_PARTITION_REAL_PRECHECK'))
from audit_support_partition_real import build_adj, pair_group_tokens, projection_counts, encode_groups, signature_bytes, sha_array
sys.path.insert(0,str(RUN.parent/'I3_E1_BRANCH_DISJOINT_PRECHECK'))
from precheck_i3e1 import pair_features, feature_signature


def support_rows(adj, degree, u, v):
    target = v in adj[u]
    nu,nv,shared,_,_ = projection_counts(adj,u,v)
    rows_u=[]; rows_v=[]
    for w in shared:
        cu=set(); cv=set()
        if w in nu: cu.add(u)
        if u in adj[w]: cu.add(w)
        cu.update(nu.intersection(adj[w]))
        if w in nv: cv.add(v)
        if v in adj[w]: cv.add(w)
        cv.update(nv.intersection(adj[w]))
        cu.discard(v); cv.discard(u)
        cu={c for c in cu if degree[c]+1-int(target and c in (u,v))>1}
        cv={c for c in cv if degree[c]+1-int(target and c in (u,v))>1}
        rows_u.append(cu); rows_v.append(cv)
    return shared,rows_u,rows_v


def q_vector(rows):
    return [len(rows[i].intersection(rows[j])) for i,j in itertools.combinations(range(len(rows)),2)]


def csic(rows_u,rows_v):
    qu=q_vector(rows_u); qv=q_vector(rows_v)
    return sum(a*b for a,b in zip(qu,qv)),qu,qv


def control_signature(adj,ecdf,u,v):
    f=pair_group_tokens(adj,ecdf,u,v)
    g=pair_features(adj,u,v,with_p4=True)
    fs=feature_signature(g,include_p4=True)
    # Rational PBD values and exact branch/C4/P4 controls are included.
    extra=(fs,tuple(g['branch_degree_signature']),int(g['p4']),int(g['c4']))
    return signature_bytes(f)+encode_groups(f['groups'])+repr(extra).encode('ascii')


def switch_matrix(rows, seed, attempts=SWITCH_ATTEMPTS, target=SWITCH_ACCEPTS):
    rows=[set(r) for r in rows]
    if len(rows)<2 or len(set(c for r in rows for c in r))<2:
        return rows,0
    rng=random.Random(seed)
    accepted=0
    for _ in range(attempts):
        i,j=rng.sample(range(len(rows)),2)
        if not rows[i] or not rows[j]: continue
        a=rng.choice(tuple(rows[i])); b=rng.choice(tuple(rows[j]))
        if a==b or b in rows[i] or a in rows[j]: continue
        rows[i].remove(a); rows[j].remove(b)
        rows[i].add(b); rows[j].add(a)
        accepted+=1
        if accepted>=target: break
    return rows,accepted


def degree_pairs(rows):
    col=defaultdict(int)
    for row in rows:
        for c in row: col[c]+=1
    return tuple(sorted(len(r) for r in rows)),tuple(sorted(col.values()))


def sha(b): return hashlib.sha256(b).hexdigest()

def sha_file(path):
    h=hashlib.sha256()
    with open(str(path),'rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()


def run():
    run_start=time.time()
    report={'state':'RUNNING','idea_id':'I3-E2','test_data_used':False,'labels_loaded_or_used':False,
            'historical_test_accessed':False,'operator':'CSIC=sum_{s<t}|C_u(s) intersect C_u(t)|*|C_v(s) intersect C_v(t)|',
            'source':'V34A inner_train and discovery/confirmation keys.npy + support_count.npy only',
            'datasets':{},'gates':{'toy_or_real_exact_control_collision':False,'nonzero_at_least_5pct_both_splits':False,
            'conditional_variation_at_least_0_5pct_both_splits':False,'rewire_power_pass':False,'invariance_integrity_pass':True}}
    for ds,n in DATASETS.items():
        t0=time.time()
        manifest=json.loads((PROTO/(ds+'_SPLIT_MANIFEST.json')).read_text(encoding='utf-8'))
        with np.load(str(PROTO/(ds+'_split_ids.npz')),allow_pickle=False) as z:
            if 'train_pos' not in z.files or any(('test' in k.lower() or 'valid' in k.lower()) for k in z.files):
                raise RuntimeError('unsafe split package')
            edges=np.array(z['train_pos'],copy=True)
        if sha_array(edges)!=manifest['inner_train_hash']:
            raise RuntimeError(ds+' inner-train graph hash mismatch')
        adj=build_adj(n,edges); degree=np.asarray([len(x) for x in adj],dtype=np.int64)
        ecdf=np.sort(degree[degree>0]+1)
        dres={}
        for split in SPLITS:
            cache=FEATURES/ds/split
            if 'test' in str(cache).lower(): raise RuntimeError('test path forbidden')
            meta=json.loads((cache/'metadata.json').read_text(encoding='utf-8'))
            keys_path=cache/'keys.npy'; sc_path=cache/'support_count.npy'
            if meta['files']['keys.npy']!=sha_file(keys_path) or meta['files']['support_count.npy']!=sha_file(sc_path):
                raise RuntimeError(ds+'/'+split+' candidate cache hash mismatch')
            keys=np.load(str(keys_path),mmap_mode='r',allow_pickle=False)
            sc=np.load(str(sc_path),mmap_mode='r',allow_pickle=False)
            if len(keys)!=len(sc) or len(keys)!=meta['candidate_count']:
                raise RuntimeError(ds+'/'+split+' cache count mismatch')
            eligible=[i for i,x in enumerate(sc) if int(x)>=2]
            sample=sorted(eligible,key=lambda i:hashlib.sha256((ds+'|'+split+'|'+str(int(keys[i])).encode('ascii').hex()).encode('ascii')).digest())[:12]
            for i in sample:
                u,v=divmod(int(keys[i]),n)
                f=pair_group_tokens(adj,ecdf,u,v)
                if f['support_count']!=int(sc[i]): raise AssertionError('support count cache mismatch')
                rev=pair_group_tokens(adj,ecdf,v,u)
                if (f['flat'],f['groups'],f['support_count'])!=(rev['flat'],rev['groups'],rev['support_count']):
                    raise AssertionError('R-HSPE endpoint-swap mismatch')
                s,ru,rv=support_rows(adj,degree,u,v)
                sr,ru2,rv2=support_rows(adj,degree,v,u)
                val=csic(ru,rv)[0]; valr=csic(ru2,rv2)[0]
                if s!=sr or val!=valr: raise AssertionError('CSIC endpoint-swap mismatch')
            bucket=defaultdict(lambda:{'count':0,'values':set(),'first':None})
            vals=[]; nonzero=0; changed=0; tokenchecks=0; feature_rows=[]
            for i in eligible:
                key=int(keys[i]); u,v=divmod(key,n)
                f=pair_group_tokens(adj,ecdf,u,v)
                s,ru,rv=support_rows(adj,degree,u,v)
                if len(s)!=int(sc[i]): raise AssertionError('support count mismatch')
                F,qu,qv=csic(ru,rv)
                if F<0 or not isinstance(F,int): raise AssertionError('invalid CSIC')
                if F>0: nonzero+=1
                sig=control_signature(adj,ecdf,u,v)
                b=bucket[sig]; b['count']+=1; b['values'].add(F)
                if b['first'] is None: b['first']={'key':key,'F':F,'support_count':len(s)}
                vals.append(F); feature_rows.append((key,F,ru,rv,sig))
            informative_contexts=sum(b['count'] for b in bucket.values() if len(b['values'])>1)
            informative_buckets=sum(1 for b in bucket.values() if len(b['values'])>1)
            # Bounded, deterministic degree-preserving incidence-switch audit among nonzero contexts.
            eligible_nonzero=[x for x in feature_rows if x[1]>0]
            eligible_nonzero.sort(key=lambda x:hashlib.sha256((ds+'|'+split+'|rewire|'+str(x[0])).encode('ascii')).digest())
            sample_controls=eligible_nonzero[:CONTROL_SAMPLE_MAX]
            changed_controls=0; valid_controls=0; accepted_total=0
            for key,F,ru,rv,sig in sample_controls:
                before_u=degree_pairs(ru); before_v=degree_pairs(rv)
                rvw,acc=switch_matrix(rv,key ^ 0xE2)
                accepted_total+=acc
                if acc<=0: continue
                if degree_pairs(ru)!=before_u or degree_pairs(rvw)!=before_v:
                    raise AssertionError('incidence switch failed degree preservation')
                Fr=csic(ru,rvw)[0]
                valid_controls+=1
                if Fr!=F: changed_controls+=1
            # Cache-token exactness is sampled as a secondary provenance check.
            if sample:
                import sys as _sys
                _sys.path.insert(0,str(RUN.parent/'I3_A_SUPPORT_PARTITION_REAL_PRECHECK'))
                from audit_support_partition_real import direct_cached_row,feature_rows_float32
                for i in sample[:4]:
                    u,v=divmod(int(keys[i]),n); f=pair_group_tokens(adj,ecdf,u,v)
                    direct=direct_cached_row(cache,int(keys[i])); rebuilt=feature_rows_float32(f,len(ecdf))
                    if direct!=rebuilt: raise AssertionError('cached graph token mismatch')
                    tokenchecks+=1
            dres[split]={'candidate_count':len(keys),'support_ge2_count':len(eligible),
                'support_ge2_fraction':len(eligible)/max(1,len(keys)),'CSIC_nonzero_count':nonzero,
                'CSIC_nonzero_fraction_all_candidates':nonzero/max(1,len(keys)),
                'CSIC_nonzero_fraction_support_ge2':nonzero/max(1,len(eligible)),
                'exact_control_signature_buckets':len(bucket),'exact_control_buckets_with_CSIC_variation':informative_buckets,
                'candidate_contexts_in_variation_buckets':informative_contexts,
                'fraction_all_candidates_in_variation_buckets':informative_contexts/max(1,len(keys)),
                'fraction_support_ge2_in_variation_buckets':informative_contexts/max(1,len(eligible)),
                'CSIC_value_quantiles_support_ge2':np.quantile(np.asarray(vals,dtype=np.float64),[0,.5,.9,.99,1]).tolist() if vals else [],
                'degree_preserving_incidence_switch_sampled_nonzero':len(sample_controls),
                'degree_preserving_incidence_switch_eligible':valid_controls,
                'degree_preserving_incidence_switches_accepted':accepted_total,
                'CSIC_changed_after_switch':changed_controls,
                'CSIC_change_rate_among_eligible_switches':changed_controls/max(1,valid_controls),
                'sampled_exact_token_reconstructions':tokenchecks,
                'source_candidate_ids_sha256':sha(np.asarray(keys,dtype=np.int64).tobytes()),
                'source_support_count_sha256':sha(np.asarray(sc,dtype=np.int64).tobytes()),
                'inner_train_hash_verified':True,'inner_train_edge_count':len(edges),
                'candidate_keys_file_hash_verified':True,'support_count_file_hash_verified':True}
            del bucket,vals,feature_rows
        report['datasets'][ds]=dres
        print('I3E2_DATASET_COMPLETE',ds,flush=True)
    # Apply frozen gates at dataset level; exact toy not found yet, so training remains ineligible regardless.
    nonzero_gate=False; conditional_gate=False; rewire_gate=False; real_collision=False
    for ds,d in report['datasets'].items():
        if any(d[s]['exact_control_buckets_with_CSIC_variation']>0 for s in SPLITS): real_collision=True
        if all(d[s]['CSIC_nonzero_fraction_all_candidates']>=0.05 for s in SPLITS): nonzero_gate=True
        if all(d[s]['fraction_all_candidates_in_variation_buckets']>=0.005 for s in SPLITS): conditional_gate=True
        if all(d[s]['degree_preserving_incidence_switch_eligible']>=32 and d[s]['CSIC_change_rate_among_eligible_switches']>=0.5 for s in SPLITS): rewire_gate=True
    report['gates']['toy_or_real_exact_control_collision']=real_collision
    report['gates']['nonzero_at_least_5pct_both_splits']=nonzero_gate
    report['gates']['conditional_variation_at_least_0_5pct_both_splits']=conditional_gate
    report['gates']['rewire_power_pass']=rewire_gate
    report['state']='COMPLETE_NO_TRAINING'
    report['elapsed_seconds_total']=time.time()-run_start
    out=RUN/'I3_E2_REAL_PRECHECK.json'
    tmp=RUN/'I3_E2_REAL_PRECHECK.json.tmp'; tmp.write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8'); tmp.replace(out)
    print(json.dumps({'state':report['state'],'gates':report['gates'],'datasets':list(report['datasets'])},indent=2))

if __name__=='__main__': run()
