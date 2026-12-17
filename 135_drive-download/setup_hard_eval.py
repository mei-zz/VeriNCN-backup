"""Set up an isolated hard-negative evaluation workspace (no training)."""
import os, sys, shutil, numpy as np, subprocess

M = '/home/zhoulihui/DCDLP_MAIN'
H = f'{M}/HARD_EVAL'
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

# patch ram path in the parent copy
rp = f'{P}/runner.py'
s = open(rp).read().replace("/dev/shm/DCDLP_COLLAB_20261019", "/dev/shm/DCDLP_COLLAB_HARD")
open(rp, 'w').write(s)
print('parent copy patched')

# ---- hard validation pool: 20 CN>=1 non-edges per positive, degree-matched-ish ----
x = np.load(f'{CACHE}/x.npy', mmap_mode='r'); ptr = np.load(f'{CACHE}/ptr.npy'); ix = np.load(f'{CACHE}/ix.npy')
train = np.load(f'{CACHE}/train.npy'); vpos = np.load(f'{CACHE}/valid_pos.npy')
n = len(x)
tk = np.minimum(train[:, 0], train[:, 1]) * n + np.maximum(train[:, 0], train[:, 1]); tk.sort()
vk = np.minimum(vpos[:, 0], vpos[:, 1]) * n + np.maximum(vpos[:, 0], vpos[:, 1]); vk.sort()


def exists(a):
    i = np.clip(np.searchsorted(tk, a), 0, len(tk) - 1); j = np.clip(np.searchsorted(vk, a), 0, len(vk) - 1)
    return (tk[i] == a) | (vk[j] == a)


K = 10
rng = np.random.RandomState(20261022)
pool = np.zeros((len(vpos), K, 2), np.int64)
for q, (u, v) in enumerate(vpos):
    cands = []
    for a_, b_ in ((u, v), (v, u)):
        for w in ix[ptr[a_]:ptr[a_ + 1]]:
            if w == b_ or w == a_:
                continue
            if not exists(np.array([min(b_, w) * n + max(b_, w)]))[0]:
                cands.append((b_, w))
    rng.shuffle(cands)
    if not cands:
        cands = [(u, int(rng.randint(n))), (v, int(rng.randint(n)))]
    while len(cands) < K:
        cands.append(cands[len(cands) % max(len(cands), 1)])
    pool[q] = np.array(cands[:K], np.int64)
np.save(f'{P}/cache/valid_neg.npy', pool)
print('hard valid pool', pool.shape)

keys = np.unique(np.concatenate([
    np.load(f'{CACHE}/keys.npy'),
    np.minimum(pool[:, :, 0], pool[:, :, 1]).ravel() * n + np.maximum(pool[:, :, 0], pool[:, :, 1]).ravel()]))
np.save(f'{P}/cache/keys.npy', keys)
print('keys', len(keys), '(+%d)' % (len(keys) - 4636534))
