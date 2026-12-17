"""Label-blind structural precheck for I3-E1.

Uses only the prospective V34A train/discovery/confirmation pair-ID cache and
its inner-training graph. It never opens historical test members or labels.
Compatible with the server's Python 3.6 environment.
"""
from __future__ import print_function
import csv
import hashlib
import itertools
import json
import math
import random
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
RUN = Path(__file__).resolve().parent
V34 = ROOT / 'result/innovation_strengthening/V34A_RHSPE_STRUCTURAL_NECESSITY'
PROTO = V34 / '00_PROTOCOL'
DATASETS = {'cora': 2708, 'pubmed': 19717, 'citeseer': 3327}
P4_SAMPLE_MAX = 5000
REWIRE_SAMPLE_MAX = 200
REWIRE_PROPOSALS = 160
REWIRE_ACCEPTS = 24
RESEARCH_SEED = 'I3-E1-20261009-v1'


def sha_array(a):
    a = np.ascontiguousarray(a)
    h = hashlib.sha256()
    h.update(str(a.dtype).encode('ascii'))
    h.update(np.asarray(a.shape, dtype=np.int64).tobytes())
    h.update(a.tobytes())
    return h.hexdigest()


def canonical_pairs(a, n):
    a = np.asarray(a, dtype=np.int64).reshape(-1, 2)
    a = np.sort(a, axis=1)
    if len(a) and (np.any(a[:, 0] < 0) or np.any(a[:, 1] >= n) or np.any(a[:, 0] == a[:, 1])):
        raise ValueError('invalid candidate pair')
    return a


def pair_key(pair, n):
    return int(pair[0]) * int(n) + int(pair[1])


