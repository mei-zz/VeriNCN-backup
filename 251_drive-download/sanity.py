import numpy as np
from scipy.sparse import csr_matrix
import role_features as f
from pathlib import Path
import json
rng=np.random.RandomState(20261020);g=(rng.rand(17,17)<.25);g=np.triu(g,1);g=csr_matrix(g+g.T);x=rng.randn(17,7);x/=np.linalg.norm(x,axis=1,keepdims=True);s=csr_matrix(x);pairs=np.array([(u,v) for u in range(17) for v in range(u+1,17)])
raw=f.many(g.indptr,g.indices,s.indptr,s.indices,s.data,x,pairs);assert np.allclose(raw[:,:4],f.brute(g,x,pairs),atol=2e-7);assert np.array_equal(raw,f.many(g.indptr,g.indices,s.indptr,s.indices,s.data,x,pairs[:,::-1].copy()))
for k,(u,v) in enumerate(pairs):
 gg=g.tolil();gg[u,v]=0;gg[v,u]=0;gg=gg.tocsr();z=f.many(gg.indptr,gg.indices,s.indptr,s.indices,s.data,x,pairs[k:k+1]);assert np.array_equal(z,raw[k:k+1])
p=Path(__file__).resolve().parent/'reports/TOY_SANITY.json';p.parent.mkdir(exist_ok=True);p.write_text(json.dumps(dict(state='PASS',pairs=len(pairs),brute_force=True,swap=True,target_edge_deletion=True,test_opened=False),indent=2));print('TOY_SANITY_PASS',flush=True)
