import sys, numpy as np, torch
sys.path.insert(0, '/home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021')
import runner as R

a = R.arrays()
model, old, _, data, tr, scope, initial = R.c.make_ncnc(a, 0, 'Proposed')
w = R.Wrapped(old, 0, 'RESP_SET').cuda(); w.eval()
h = model(data.x, data.adj_t)
pairs = torch.as_tensor(np.array(a['valid_pos'][:8]), device='cuda').T
with torch.no_grad():
    base = old(h, data.adj_t, pairs)
    out = w(h, data.adj_t, pairs)
print('base', tuple(base.shape), 'wrapped', tuple(out.shape))