def build_adj(n, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        u, v = int(u), int(v)
        if u == v or v in adj[u]:
            raise ValueError('self-loop or duplicate edge')
        adj[u].add(v)
        adj[v].add(u)
    return adj


def max_matching(rows):
    nr = 0
    for r in rows:
        if r:
            nr = max(nr, max(r) + 1)
    match = [-1] * nr

    def augment(i, seen):
        for j in rows[i]:
            if j in seen:
                continue
            seen.add(j)
            if match[j] < 0 or augment(match[j], seen):
                match[j] = i
                return True
        return False

    return sum(1 for i in range(len(rows)) if augment(i, set()))


def brute_matching(rows, nr):
    best = [0]

    def visit(i, used, count):
        if i == len(rows):
            if count > best[0]:
                best[0] = count
            return
        visit(i + 1, used, count)
        for j in rows[i]:
            if j not in used:
                used.add(j)
                visit(i + 1, used, count + 1)
                used.remove(j)

    visit(0, set(), 0)
    return best[0]


def count_c4(rows, nr):
    total = 0
    for i, k in itertools.combinations(range(len(rows)), 2):
        common = 0
        for j in range(nr):
            if j in rows[i] and j in rows[k]:
                common += 1
        total += common * (common - 1) // 2
    return total


def p4_simple(adj, u, v):
    # Candidate edge is implicitly masked: the four-step path is simple, so
    # revisiting either endpoint cannot use that edge as an internal shortcut.
    total = 0
    for a in adj[u]:
        if a == v:
            continue
        for b in adj[a]:
            if b == u or b == v or b == a:
                continue
            for c in adj[b]:
                if c == u or c == v or c == a or c == b:
                    continue
                if v in adj[c]:
                    total += 1
    return total


def pair_features(adj, u, v, with_p4=False):
    # Exact target-edge masking, endpoint-swap invariant statistics.
    nu = set(adj[u])
    nv = set(adj[v])
    nu.discard(v)
    nv.discard(u)
    common = nu.intersection(nv)
    left = sorted(nu.difference(common))
    right = sorted(nv.difference(common))
    rid = dict((node, i) for i, node in enumerate(right))
    rows = []
    for a in left:
        rows.append([rid[b] for b in right if b in adj[a]])
    rowdeg = [len(x) for x in rows]
    coldeg = [sum(1 for row in rows if j in row) for j in range(len(right))]
    m = max_matching(rows)
    c4 = count_c4(rows, len(right))

    cu = dict((a, 0) for a in nu)
    cv = dict((b, 0) for b in nv)
    p3 = 0
    for a in nu:
        for b in nv:
            if a != b and b in adj[a]:
                cu[a] += 1
                cv[b] += 1
                p3 += 1
    den_u = sum(x * x for x in cu.values())
    den_v = sum(x * x for x in cv.values())
    num = p3 * p3
    du = 0.0 if p3 == 0 else float(num) / den_u
    dv = 0.0 if p3 == 0 else float(num) / den_v
    # Exact rational forms make conditional matching buckets deterministic.
    frac_u = (0, 1) if p3 == 0 else (num // math.gcd(num, den_u), den_u // math.gcd(num, den_u))
    frac_v = (0, 1) if p3 == 0 else (num // math.gcd(num, den_v), den_v // math.gcd(num, den_v))
    branch_a = tuple(sorted(rowdeg))
    branch_b = tuple(sorted(coldeg))
    branch_sig = min((branch_a, branch_b), (branch_b, branch_a))
    degpair = tuple(sorted((len(nu), len(nv))))
    p4 = p4_simple(adj, u, v) if with_p4 else None
    return {
        'u': int(u), 'v': int(v), 'degree_u': len(nu), 'degree_v': len(nv),
        'degree_pair_lo': degpair[0], 'degree_pair_hi': degpair[1],
        'cn': len(common), 'p3': p3, 'p4': p4, 'du': du, 'dv': dv,
        'du_num': frac_u[0], 'du_den': frac_u[1], 'dv_num': frac_v[0], 'dv_den': frac_v[1],
        'left_branch_degrees': branch_a, 'right_branch_degrees': branch_b,
        'branch_degree_signature': branch_sig, 'exclusive_p3': sum(rowdeg),
        'c4': c4, 'matching': m, 'matching_gap': sum(rowdeg) - m,
        'left_size': len(left), 'right_size': len(right),
        'rows': rows,
    }


def feature_signature(f, include_p4=False):
    pbd = tuple(sorted(((f['du_num'], f['du_den']), (f['dv_num'], f['dv_den']))))
    result = (f['degree_pair_lo'], f['degree_pair_hi'], f['cn'], f['p3'], pbd,
              f['branch_degree_signature'], f['c4'])
    if include_p4:
        result += (f['p4'],)
    return result


def make_toy():
    # Same 16-node graph contains two disconnected candidate gadgets.
    # The exclusive-neighborhood bipartite graphs are masks 78 and 85.
    n = 16
    edges = []
    pairs = [(0, 1, 2, 5, 78), (8, 9, 10, 13, 85)]
    for u, v, l0, r0, mask in pairs:
        left = [l0, l0 + 1, l0 + 2]
        right = [r0, r0 + 1, r0 + 2]
        edges.extend((u, a) for a in left)
        edges.extend((v, b) for b in right)
        for bit in range(9):
            if (mask >> bit) & 1:
                i, j = divmod(bit, 3)
                edges.append((left[i], right[j]))
    return n, edges, [(0, 1), (8, 9)]


def run_toy_tests():
    n, edges, queries = make_toy()
    adj = build_adj(n, edges)
    f0 = pair_features(adj, *queries[0], with_p4=True)
    f1 = pair_features(adj, *queries[1], with_p4=True)
    assert f0['matching'] == 2 and f1['matching'] == 3
    assert feature_signature(f0, True) == feature_signature(f1, True)
    assert f0['p3'] == f1['p3'] == 4
    assert abs(f0['du'] - 8.0 / 3.0) < 1e-12 and abs(f0['dv'] - 8.0 / 3.0) < 1e-12
    assert f0['c4'] == f1['c4'] == 0 and f0['p4'] == f1['p4'] == 0
    assert f0['matching'] == brute_matching(f0['rows'], f0['right_size'])
    assert f1['matching'] == brute_matching(f1['rows'], f1['right_size'])
    swapped = pair_features(adj, queries[0][1], queries[0][0], with_p4=True)
    assert feature_signature(swapped, True) == feature_signature(f0, True)
    assert swapped['matching'] == f0['matching']

    # Target masking: insert the target edge and ensure the masked feature stays equal.
    aug_edges = list(edges) + [queries[0]]
    adj_aug = build_adj(n, aug_edges)
    masked = pair_features(adj_aug, *queries[0], with_p4=True)
    assert feature_signature(masked, True) == feature_signature(f0, True)
    assert masked['matching'] == f0['matching']

    # Node relabeling invariance.
    perm = list(range(n))
    random.Random(311009).shuffle(perm)
    rel_edges = [(perm[a], perm[b]) for a, b in edges]
    rel_adj = build_adj(n, rel_edges)
    for q, f in zip(queries, (f0, f1)):
        g = pair_features(rel_adj, perm[q[0]], perm[q[1]], with_p4=True)
        assert feature_signature(g, True) == feature_signature(f, True)
        assert g['matching'] == f['matching']

    # Independent brute-force path enumeration checks P3/P4 and no target leakage.
    def brute_paths(adj0, u, v, length):
        out = []
        def visit(path):
            if len(path) == length + 1:
                if path[-1] == v:
                    out.append(tuple(path))
                return
            for w in adj0[path[-1]]:
                if w in path:
                    continue
                if {path[-1], w} == {u, v}:
                    continue
                visit(path + [w])
        visit([u])
        return out
    for u, v in queries:
        f = pair_features(adj, u, v, with_p4=True)
        assert len(brute_paths(adj, u, v, 3)) == f['p3']
        assert len(brute_paths(adj, u, v, 4)) == f['p4']
    return {
        'state': 'PASS', 'graph_nodes': n, 'candidate_pairs': [list(x) for x in queries],
        'same_graph_counterexample': True, 'matching_ranks': [f0['matching'], f1['matching']],
        'matched_simple_signature': {
            'endpoint_degrees': [3, 3], 'cn': 0, 'simple_p3': 4, 'simple_p4': 0,
            'pbd': [8.0/3.0, 8.0/3.0], 'left_branch_degree_multiset': [1,1,2],
            'right_branch_degree_multiset': [1,1,2], 'c4': 0
        },
        'tests': ['maximum matching vs exhaustive matching', 'P3/P4 vs brute-force simple path DFS',
                  'endpoint-swap invariance', 'node-relabeling invariance', 'target-edge masking'],
        'test_data_used': False, 'labels_used': False
    }


def candidate_pools(npz):
    # Pair IDs are concatenated and class membership discarded before features
    # are computed. No y/label member exists in this prospective split package.
    train = np.concatenate((npz['train_pos'].reshape(-1, 2), npz['train_neg_seed0'].reshape(-1, 2)), axis=0)
    discovery = np.concatenate((npz['discovery_pos'].reshape(-1, 2), npz['discovery_neg'].reshape(-1, 2)), axis=0)
    confirmation = np.concatenate((npz['confirmation_pos'].reshape(-1, 2), npz['confirmation_neg'].reshape(-1, 2)), axis=0)
    return {'train': train, 'discovery': discovery, 'confirmation': confirmation}


def stable_hash(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


def exact_pair_pool(a, n):
    a = canonical_pairs(a, n)
    out = sorted(set((int(u), int(v)) for u, v in a))
    return out


def pearson(xs, ys):
    x = np.asarray(xs, dtype=np.float64)
    y = np.asarray(ys, dtype=np.float64)
    if len(x) < 2 or np.std(x) == 0 or np.std(y) == 0:
        return None
    return float(np.corrcoef(x, y)[0, 1])


def bucket_identifiability(rows, include_p4=False):
    buckets = defaultdict(set)
    counts = defaultdict(int)
    for f in rows:
        key = feature_signature(f, include_p4)
        buckets[key].add(f['matching'])
        counts[key] += 1
    informative = [k for k, vals in buckets.items() if len(vals) > 1]
    informative_contexts = sum(counts[k] for k in informative)
    return {
        'summary_definition': 'sorted endpoint degree pair, CN, exact simple P3, exact rational PBD pair, unordered left/right exclusive branch-degree multisets, C4' + (', exact simple P4' if include_p4 else ''),
        'signature_bucket_count': len(buckets), 'buckets_with_multiple_matching_ranks': len(informative),
        'contexts_in_informative_buckets': informative_contexts,
        'fraction_contexts_in_informative_buckets': float(informative_contexts) / max(1, len(rows)),
        'max_matching_ranks_per_signature': max([len(x) for x in buckets.values()] or [0]),
    }


def c4_preserving_rewire(adj, u, v, base, proposals=REWIRE_PROPOSALS, accept_goal=REWIRE_ACCEPTS, seed=1):
    nu = set(adj[u]); nv = set(adj[v]); nu.discard(v); nv.discard(u)
    common = nu.intersection(nv)
    left = sorted(nu.difference(common)); right = sorted(nv.difference(common))
    rid = dict((node, j) for j, node in enumerate(right))
    rows = [[rid[b] for b in right if b in adj[a]] for a in left]
    edges = [(i, j) for i, row in enumerate(rows) for j in row]
    original = list(edges)
    base_m = base['matching']; base_c4 = base['c4']; base_p4 = base['p4']
    if len(edges) < 2:
        return {'eligible': False, 'accepted_swaps': 0, 'matching_changed': False}
    rng = random.Random(seed)
    accepted = []
    tries = 0
    while tries < proposals and len(accepted) < accept_goal:
        tries += 1
        e1, e2 = rng.sample(edges, 2)
        a, b = e1; c, d = e2
        if a == c or b == d:
            continue
        n1 = (a, d); n2 = (c, b)
        if n1 in edges or n2 in edges or n1 == n2:
            continue
        # Mutate only the selected branch-graph edges in the read-only base graph;
        # every change is logged and rolled back before the next candidate.
        x1, y1 = left[a], right[b]
        x2, y2 = left[c], right[d]
        xx1, yy1 = left[a], right[d]
        xx2, yy2 = left[c], right[b]
        adj[x1].remove(y1); adj[y1].remove(x1)
        adj[x2].remove(y2); adj[y2].remove(x2)
        adj[xx1].add(yy1); adj[yy1].add(xx1)
        adj[xx2].add(yy2); adj[yy2].add(xx2)
        trial_edges = [x for x in edges if x != e1 and x != e2] + [n1, n2]
        trial_rows = [[] for _ in left]
        for i, j in trial_edges:
            trial_rows[i].append(j)
        trial_c4 = count_c4(trial_rows, len(right))
        trial_p4 = p4_simple(adj, u, v)
        if trial_c4 == base_c4 and trial_p4 == base_p4:
            edges = trial_edges
            rows = trial_rows
            accepted.append((x1, y1, x2, y2, xx1, yy1, xx2, yy2, e1, e2, n1, n2))
        else:
            adj[xx1].remove(yy1); adj[yy1].remove(xx1)
            adj[xx2].remove(yy2); adj[yy2].remove(xx2)
            adj[x1].add(y1); adj[y1].add(x1)
            adj[x2].add(y2); adj[y2].add(x2)
    trial_m = max_matching(rows)
    # Roll back accepted changes in reverse order.
    for item in reversed(accepted):
        x1, y1, x2, y2, xx1, yy1, xx2, yy2, e1, e2, n1, n2 = item
        adj[xx1].remove(yy1); adj[yy1].remove(xx1)
        adj[xx2].remove(yy2); adj[yy2].remove(xx2)
        adj[x1].add(y1); adj[y1].add(x1)
        adj[x2].add(y2); adj[y2].add(x2)
    if rows and original:
        # Verify exact source graph restoration at the operator boundary.
        check = pair_features(adj, u, v, with_p4=True)
        if check['matching'] != base_m or check['c4'] != base_c4 or check['p4'] != base_p4:
            raise AssertionError('rewire rollback / summary preservation failed')
    return {
        'eligible': True, 'attempts': tries, 'accepted_swaps': len(accepted),
        'matching_before': base_m, 'matching_after': trial_m,
        'matching_changed': trial_m != base_m,
        'p3_pbd_branch_degrees_c4_p4_preserved': True,
    }


def summarize(rows):
    if not rows:
        return {'candidate_count': 0}
    ms = np.asarray([f['matching'] for f in rows], dtype=np.float64)
    p3 = np.asarray([f['p3'] for f in rows], dtype=np.float64)
    c4 = np.asarray([f['c4'] for f in rows], dtype=np.float64)
    excl = np.asarray([f['exclusive_p3'] for f in rows], dtype=np.float64)
    meanpbd = np.asarray([(f['du'] + f['dv'])/2.0 for f in rows], dtype=np.float64)
    return {
        'candidate_count': int(len(rows)),
        'matching_nonzero_fraction': float(np.mean(ms > 0)),
        'matching_ge_2_fraction': float(np.mean(ms >= 2)),
        'matching_unique_values': sorted(set(int(x) for x in ms.tolist())),
        'matching_quantiles_0_25_50_75_90_95_99_100': [float(x) for x in np.quantile(ms, [0,.25,.5,.75,.9,.95,.99,1])],
        'exclusive_three_hop_edge_nonzero_fraction': float(np.mean(excl > 0)),
        'c4_nonzero_fraction': float(np.mean(c4 > 0)),
        'pearson_matching_vs_p3': pearson(ms, p3),
        'pearson_matching_vs_pbd_mean': pearson(ms, meanpbd),
        'pearson_matching_vs_c4': pearson(ms, c4),
        'pearson_matching_vs_exclusive_p3': pearson(ms, excl),
        'low_order_exact_identifiability': bucket_identifiability(rows, include_p4=False),
    }


def run():
    RUN.mkdir(parents=True, exist_ok=True)
    toy = run_toy_tests()
    with open(RUN / 'TOY_TESTS.json', 'w', encoding='utf-8') as f:
        json.dump(toy, f, indent=2, ensure_ascii=False)
    all_report = {'state': 'RUNNING', 'idea_id': 'I3-E1', 'seed': RESEARCH_SEED,
                  'test_data_used': False, 'labels_used_for_features_or_controls': False,
                  'historical_test_accessed': False, 'datasets': {}, 'toy': toy,
                  'sampling': {'p4_max_per_population': P4_SAMPLE_MAX,
                               'rewire_max_per_population': REWIRE_SAMPLE_MAX,
                               'rewire_proposals': REWIRE_PROPOSALS, 'rewire_accept_goal': REWIRE_ACCEPTS,
                               'candidate_sampling': 'Deterministic hash ordering over pooled train/discovery/confirmation pair IDs; positive/negative class assignment discarded before feature construction.'}}
    feature_csv = RUN / 'FEATURES_BY_CANDIDATE.csv'
    with open(feature_csv, 'w', newline='', encoding='utf-8') as cf:
        writer = csv.writer(cf)
        writer.writerow(['dataset','population','u','v','degree_u_masked','degree_v_masked','cn','p3_simple','du_num','du_den','dv_num','dv_den','exclusive_p3','c4','matching_rank','matching_gap','left_branch_degrees','right_branch_degrees'])
        for ds, n in DATASETS.items():
            t0 = time.time()
            sid = PROTO / (ds + '_split_ids.npz')
            manifest = json.loads((PROTO / (ds + '_SPLIT_MANIFEST.json')).read_text(encoding='utf-8'))
            with np.load(str(sid), allow_pickle=False) as z:
                names = list(z.files)
                if any('test' in x.lower() or 'valid' in x.lower() for x in names):
                    raise RuntimeError('forbidden split member in prospective package')
                required = ['train_pos','train_neg_seed0','discovery_pos','discovery_neg','confirmation_pos','confirmation_neg']
                if any(x not in names for x in required):
                    raise RuntimeError('prospective split IDs incomplete')
                raw = dict((x, np.array(z[x], copy=True)) for x in required)
            if sha_array(raw['train_pos']) != manifest['inner_train_hash']:
                raise RuntimeError(ds + ' inner training graph hash mismatch')
            if sha_array(raw['discovery_pos']) != manifest['discovery_positive_hash']:
                raise RuntimeError(ds + ' discovery candidate hash mismatch')
            if sha_array(raw['confirmation_pos']) != manifest['confirmation_positive_hash']:
                raise RuntimeError(ds + ' confirmation candidate hash mismatch')
            adj = build_adj(n, raw['train_pos'])
            pools = candidate_pools(raw)
            population_report = {}
            for split, pair_array in pools.items():
                pairs = exact_pair_pool(pair_array, n)
                rows = []
                for u, v in pairs:
                    f = pair_features(adj, u, v, with_p4=False)
                    f['dataset'] = ds; f['population'] = split
                    rows.append(f)
                    writer.writerow([ds,split,u,v,f['degree_u'],f['degree_v'],f['cn'],f['p3'],f['du_num'],f['du_den'],f['dv_num'],f['dv_den'],f['exclusive_p3'],f['c4'],f['matching'],f['matching_gap'],json.dumps(f['left_branch_degrees']),json.dumps(f['right_branch_degrees'])])
                sm = summarize(rows)

                ranked = sorted(pairs, key=lambda p: stable_hash(RESEARCH_SEED+'|p4|'+ds+'|'+split+'|'+str(pair_key(p,n))))[:P4_SAMPLE_MAX]
                p4_rows = []
                lookup = dict((pair_key((f['u'],f['v']),n), f) for f in rows)
                for u, v in ranked:
                    f0 = lookup[pair_key((u,v),n)]
                    f = pair_features(adj,u,v,with_p4=True)
                    p4_rows.append(f)
                    f0['p4'] = f['p4']
                p4_cond = bucket_identifiability(p4_rows, include_p4=True)

                rw_pairs = sorted(pairs, key=lambda p: stable_hash(RESEARCH_SEED+'|rewire|'+ds+'|'+split+'|'+str(pair_key(p,n))))[:REWIRE_SAMPLE_MAX]
                rewires = []
                for u,v in rw_pairs:
                    base = pair_features(adj,u,v,with_p4=True)
                    seed = int(stable_hash(RESEARCH_SEED+'|rwseed|'+ds+'|'+split+'|'+str(pair_key((u,v),n)))[:16],16)
                    rewires.append(c4_preserving_rewire(adj,u,v,base,seed=seed))
                eligible = [x for x in rewires if x.get('eligible')]
                changed = [x for x in eligible if x['matching_changed']]
                population_report[split] = {
                    'unique_candidate_pairs': len(pairs),
                    'candidate_pair_ids_hash': hashlib.sha256(np.asarray([pair_key(p,n) for p in pairs],dtype=np.int64).tobytes()).hexdigest(),
                    'matching_diagnostics': sm,
                    'exact_P3_P4_conditioned_identifiability_on_hash_sample': {
                        'sample_size': len(p4_rows), 'summary': p4_cond
                    },
                    'degree_preserving_C4_P4_matched_rewire_control': {
                        'sample_size': len(rewires), 'eligible_with_at_least_two_edges': len(eligible),
                        'eligible_fraction': float(len(eligible))/max(1,len(rewires)),
                        'matching_changed_count': len(changed),
                        'matching_changed_fraction_of_eligible': float(len(changed))/max(1,len(eligible)),
                        'mean_accepted_swaps': float(np.mean([x.get('accepted_swaps',0) for x in eligible])) if eligible else 0.0,
                        'control_invariants': ['candidate-masked endpoint degrees','CN','P3','PBD/BCR','exclusive branch degree sequences','C4','exact simple P4']
                    }
                }
                del rows, p4_rows, lookup
            all_report['datasets'][ds] = {
                'node_count': n, 'inner_train_edges': len(raw['train_pos']),
                'train_graph_sha256': manifest['inner_train_hash'],
                'discovery_positive_pair_ids_hash_verified': True,
                'confirmation_positive_pair_ids_hash_verified': True,
                'candidate_pair_pools_are_unlabeled_after_union': True,
                'populations': population_report,
                'elapsed_seconds': time.time() - t0
            }
            print('PRECHECK_DATASET_COMPLETE', ds,
                  {k:v['matching_diagnostics']['matching_nonzero_fraction'] for k,v in population_report.items()},
                  flush=True)
    all_report['state'] = 'COMPLETE'
    all_report['feature_csv_sha256'] = hashlib.sha256(feature_csv.read_bytes()).hexdigest()
    all_report['elapsed_seconds'] = time.time() - start_time
    tmp = RUN / 'STRUCTURAL_DIAGNOSTICS.json.tmp'
    tmp.write_text(json.dumps(all_report, indent=2, ensure_ascii=False, allow_nan=False), encoding='utf-8')
    tmp.replace(RUN / 'STRUCTURAL_DIAGNOSTICS.json')
    print(json.dumps({'state':all_report['state'],'datasets':list(all_report['datasets']),
                      'elapsed_seconds':all_report['elapsed_seconds'],'feature_csv_sha256':all_report['feature_csv_sha256']}, indent=2))


start_time = time.time()
if __name__ == '__main__':
    run()
