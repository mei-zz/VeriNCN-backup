"""Build valid_context_raw.npz for the hard validation keys, using the same formula as
run32.masked_context, while leaving the original 377k-key train context and norms untouched.
"""
import numpy as np, sys, os
from pathlib import Path

C = Path('/home/zhoulihui/DCDLP_MAIN/CITE_HARD')
DATA = C/'result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/data/FINAL/citeseer'
PBD = C/'HYPERGRAPH_RESEARCH/PBD_V30B/features/FINAL/citeseer'
CTX = C/'result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/router_features/FINAL/citeseer'
sys.path.insert(0, str(C/'HYPERGRAPH_RESEARCH/HMC_V15/runtime/HYPERGRAPH_RESEARCH/DA_NBR_V30A/scripts'))

with np.load(DATA/'valid_features.npz') as z:
    vk = z['keys'].copy(); off = z['offsets'].copy(); support = z['support'].copy(); freq = z['frequency'].copy()
with np.load(PBD/'valid.npz') as z:
    assert np.array_equal(vk, z['keys']), 'PBD_VALID_KEY_MISMATCH'
    static = z['static'].astype(np.float64)
with np.load(C/'result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/sealed_inputs/citeseer.npz') as z:
    train = z['train']
n = 3327
rows = np.r_[train[:, 0], train[:, 1]]; cols = np.r_[train[:, 1], train[:, 0]]
import scipy.sparse as sp
A = sp.csr_matrix((np.ones(len(rows), np.float32), (rows, cols)), shape=(n, n)); A.sum_duplicates(); A.data[:] = 1.; A.sort_indices()
degree = np.asarray(A.sum(1)).ravel()
u = vk // n; v = vk % n
present = np.asarray(A[u, v]).ravel() > 0
du = degree[u].astype(np.int64) - present.astype(np.int64)
dv = degree[v].astype(np.int64) - present.astype(np.int64)
P3 = np.rint(np.expm1(static[:, 0])).astype(np.int64)
P4 = np.rint(np.expm1(static[:, 1])).astype(np.int64)
tc = np.diff(off)
raw = np.c_[np.log1p(tc), np.log1p(support), np.log1p(P3), np.log1p(P4), np.log1p(du + dv), np.log1p(np.abs(du - dv))].astype(np.float32)
assert np.isfinite(raw).all() and (du >= 0).all() and (dv >= 0).all()
CTX.mkdir(parents=True, exist_ok=True)
if (CTX/'valid_context_raw.npz').exists() and not (CTX/'valid_context_raw.npz.orig').exists():
    os.replace(CTX/'valid_context_raw.npz', CTX/'valid_context_raw.npz.orig')
np.savez_compressed(CTX/'valid_context_raw.npz', keys=vk, context=raw, frequency=freq,
                    degree_u=du, degree_v=dv, P3=P3, P4=P4, token_count=tc, support=support)
print('VALID_CTX_OK', len(vk), 'du range', int(du.min()), int(du.max()), 'P3 nonzero', float((P3 > 0).mean()))
