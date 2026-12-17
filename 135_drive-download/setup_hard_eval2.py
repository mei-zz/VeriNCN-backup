"""Pool B: independent hard-negative construction (different sampler, degree-matched, CN>=2 subset).

Rule: anchor on the higher-degree endpoint a of each validation positive; sample w in N(a) with
|log deg difference| <= log 2 and w not adjacent to the other endpoint b -> (b,w) has CN>=1.
For half the queries require CN>=2. RNG seed differs from pool A.
"""
import os, shutil, numpy as np

M = '/home/zhoulihui/DCDLP_MAIN'
H = f'{M}/HARD_EVAL2'
P = f'{H}/PAPER_OGBL_COLLAB_20261019'
SRC = f'{M}/PAPER_OGBL_COLLAB_20261019'
CACHE = f'{SRC}/cache'

os.makedirs(P, exist_ok=True)
for f in ['runner.py', 'features.py', 'frozen_graph_kernel.py', 'frozen_make_graph_tokens.py']:
    shutil.copy2(f'{SRC}/{f}', f'{P}/{f}')
os.makedirs(f'{P}/cache', exist_ok=True)
for f in ['x.npy', 'train.npy', 'valid_pos.npy', 'ptr.npy', 'ix.npy',
          'negative_seed0.npy', 'negative_seed1.npy', 'negative_seed2.npy', 'norm_seed0.json']:
    if not os.path.exists(f'{P}/cache/{f}'):
        shutil.copy2(f'{CACHE}/{f}', f'{P}/cache/{f}')
for d in ['PAPER_CONTEXT_CONTRAST_20261017', 'LINKMOE_ROUTING_20261018', 'HYPERGRAPH_RESEARCH']:
    dst = f'{H}/{d}'
    if not os.path.exists(dst):
        os.symlink(f'{M}/{d}', dst)
rp = f'{P}/runner.py'
open(rp, 'w').write(open(rp).read().replace('/dev/shm/DCDLP_COLLAB_20261019', '/dev/shm/DCDLP_COLLAB_HARD2'))

x = np.load(f'{CACHE}/x.npy', mmap_mode='r'); ptr = np.load(f'{CACHE}/ptr.npy'); ix = np.load(f'{CACHE}/ix.npy')
train = np.load(f'{CACHE}/train.npy'); vpos = np.load(f'{CACHE}/valid_pos.npy')
n = len(x); deg = np.diff(ptr)
tk = np.minimum(train[:, 0], train[:, 1]) * n + np.maximum(train[:, 0], train[:, 1]); tk.sort()
vk = np.minimum(vpos[:, 0], vpos[:, 1]) * n + np.maximum(vpos[:, 0], vpos[:, 1]); vk.sort()


def exists(a):
    i = np.clip(np.searchsorted(tk, a), 0, len(tk) - 1); j = np.clip(np.searchsorted(vk, a), 0, len(vk) - 1)
    return (tk[i] == a) | (vk[j] == a)


def nbr(z):
    return ix[ptr[z]:ptr[z + 1]]


rng = np.random.RandomState(20261023)
K = 10
pool = np.zeros((len(vpos), K, 2), np.int64)
cn2_count = 0
for q, (u, v) in enumerate(vpos):
    a, b = (u, v) if deg[u] >= deg[v] else (v, u)
    want_cn2 = (q % 2 == 0)
    cands = []
    for w in nbr(a):
        if w == b or w == a:
            continue
        if abs(np.log(deg[b] + 1) - np.log(deg[w] + 1)) > np.log(2):
            continue
        if exists(np.array([min(b, w) * n + max(b, w)]))[0]:
            continue
        if want_cn2:
            common = np.intersect1d(nbr(b), nbr(w), assume_unique=True).size
            if common < 2:
                continue
            cn2_count += 1
        cands.append((b, w))
    rng.shuffle(cands)
    if not cands:
        cands = [(u, int(rng.randint(n))), (v, int(rng.randint(n)))]
    while len(cands) < K:
        cands.append(cands[len(cands) % len(cands)])
    pool[q] = np.array(cands[:K], np.int64)

np.save(f'{P}/cache/valid_neg.npy', pool)
keys = np.unique(np.concatenate([
    np.load(f'{CACHE}/keys.npy'),
    np.minimum(pool[:, :, 0], pool[:, :, 1]).ravel() * n + np.maximum(pool[:, :, 0], pool[:, :, 1]).ravel()]))
np.save(f'{P}/cache/keys.npy', keys)
print('pool B', pool.shape, 'cn2 candidates', cn2_count, 'keys', len(keys))
