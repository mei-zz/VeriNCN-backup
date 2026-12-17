"""Pool C (specificity control): degree-matched non-edges with CN = 0.

Same degree hardness as the positives' endpoints, but structurally implausible. If the response
advantage disappears here, the effect is specific to structural plausibility (CN>=1), not to hardness.
"""
import os, shutil, numpy as np

M = '/home/zhoulihui/DCDLP_MAIN'
H = f'{M}/HARD_EVAL3'
P = f'{H}/PAPER_OGBL_COLLAB_20261019'
SRC = f'{M}/PAPER_OGBL_COLLAB_20261019'
CACHE = f'{SRC}/cache'

os.makedirs(P, exist_ok=True)
for f in ['runner.py', 'features.py', 'frozen_graph_kernel.py', 'frozen_make_graph_tokens.py']:
    if not os.path.exists(f'{P}/{f}'):
        shutil.copy2(f'{SRC}/{f}', f'{P}/{f}')
os.makedirs(f'{P}/cache', exist_ok=True)
for f in ['x.npy', 'train.npy', 'valid_pos.npy', 'ptr.npy', 'ix.npy',
          'negative_seed0.npy', 'negative_seed1.npy', 'negative_seed2.npy', 'norm_seed0.json']:
    if not os.path.exists(f'{P}/cache/{f}'):
        shutil.copy2(f'{CACHE}/{f}', f'{P}/cache/{f}')
for d in ['PAPER_CONTEXT_CONTRAST_20261017', 'LINKMOE_ROUTING_20261018', 'HYPERGRAPH_RESEARCH']:
    if not os.path.exists(f'{H}/{d}'):
        os.symlink(f'{M}/{d}', f'{H}/{d}')
rp = f'{P}/runner.py'
if not os.path.exists(f'{P}/cache/.patched'):
    s = open(rp).read()
    open(rp, 'w').write(s.replace('/dev/shm/DCDLP_COLLAB_20261019', '/dev/shm/DCDLP_COLLAB_HARD3'))
    open(f'{P}/cache/.patched', 'w').write('1')

x = np.load(f'{CACHE}/x.npy', mmap_mode='r'); ptr = np.load(f'{CACHE}/ptr.npy'); ix = np.load(f'{CACHE}/ix.npy')
train = np.load(f'{CACHE}/train.npy'); vpos = np.load(f'{CACHE}/valid_pos.npy')
n = len(x); deg = np.diff(ptr)
tk = np.minimum(train[:, 0], train[:, 1]) * n + np.maximum(train[:, 0], train[:, 1]); tk.sort()
vk = np.minimum(vpos[:, 0], vpos[:, 1]) * n + np.maximum(vpos[:, 0], vpos[:, 1]); vk.sort()

order = np.argsort(deg, kind='stable')
deg_sorted = deg[order]
nbrs = [set(ix[ptr[i]:ptr[i + 1]]) for i in range(n)]
print('adjacency built')


def exists(a, b):
    k = min(a, b) * n + max(a, b)
    i = np.searchsorted(tk, k); j = np.searchsorted(vk, k)
    i = min(i, len(tk) - 1); j = min(j, len(vk) - 1)
    return (tk[i] == k) or (vk[j] == k)


rng = np.random.RandomState(20261024)
K = 10
pool = np.zeros((len(vpos), K, 2), np.int64)
acc = 0
for q, (u, v) in enumerate(vpos):
    anchor = v if deg[v] >= deg[u] else u
    other = u if anchor == v else v
    d = deg[anchor]
    lo = np.searchsorted(deg_sorted, max(2, int(d * 0.67)))
    hi = np.searchsorted(deg_sorted, max(3, int(d * 1.5)) + 1)
    cands = []
    if hi > lo:
        for _ in range(60):
            w = int(order[rng.randint(lo, hi)])
            if w == other or w == anchor:
                continue
            if exists(other, w):
                continue
            if len(nbrs[other] & nbrs[w]) != 0:
                continue
            cands.append((other, w))
            if len(cands) >= K:
                break
    if not cands:
        cands = [(other, int(rng.randint(n)))]
    while len(cands) < K:
        cands.append(cands[len(cands) % len(cands)])
    pool[q] = np.array(cands[:K], np.int64)
    acc += len(set(map(tuple, cands[:K])))

np.save(f'{P}/cache/valid_neg.npy', pool)
keys = np.unique(np.concatenate([
    np.load(f'{CACHE}/keys.npy'),
    np.minimum(pool[:, :, 0], pool[:, :, 1]).ravel() * n + np.maximum(pool[:, :, 0], pool[:, :, 1]).ravel()]))
np.save(f'{P}/cache/keys.npy', keys)
print('pool C', pool.shape, 'distinct pairs', acc, 'keys', len(keys))
