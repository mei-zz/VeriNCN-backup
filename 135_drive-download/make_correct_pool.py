"""CORRECTED hard-negative pool: pairs built through a training-graph common neighbour.

For each validation positive (u,v):
  X = N_train(u) ∩ N_train(v)   (training-graph common neighbours)
  if X empty -> skip (no structurally plausible negative can be built)
  sample x in X, then w in N_train(x), w not in {u,v}, with (u,w) not in train and not a valid positive
  -> pair (u,w), whose CN on the training graph is >= 1 (x is a common neighbour).

Also records, for every positive, its training-graph CN (for stratification) and whether it is a
training edge (seen) for the seen/unseen split.
"""
import numpy as np, scipy.sparse as sp

C = '/home/zhoulihui/DCDLP_MAIN/PAPER_OGBL_COLLAB_20261019/cache'
train = np.load(f'{C}/train.npy'); vpos = np.load(f'{C}/valid_pos.npy')
x = np.load(f'{C}/x.npy', mmap_mode='r'); n = len(x)
ptr = np.load(f'{C}/ptr.npy'); ix = np.load(f'{C}/ix.npy')
deg = np.diff(ptr)

rows = np.r_[train[:, 0], train[:, 1]]; cols = np.r_[train[:, 1], train[:, 0]]
A = sp.csr_matrix((np.ones(len(rows), np.float32), (rows, cols)), shape=(n, n))
A.sum_duplicates(); A.data[:] = 1.; A.sort_indices()
train_keys = np.minimum(train[:, 0], train[:, 1]) * n + np.maximum(train[:, 0], train[:, 1]); train_keys.sort()
pos_keys = np.minimum(vpos[:, 0], vpos[:, 1]) * n + np.maximum(vpos[:, 0], vpos[:, 1]); pos_keys.sort()
seen = np.isin(np.minimum(vpos[:, 0], vpos[:, 1]) * n + np.maximum(vpos[:, 0], vpos[:, 1]), train_keys)
print('valid positives', len(vpos), 'seen(train edge)', int(seen.sum()), 'unseen', int((~seen).sum()))


def has(key):
    i = np.searchsorted(train_keys, key); j = np.searchsorted(pos_keys, key)
    i = min(i, len(train_keys) - 1); j = min(j, len(pos_keys) - 1)
    return (train_keys[i] == key) or (pos_keys[j] == key)


def cn_of(u, v):
    if deg[u] == 0 or deg[v] == 0:
        return np.array([], np.int64)
    return np.intersect1d(ix[ptr[u]:ptr[u + 1]], ix[ptr[v]:ptr[v + 1]], assume_unique=True)


rng = np.random.RandomState(20261026)
K = 10
pairs = []
pos_cn = np.zeros(len(vpos), np.int64)
covered = 0
for q, (u, v) in enumerate(vpos):
    common = cn_of(u, v)
    pos_cn[q] = len(common)
    if len(common) == 0:
        continue
    got = set()
    for _ in range(6 * K):
        if len(got) >= K:
            break
        cx = int(common[rng.randint(len(common))])
        nb = ix[ptr[cx]:ptr[cx + 1]]
        if len(nb) == 0:
            continue
        w = int(nb[rng.randint(len(nb))])
        if w in (u, v):
            continue
        if has(min(u, w) * n + max(u, w)):
            continue
        if len(cn_of(u, w)) == 0:   # verify on the training graph
            continue
        got.add((u, w))
    if not got:
        continue
    covered += 1
    pairs.extend(got)

pairs = np.array(sorted(pairs), np.int64)
uniq = np.unique(pairs[:, 0] * n + pairs[:, 1])
print('positives covered', covered, '/', len(vpos), 'pairs', len(pairs), 'unique', len(uniq))

# verification: CN of every pool pair on the training graph
cnt = np.zeros(len(uniq), np.int64)
for i, k in enumerate(uniq):
    a, b = int(k // n), int(k % n)
    cnt[i] = len(cn_of(a, b))
print('pool CN>=1 fraction', float((cnt >= 1).mean()), 'CN=1', float((cnt == 1).mean()),
      'CN>=2', float((cnt >= 2).mean()))
pool = np.column_stack((uniq // n, uniq % n)).astype(np.int64)
np.save('/home/zhoulihui/DCDLP_MAIN/CORRECT_POOL_20261022.npy', pool)
np.save('/home/zhoulihui/DCDLP_MAIN/CORRECT_POOL_pos_cn.npy', pos_cn)
np.save('/home/zhoulihui/DCDLP_MAIN/CORRECT_POOL_seen.npy', seen)
print('saved pool', pool.shape, 'seen fraction', float(seen.mean()))
