"""Exact label-free real-candidate audit for I3-A support partitions.

Loads only V34A's train/discovery/confirmation pair-key caches and inner-train
edge list. Never opens labels, test candidates, predictions or metrics.
"""
from __future__ import print_function
import hashlib
import json
import math
import struct
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
V34 = ROOT / 'result/innovation_strengthening/V34A_RHSPE_STRUCTURAL_NECESSITY'
PROTO = V34 / '00_PROTOCOL'
FEATURES = V34 / '02_FEATURES'
RUN = Path(__file__).resolve().parent
DATASETS = {'cora': 2708, 'pubmed': 19717, 'citeseer': 3327}
SPLITS = ('train', 'discovery', 'confirmation')
SAMPLE_VERIFY = 32


def sha(b):
    return hashlib.sha256(b).hexdigest()


def sha_array(a):
    a = np.ascontiguousarray(a)
    h = hashlib.sha256()
    h.update(str(a.dtype).encode('ascii'))
    h.update(np.asarray(a.shape, dtype=np.int64).tobytes())
    h.update(a.tobytes())
    return h.hexdigest()


def build_adj(n, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        u, v = int(u), int(v)
        if u == v or v in adj[u]:
            raise ValueError('self-loop or duplicate inner-train edge')
        adj[u].add(v)
        adj[v].add(u)
    return adj


def projection_counts(adj, u, v):
    nu = set(adj[u]); nv = set(adj[v])
    nu.discard(v); nv.discard(u)
    def weighted_map(x, nx, other):
        counts = defaultdict(int)
        for c in nx:
            for w in adj[c]:
                if w != x and w != other:
                    counts[w] += 1
        for w in nx:
            if w != x and w != other:
                counts[w] += 2
        return counts
    mu = weighted_map(u, nu, v); mv = weighted_map(v, nv, u)
    shared = sorted(set(mu).intersection(mv))
    return nu, nv, shared, mu, mv


def pair_group_tokens(adj, ecdf, u, v):
    degree = [len(x) for x in adj]
    target_mask = v in adj[u]
    nu, nv, shared, mu, mv = projection_counts(adj, u, v)
    groups = []
    for w in shared:
        cu = set()
        if len(nu) > 0 and w in nu:
            cu.add(u)
        if degree[w] > 0 and u in adj[w]:
            cu.add(w)
        cu.update(nu.intersection(adj[w]))
        cv = set()
        if len(nv) > 0 and w in nv:
            cv.add(v)
        if degree[w] > 0 and v in adj[w]:
            cv.add(w)
        cv.update(nv.intersection(adj[w]))
        cu.discard(v); cv.discard(u)
        su = [degree[c] + 1 - int(target_mask and c in (u, v)) for c in sorted(cu)]
        sv = [degree[c] + 1 - int(target_mask and c in (u, v)) for c in sorted(cv)]
        su = [x for x in su if x > 1]
        sv = [x for x in sv if x > 1]
        ru = [int(np.searchsorted(ecdf, x, side='right')) for x in su]
        rv = [int(np.searchsorted(ecdf, x, side='right')) for x in sv]
        tokens = tuple(sorted((min(a, b), max(a, b)) for a in ru for b in rv))
        groups.append(tokens)
    # The support labels have no intrinsic order, but group membership and
    # duplicate token multiplicity are retained exactly.
    groups = tuple(sorted(groups))
    flat = tuple(sorted(t for g in groups for t in g))
    p3 = 0
    for a in nu:
        for b in nv:
            if a != b and b in adj[a]:
                p3 += 1
    cn = len(nu.intersection(nv))
    degpair = tuple(sorted((len(nu), len(nv))))
    return {
        'groups': groups, 'flat': flat, 'support_count': len(shared),
        'token_count': len(flat), 'degree_pair': degpair, 'cn': cn, 'p3': p3,
        'shared_count_matches_projection': len(shared) == len(mu.keys() & mv.keys()),
    }


def encode_pairs(tokens):
    out = bytearray(struct.pack('<I', len(tokens)))
    for a, b in tokens:
        out.extend(struct.pack('<II', int(a), int(b)))
    return bytes(out)


def encode_groups(groups):
    enc = sorted(encode_pairs(g) for g in groups)
    out = bytearray(struct.pack('<I', len(enc)))
    for g in enc:
        out.extend(struct.pack('<I', len(g)))
        out.extend(g)
    return bytes(out)


def signature_bytes(f):
    # Exact summary includes the complete flat rank-pair multiset, support
    # count, masked endpoint degrees, CN and P3 as in the toy audit.
    head = struct.pack('<QQQQQ', f['support_count'], f['degree_pair'][0],
                       f['degree_pair'][1], f['cn'], f['p3'])
    return head + encode_pairs(f['flat'])


def add_to_buckets(table, f, pair):
    sig = signature_bytes(f)
    digest = hashlib.sha256(sig).digest()
    group_code = encode_groups(f['groups'])
    bucket = table[digest]
    for entry in bucket:
        if entry['signature'] == sig:
            entry['count'] += 1
            if group_code not in entry['groups']:
                entry['groups'].add(group_code)
                if entry['example'] is None:
                    entry['example'] = {
                        'candidate_a': entry['first_pair'], 'candidate_b': list(pair),
                        'candidate_a_group_sha256': sha(next(iter(entry['groups'] - {group_code}))),
                        'candidate_b_group_sha256': sha(group_code),
                        'flat_signature_sha256': sha(sig),
                        'support_count': f['support_count'], 'token_count': f['token_count'],
                        'degree_pair': list(f['degree_pair']), 'cn': f['cn'], 'p3': f['p3']
                    }
            return
    bucket.append({'signature': sig, 'count': 1, 'groups': set([group_code]),
                   'first_pair': list(pair), 'example': None})


def bucket_summary(table, candidate_count):
    entries = [e for values in table.values() for e in values]
    repeats = [e for e in entries if e['count'] > 1]
    informative = [e for e in entries if len(e['groups']) > 1]
    informative_contexts = sum(e['count'] for e in informative)
    return {
        'candidate_count': candidate_count,
        'exact_flat_signature_buckets': len(entries),
        'repeated_exact_flat_signature_buckets': len(repeats),
        'buckets_with_different_support_partitions': len(informative),
        'candidate_contexts_in_different_partition_buckets': informative_contexts,
        'fraction_contexts_in_different_partition_buckets': float(informative_contexts) / max(1, candidate_count),
        'first_exact_counterexample': next((e['example'] for e in informative if e['example']), None),
    }


def feature_rows_float32(f, denominator):
    rows = []
    for a, b in f['flat']:
        x = float(a) / denominator
        y = float(b) / denominator
        row = np.asarray([x+y, abs(x-y), x*y, 0., 0., 0.], dtype=np.float32)
        rows.append(tuple(float(z) for z in row))
    return sorted(rows)


def direct_cached_row(cache_dir, key):
    keys = np.load(str(cache_dir / 'keys.npy'), mmap_mode='r')
    hit = np.flatnonzero(keys == key)
    if len(hit) == 0:
        raise KeyError('sample pair key absent from its source cache')
    offsets = np.load(str(cache_dir / 'offsets.npy'), mmap_mode='r')
    tokens = np.load(str(cache_dir / 'graph_tokens.npy'), mmap_mode='r')
    row = int(hit[0])
    lo, hi = int(offsets[row]), int(offsets[row+1])
    return sorted(tuple(float(z) for z in r) for r in tokens[lo:hi])


def run():
    RUN.mkdir(parents=True, exist_ok=True)
    report = {'state':'RUNNING','idea_id':'I3-A','test_data_used':False,
              'labels_loaded_or_used':False,'historical_test_accessed':False,
              'candidate_source':'Only V34A train/discovery/confirmation keys.npy; class assignment is absent from the feature function.',
              'datasets':{},'definition':'Exact candidate-masked V34A graph-only rank-pair tokens grouped by shared support; flat tokens and support groups both preserve duplicates.'}
    for ds, n in DATASETS.items():
        t0 = time.time()
        split_ids_path = PROTO / (ds + '_split_ids.npz')
        manifest = json.loads((PROTO / (ds + '_SPLIT_MANIFEST.json')).read_text(encoding='utf-8'))
        with np.load(str(split_ids_path), allow_pickle=False) as z:
            if 'train_pos' not in z.files or any('test' in k.lower() or 'valid' in k.lower() for k in z.files):
                raise RuntimeError('unsafe or incomplete prospective split package')
            train_pos = np.array(z['train_pos'], copy=True)
        if sha_array(train_pos) != manifest['inner_train_hash']:
            raise RuntimeError(ds + ' inner train graph hash mismatch')
        adj = build_adj(n, train_pos)
        degree = np.asarray([len(x) for x in adj], dtype=np.int64)
        ecdf = np.sort(degree[degree > 0] + 1)
        if len(ecdf) == 0:
            raise RuntimeError(ds + ' empty active-star ECDF')
        split_keys = {}
        caches = {}
        for split in SPLITS:
            cache_dir = FEATURES / ds / split
            if 'test' in str(cache_dir).lower() or not (cache_dir / 'keys.npy').is_file():
                raise RuntimeError('missing or forbidden candidate-key cache')
            keys = np.asarray(np.load(str(cache_dir / 'keys.npy'), allow_pickle=False), dtype=np.int64).reshape(-1)
            unique = sorted(set(int(x) for x in keys.tolist()))
            if unique and (unique[0] < 0 or unique[-1] >= n*n):
                raise RuntimeError(ds + ' candidate key out of range')
            split_keys[split] = unique
            caches[split] = cache_dir
        all_keys = sorted(set(x for values in split_keys.values() for x in values))
        counts = dict((split, {'support_nonzero':0,'token_nonzero':0,'total_tokens':0}) for split in list(SPLITS) + ['all'])
        for split in SPLITS:
            tab = defaultdict(list)
            sample_pairs = sorted(split_keys[split], key=lambda k: hashlib.sha256((ds+'|'+split+'|'+str(k)).encode('utf-8')).digest())[:SAMPLE_VERIFY]
            sample_audit = []
            for key in sample_pairs:
                u, v = divmod(int(key), n)
                f = pair_group_tokens(adj, ecdf, u, v)
                direct = direct_cached_row(caches[split], key)
                rebuilt = feature_rows_float32(f, len(ecdf))
                if direct != rebuilt:
                    raise AssertionError(ds + '/' + split + ' grouped reconstruction differs from cached graph tokens; key=' + str(key) + '; direct_n=' + str(len(direct)) + '; rebuilt_n=' + str(len(rebuilt)) + '; direct_head=' + repr(direct[:4]) + '; rebuilt_head=' + repr(rebuilt[:4]) + '; flat=' + repr(f['flat'][:4]) + '; S=' + str(f['support_count']))
                rev = pair_group_tokens(adj, ecdf, v, u)
                if (f['flat'], f['groups'], f['support_count'], f['p3']) != (rev['flat'], rev['groups'], rev['support_count'], rev['p3']):
                    raise AssertionError(ds + '/' + split + ' endpoint swap changes support grouping')
                sample_audit.append({'key': int(key), 'cached_flat_token_match': True, 'endpoint_swap_match': True})
            for key in split_keys[split]:
                u, v = divmod(int(key), n)
                f = pair_group_tokens(adj, ecdf, u, v)
                add_to_buckets(tab, f, [int(key)//n, int(key)%n])
                counts[split]['support_nonzero'] += int(f['support_count'] > 0)
                counts[split]['token_nonzero'] += int(f['token_count'] > 0)
                counts[split]['total_tokens'] += f['token_count']
            report_split = bucket_summary(tab, len(split_keys[split]))
            report_split.update({
                'support_nonzero_fraction': float(counts[split]['support_nonzero'])/max(1,len(split_keys[split])),
                'token_nonzero_fraction': float(counts[split]['token_nonzero'])/max(1,len(split_keys[split])),
                'mean_flat_token_count': float(counts[split]['total_tokens'])/max(1,len(split_keys[split])),
                'source_candidate_ids_sha256': sha(np.asarray(split_keys[split],dtype=np.int64).tobytes()),
                'sampled_exact_reconstruction_checks': len(sample_audit),
                'sampled_endpoint_swap_checks': len(sample_audit),
            })
            report.setdefault('datasets',{}).setdefault(ds,{})[split] = report_split
            del tab
        all_tab = defaultdict(list)
        for key in all_keys:
            u, v = divmod(int(key), n)
            f = pair_group_tokens(adj, ecdf, u, v)
            add_to_buckets(all_tab, f, [int(key)//n, int(key)%n])
        report['datasets'][ds]['all_unique_candidate_keys_pooled'] = bucket_summary(all_tab, len(all_keys))
        report['datasets'][ds]['all_unique_candidate_keys_pooled'].update({
            'candidate_ids_sha256': sha(np.asarray(all_keys,dtype=np.int64).tobytes()),
            'unique_key_count': len(all_keys),
            'inner_train_edge_count': len(train_pos),
            'inner_train_hash_verified': True,
            'train_ecdf_active_star_count': len(ecdf),
            'train_ecdf_hash': sha(np.ascontiguousarray(ecdf).tobytes()),
            'elapsed_seconds': time.time()-t0,
        })
        print('SUPPORT_AUDIT_DATASET_COMPLETE',ds,
              report['datasets'][ds]['all_unique_candidate_keys_pooled']['buckets_with_different_support_partitions'],
              report['datasets'][ds]['all_unique_candidate_keys_pooled']['fraction_contexts_in_different_partition_buckets'],
              flush=True)
    report['state'] = 'COMPLETE'
    tmp = RUN/'SUPPORT_PARTITION_REAL_AUDIT.json.tmp'
    tmp.write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')
    tmp.replace(RUN/'SUPPORT_PARTITION_REAL_AUDIT.json')
    print(json.dumps({'state':report['state'],'datasets':list(report['datasets'])},indent=2))


if __name__ == '__main__':
    run()
