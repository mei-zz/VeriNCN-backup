"""Workspace for hard-negative training: original keys + seed0 hard training negatives + pool A eval keys."""
import os, shutil, numpy as np

M = '/home/zhoulihui/DCDLP_MAIN'
H = f'{M}/HARD_TRAIN'
P = f'{H}/PAPER_OGBL_COLLAB_20261019'
SRC = f'{M}/PAPER_OGBL_COLLAB_20261019'
CACHE = f'{SRC}/cache'

os.makedirs(P, exist_ok=True)
for f in ['runner.py', 'features.py', 'frozen_graph_kernel.py', 'frozen_make_graph_tokens.py']:
    if not os.path.exists(f'{P}/{f}'):
        shutil.copy2(f'{SRC}/{f}', f'{P}/{f}')
os.makedirs(f'{P}/cache', exist_ok=True)
for f in ['x.npy', 'train.npy', 'valid_pos.npy', 'ptr.npy', 'ix.npy', 'valid_neg.npy',
          'negative_seed0.npy', 'negative_seed1.npy', 'negative_seed2.npy', 'norm_seed0.json']:
    if not os.path.exists(f'{P}/cache/{f}'):
        shutil.copy2(f'{CACHE}/{f}', f'{P}/cache/{f}')
shutil.copy2(f'{CACHE}/negative_hard_seed0.npy', f'{P}/cache/negative_hard_seed0.npy')
for d in ['PAPER_CONTEXT_CONTRAST_20261017', 'LINKMOE_ROUTING_20261018', 'HYPERGRAPH_RESEARCH']:
    if not os.path.exists(f'{H}/{d}'):
        os.symlink(f'{M}/{d}', f'{H}/{d}')

rp = f'{P}/runner.py'
s = open(rp).read()
if '/dev/shm/DCDLP_COLLAB_20261019' in s:
    open(rp, 'w').write(s.replace('/dev/shm/DCDLP_COLLAB_20261019', '/dev/shm/DCDLP_COLLAB_TRAIN'))

n = 235868
base = np.load(f'{CACHE}/keys.npy')
hard = np.load(f'{P}/cache/negative_hard_seed0.npy')
poolA = np.load(f'{M}/HARD_EVAL/PAPER_OGBL_COLLAB_20261019/cache/valid_neg.npy').reshape(-1, 2)
k_hard = np.minimum(hard[:, 0], hard[:, 1]) * n + np.maximum(hard[:, 0], hard[:, 1])
k_pool = np.minimum(poolA[:, 0], poolA[:, 1]) * n + np.maximum(poolA[:, 0], poolA[:, 1])
keys = np.unique(np.concatenate([base, k_hard, k_pool]))
np.save(f'{P}/cache/keys.npy', keys)
print('keys', len(keys), 'base', len(base), 'hard', len(k_hard), 'poolA', len(k_pool))
