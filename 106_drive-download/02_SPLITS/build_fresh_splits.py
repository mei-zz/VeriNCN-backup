#!/usr/bin/env python3
"""Create label-separated 80/10/10 splits from only x/train source fields."""
import hashlib, json, os
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TASK = ROOT / 'remote_run'
SEEDS = tuple(range(91001, 91013))
SOURCES = {
    'cora': Path('/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/PBD_V30B/sealed_inputs/cora.npz'),
    'pubmed': Path('/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/PBD_V30B/sealed_inputs/pubmed.npz'),
    'citeseer': Path('/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/PAPER_SPRINT_01/sealed_inputs/citeseer.npz'),
}


def digest_bytes(b): return hashlib.sha256(b).hexdigest()
def digest_array(a):
    a = np.ascontiguousarray(a)
    h = hashlib.sha256()
    h.update(str(a.dtype).encode()); h.update(str(a.shape).encode()); h.update(a.tobytes())
    return h.hexdigest()
def save_npz(path, **arrays):
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **arrays)
    return digest_bytes(path.read_bytes())
def canonical_edges(arr):
    e = np.asarray(arr, dtype=np.int64)
    if e.ndim != 2: raise ValueError(('edge rank', e.shape))
    if e.shape[1] == 2: pass
    elif e.shape[0] == 2: e = e.T
    else: raise ValueError(('edge shape', e.shape))
    if np.any(e[:, 0] == e[:, 1]): raise ValueError('self-loop in source train positives')
    e = np.sort(e, axis=1)
    e = np.unique(e, axis=0)
    return e

def generate_non_edges(n, count, forbidden_keys, rng):
    forbidden = np.sort(np.asarray(forbidden_keys, dtype=np.int64))
    chosen = set()
    out = []
    while len(out) < count:
        need = count - len(out)
        m = max(50000, min(1000000, need * 5))
        uv = rng.integers(0, n, size=(m, 2), dtype=np.int64)
        uv.sort(axis=1)
        keep = uv[:, 0] != uv[:, 1]
        uv = uv[keep]
        keys = uv[:, 0] * np.int64(n) + uv[:, 1]
        pos = np.searchsorted(forbidden, keys)
        keep = pos >= len(forbidden)
        valid = np.flatnonzero(pos < len(forbidden))
        if len(valid): keep[valid] = forbidden[pos[valid]] != keys[valid]
        uv, keys = uv[keep], keys[keep]
        if not len(keys): continue
        _, first = np.unique(keys, return_index=True)
        first.sort(); uv, keys = uv[first], keys[first]
        for pair, key in zip(uv, keys):
            k = int(key)
            if k in chosen: continue
            chosen.add(k); out.append(pair.copy())
            if len(out) >= count: break
    return np.asarray(out, dtype=np.int64)

