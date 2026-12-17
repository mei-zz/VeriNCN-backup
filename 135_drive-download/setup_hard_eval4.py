"""Workspace for the corrected CN>=1 pool evaluation (shared flat pool)."""
import os, shutil, numpy as np

M = '/home/zhoulihui/DCDLP_MAIN'
H = f'{M}/HARD_EVAL4'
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
    open(rp, 'w').write(s.replace('/dev/shm/DCDLP_COLLAB_20261019', '/dev/shm/DCDLP_COLLAB_HARD4'))
    open(f'{P}/cache/.patched', 'w').write('1')

pool = np.load(f'{M}/CORRECT_POOL_20261022.npy').astype(np.int64)
np.save(f'{P}/cache/valid_neg.npy', pool)
base = np.load(f'{CACHE}/keys.npy')
n = 235868
k_pool = np.minimum(pool[:, 0], pool[:, 1]) * n + np.maximum(pool[:, 0], pool[:, 1])
keys = np.unique(np.concatenate([base, k_pool]))
np.save(f'{P}/cache/keys.npy', keys)
print('pool', pool.shape, 'keys', len(keys), '(+%d)' % (len(keys) - len(base)))
