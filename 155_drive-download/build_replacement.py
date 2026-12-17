"""Build replacement datasets: Coauthor Physics (85/5/10) and ogbl-collab (official time split).

Outputs DATASETS/citation/{coauthor_physics,ogbl_collab}.npz with
x, train, valid_pos, valid_neg, test_pos, test_neg.  Negatives are 20 uniform
non-edges per positive; no test labels are used for anything except storage.
"""
import os, io, zipfile, numpy as np, scipy.sparse as sp, pandas as pd

SNAP = '/home/ubuntu/research/PAPER_INNOVATION_SNAPSHOT-2'
OUT = os.path.join(SNAP, 'DATASETS', 'citation')
RAW = os.path.join(SNAP, 'DATASETS', 'raw')
RNG = np.random.RandomState(20261022)


def keys(a):
    a = np.sort(np.asarray(a, dtype=np.int64), axis=1)
    return a[:, 0] * 10_000_000 + a[:, 1]


def sample_neg(pos, edge_keys, n_nodes, k=20, rng=RNG):
    edge_keys = np.sort(np.asarray(edge_keys, dtype=np.int64))
    q = len(pos); out = np.empty((q, k, 2), dtype=np.int64)
    for i in range(q):
        got = 0
        while got < k:
            cand = rng.randint(n_nodes, size=(max(64, (k - got) * 4), 2), dtype=np.int64)
            cand = cand[cand[:, 0] != cand[:, 1]]
            ck = keys(cand)
            idx = np.searchsorted(edge_keys, ck)
            idx = np.minimum(idx, len(edge_keys) - 1)
            keep = edge_keys[idx] != ck
            cand = cand[keep][:k - got]
            if len(cand):
                out[i, got:got + len(cand)] = cand; got += len(cand)
    return out


def physics():
    z = np.load(os.path.join(RAW, 'ms_academic_phy.npz'), allow_pickle=True)
    n = int(z['adj_shape'][0])
    adj = sp.csr_matrix((z['adj_data'], z['adj_indices'], z['adj_indptr']), shape=tuple(z['adj_shape']))
    adj = adj.maximum(adj.T).tocsr()
    coo = sp.triu(adj, k=1).tocoo()
    edges = np.stack([coo.row, coo.col], 1).astype(np.int64)
    x = sp.csr_matrix((z['attr_data'], z['attr_indices'], z['attr_indptr']), shape=tuple(z['attr_shape'])).toarray().astype(np.float32)
    perm = RNG.permutation(len(edges)); N = len(edges)
    n_test = int(0.10 * N); n_val = int(0.05 * N)
    test = edges[perm[:n_test]]; val = edges[perm[n_test:n_test + n_val]]; train = edges[perm[n_test + n_val:]]
    ek = keys(edges)
    vn = sample_neg(val, ek, n); tn = sample_neg(test, ek, n)
    np.savez(os.path.join(OUT, 'coauthor_physics.npz'), x=x, train=train, valid_pos=val, valid_neg=vn,
             test_pos=test, test_neg=tn)
    print('physics', x.shape, train.shape, val.shape, test.shape, flush=True)


def collab():
    zp = os.path.join(SNAP, 'DATASETS', 'ogbl-collab', 'collab.zip')
    z = zipfile.ZipFile(zp)
    edges = pd.read_csv(io.BytesIO(z.read('collab/raw/edge.csv.gz')), header=None, dtype=np.int64, compression='gzip').values
    edges = np.unique(np.sort(edges, 1), axis=0)
    train = torch_load(z, 'collab/split/time/train.pt')['edge'].astype(np.int64)
    val = torch_load(z, 'collab/split/time/valid.pt')['edge'].astype(np.int64)
    test = torch_load(z, 'collab/split/time/test.pt')['edge'].astype(np.int64)
    n = int(pd.read_csv(io.BytesIO(z.read('collab/raw/num-node-list.csv.gz')), header=None, compression='gzip').values[0, 0])
    x = pd.read_csv(io.BytesIO(z.read('collab/raw/node-feat.csv.gz')), header=None, dtype=np.float32, compression='gzip').values
    # keep valid/test positives whose endpoints appear in train
    deg = np.bincount(train.ravel(), minlength=n)
    vm = (deg[val[:, 0]] > 0) & (deg[val[:, 1]] > 0)
    tm = (deg[test[:, 0]] > 0) & (deg[test[:, 1]] > 0)
    print('collab cold-start dropped valid/test', int((~vm).sum()), int((~tm).sum()), flush=True)
    val = val[vm]; test = test[tm]
    all_e = np.unique(np.concatenate([train, val, test], 0), axis=0)
    ek = keys(all_e)
    vn = sample_neg(val, ek, n); tn = sample_neg(test, ek, n)
    np.savez(os.path.join(OUT, 'ogbl_collab.npz'), x=x, train=train, valid_pos=val, valid_neg=vn,
             test_pos=test, test_neg=tn)
    print('collab', x.shape, train.shape, val.shape, test.shape, flush=True)


def torch_load(z, name):
    import torch
    return torch.load(io.BytesIO(z.read(name)), map_location='cpu', weights_only=False)


if __name__ == '__main__':
    physics()
    collab()
