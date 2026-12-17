"""Build 2-hop (CN>=1) hard negatives for ogbl-collab training edges.

For each training occurrence (u,v): sample a neighbour w of v (w != u) such that
(u,w) is not a training edge -> (u,w) is a non-edge sharing at least one neighbour.
Falls back to the existing uniform negative when no such w is found.
"""
import numpy as np, time, os

CACHE = '/home/zhoulihui/DCDLP_MAIN/PAPER_OGBL_COLLAB_20261019/cache'
train = np.load(f'{CACHE}/train.npy')
ptr = np.load(f'{CACHE}/ptr.npy'); ix = np.load(f'{CACHE}/ix.npy')
n = len(np.load(f'{CACHE}/x.npy', mmap_mode='r'))
deg = np.diff(ptr)
print('edges', len(train), 'nodes', n, 'mean deg', round(float(deg.mean()), 2))

tk = np.minimum(train[:, 0], train[:, 1]) * n + np.maximum(train[:, 0], train[:, 1])
tk.sort()


def in_train(a, b):
    k = np.minimum(a, b) * n + np.maximum(a, b)
    i = np.searchsorted(tk, k)
    i = np.clip(i, 0, len(tk) - 1)
    return tk[i] == k


for seed in (0, 1, 2):
    rng = np.random.RandomState(20261022 + seed)
    uniform = np.load(f'{CACHE}/negative_seed{seed}.npy')
    u = train[:, 0]; v = train[:, 1]
    hard = np.empty_like(train)
    ok = np.zeros(len(train), bool)
    for attempt in range(4):
        # direction: 0 -> keep u, replace v by a neighbour of v; 1 -> symmetric
        flip = rng.rand(len(train)) < 0.5
        a = np.where(flip, v, u)
        b = np.where(flip, u, v)
        d = deg[a]
        valid = d > 0
        pick = np.minimum((rng.rand(len(train)) * np.maximum(d, 1)).astype(np.int64), np.maximum(d - 1, 0))
        w = ix[ptr[a] + pick]
        cand_ok = valid & (w != b) & (~in_train(b, w)) & (~ok)
        hard[cand_ok] = np.column_stack((b[cand_ok], w[cand_ok]))
        ok |= cand_ok

    # 50/50 mix: only half the occurrences use a hard negative (triadic-closure guard)
    use_hard = rng.rand(len(train)) < 0.5
    hard = np.where(use_hard[:, None] & ok[:, None], hard, uniform)
    ok = use_hard & ok
    assert hard.shape == uniform.shape
    overlap_edges = in_train(hard[:, 0], hard[:, 1]).sum()
    sh = np.minimum(hard[:, 0], hard[:, 1]) * n + np.maximum(hard[:, 0], hard[:, 1])
    dups = (np.diff(np.sort(sh)) == 0).mean()
    np.save(f'{CACHE}/negative_hard_seed{seed}.npy', hard)
    print(f'seed{seed}: hard accepted {ok.mean()*100:.2f}%  train-edge collisions {int(overlap_edges)}  '
          f'duplicate rate {dups*100:.2f}%  -> negative_hard_seed{seed}.npy')