def main():
    (TASK / 'base_features').mkdir(parents=True, exist_ok=True)
    (TASK / 'inputs').mkdir(parents=True, exist_ok=True)
    (TASK / 'sealed_confirmation').mkdir(parents=True, exist_ok=True)
    manifest = {
        'task': 'DSR_ROUTING_FRESH_SPLIT_CONFIRMATION',
        'split_seeds': list(SEEDS), 'optimizer_seeds': list(range(10)),
        'partition': '80% inner-train, 10% discovery, remaining confirmation; floor for first two counts',
        'evaluation_negatives_per_positive': 20,
        'source_fields_decompressed': ['x', 'train'],
        'historical_valid_fields_decompressed': False,
        'historical_test_fields_decompressed': False,
        'test_opened': False, 'datasets': {}
    }
    for ds, src in SOURCES.items():
        # The archive itself and its field list are never enumerated or hashed.
        with np.load(src, allow_pickle=False) as z:
            x = np.asarray(z['x']).copy()
            original = canonical_edges(z['train'])
        n = len(x)
        if original.min() < 0 or original.max() >= n: raise ValueError('source endpoint outside x')
        feature_path = TASK / 'base_features' / (ds + '.npy')
        np.save(feature_path, x, allow_pickle=False)
        source_forbidden = original[:, 0] * np.int64(n) + original[:, 1]
        dsrec = {
            'source_path': str(src), 'source_fields_read': ['x', 'train'],
            'x_shape': list(x.shape), 'x_dtype': str(x.dtype), 'x_array_sha256': digest_array(x),
            'source_train_unique_undirected_count': int(len(original)),
            'source_train_array_sha256_after_canonicalization': digest_array(original),
            'base_feature_file_sha256': digest_bytes(feature_path.read_bytes()),
            'splits': {}
        }
        for split_seed in SEEDS:
            rng = np.random.default_rng(split_seed + {'cora': 101, 'pubmed': 211, 'citeseer': 307}[ds])
            order = rng.permutation(len(original))
            n_inner = (8 * len(original)) // 10
            n_disc = len(original) // 10
            train = original[order[:n_inner]].copy()
            discovery = original[order[n_inner:n_inner+n_disc]].copy()
            confirm = original[order[n_inner+n_disc:]].copy()
            # Create evaluation negatives only after the split; these labels never enter training input.
            nd = len(discovery) * 20
            nc = len(confirm) * 20
            negative_pool = generate_non_edges(n, nd + nc, source_forbidden, rng)
            dneg = negative_pool[:nd].reshape(len(discovery), 20, 2)
            cneg = negative_pool[nd:].reshape(len(confirm), 20, 2)
            sid = 'S' + str(split_seed)
            train_path = TASK / 'inputs' / sid / (ds + '.npz')
            conf_path = TASK / 'sealed_confirmation' / sid / (ds + '.npz')
            train_hash = save_npz(train_path, train=train, valid_pos=discovery, valid_neg=dneg)
            conf_hash = save_npz(conf_path, valid_pos=confirm, valid_neg=cneg)
            # Partition and candidate integrity checks do not open the historical test.
            for a, b in ((train, discovery), (train, confirm), (discovery, confirm)):
                ka = a[:,0] * np.int64(n) + a[:,1]; kb = b[:,0] * np.int64(n) + b[:,1]
                if np.intersect1d(ka, kb).size: raise AssertionError('positive split overlap')
            merged = np.concatenate((train, discovery, confirm), axis=0)
            if not np.array_equal(np.sort(merged[:,0]*np.int64(n)+merged[:,1]), np.sort(source_forbidden)):
                raise AssertionError('partition does not exactly cover source train positives')
            allneg = negative_pool[:,0] * np.int64(n) + negative_pool[:,1]
            if np.intersect1d(allneg, source_forbidden).size: raise AssertionError('evaluation negative overlaps known source train positive')
            if len(np.unique(allneg)) != len(allneg): raise AssertionError('evaluation negatives are not unique across pools')
            dsrec['splits'][sid] = {
                'split_seed': split_seed, 'positive_counts': {'inner_train': len(train), 'discovery': len(discovery), 'confirmation': len(confirm)},
                'negative_counts': {'discovery': int(nd), 'confirmation': int(nc)},
                'train_positive_sha256': digest_array(train), 'discovery_positive_sha256': digest_array(discovery),
                'confirmation_positive_sha256': digest_array(confirm), 'discovery_negative_sha256': digest_array(dneg),
                'confirmation_negative_sha256': digest_array(cneg),
                'training_input_path': str(train_path), 'training_input_file_sha256': train_hash,
                'sealed_confirmation_path': str(conf_path), 'sealed_confirmation_file_sha256': conf_hash,
                'training_file_contains_confirmation_fields': False,
                'heldout_label_used_for_training_negative_selection': False,
                'test_opened': False
            }
            print('SPLIT_READY', ds, sid, len(train), len(discovery), len(confirm), flush=True)
        manifest['datasets'][ds] = dsrec
    out = TASK / 'split_manifest.json'
    out.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print('ALL_SPLITS_READY', out, flush=True)

if __name__ == '__main__': main()

