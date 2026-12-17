import os, sys, numpy as np, torch
sys.path.insert(0, '/home/zhoulihui/DCDLP_MAIN/L3_COLLAB_ANCHOR_20261022')
import anchor_runner as R

a = R.arrays()
model, old, _, data, tr, scope, initial = R.c.make_ncnc(a, 0, 'Proposed')
model.eval(); old.eval()
h = model(data.x, data.adj_t)
pairs = torch.as_tensor(np.array(a['valid_pos'][:8]), device='cuda').T
with torch.no_grad():
    out = old(h, data.adj_t, pairs)
print('old out shape', tuple(out.shape))

print('base is 1-D per pair' if out.ndim==1 else f'base returns {out.ndim}-D')
