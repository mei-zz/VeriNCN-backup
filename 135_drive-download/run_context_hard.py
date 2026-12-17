"""Rebuild the citation context cache on the hard-pool sealed inputs (runtime monkeypatch)."""
import sys, numpy as np
from pathlib import Path
C = Path('/home/zhoulihui/DCDLP_MAIN/CITE_HARD')
sys.path.insert(0, str(C/'PAPER_THREE_INNOVATIONS_FINAL_20261017'))
import common as c
c.verify_lock()
V = c.runtime()
mod = sys.modules.get('three_i_original_inputs')
sealed = C/'HYPERGRAPH_RESEARCH/PBD_V30B/sealed_inputs'
def input_arrays(phase, ds):
    with np.load(sealed/f'{ds}.npz') as z:
        return {k: z[k].copy() for k in ('x','train','valid_pos','valid_neg')}
mod.input_arrays = input_arrays
V.input_arrays = input_arrays
print('patched input_arrays; building context for citeseer', flush=True)
r = c.prepare_context('citeseer')
print('CONTEXT_OK', str(r)[:200])
