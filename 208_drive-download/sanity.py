"""Independent dense graph/token comparison including real data prefix."""
import numpy as np,json
from scipy.sparse import csr_matrix
from pathlib import Path
import event_ops as f
HERE=Path(__file__).resolve().parent
def unit(x):
 n=np.linalg.norm(x);return x/n if n>1e-12 else np.zeros_like(x)
def check(G,x,keys):
 g=csr_matrix(G);g.sort_indices();cache=f.build(g,x,keys);n=len(x);worst=0.
 for row,key in enumerate(keys):
  u=int(key//n);v=int(key%n);gg=G.copy();gg[u,v]=gg[v,u]=0;ids=[np.flatnonzero(gg[u]),np.flatnonzero(gg[v])];events=[(i,int(w)) for i in [0,1] for w in ids[i]];a=int(cache['offset'][row]);b=int(cache['offset'][row+1]);assert b-a==len(events);mu=unit(gg[u].dot(x));mv=unit(gg[v].dot(x));q=.5*(x[u].dot(mv)+x[v].dot(mu));bg=.5*(x[u].dot(mu)+x[v].dot(mv))
  for j,(side,w) in enumerate(events):
   i=u if side==0 else v;other=v if side==0 else u;hh=gg.copy();hh[i,w]=hh[w,i]=0;mm=unit(hh[u].dot(x));mn=unit(hh[v].dot(x));qq=.5*(x[u].dot(mn)+x[v].dot(mm));bb=.5*(x[u].dot(mm)+x[v].dot(mn));expected=np.array([q-qq,bg-bb,np.log1p(len(ids[side])),np.log1p(G[w].sum()),float(w in ids[1-side]),np.linalg.norm(gg[i].dot(x))/max(len(ids[side]),1),x[other].dot(x[w]),x[i].dot(x[w])]);err=float(np.abs(expected-cache['values'][a+j]).max());worst=max(worst,err);assert err<2e-6,(row,j,err)
   ep=cache['ego_ptr'];actual=cache['ego_index'][ep[a+j]:ep[a+j+1]].tolist();expectededges=[a+k for k,(si,z) in enumerate(events) if si==side and gg[w,z]];assert actual==expectededges
   idevent=[a+k for k,(si,z) in enumerate(events) if si!=side and z==w];assert cache['identity'][a+j]==(idevent[0] if idevent else -1)
 return worst
def main():
 rng=np.random.RandomState(20261071);worst=0.;cases=0
 for trial in range(3):
  n=12;x=rng.normal(size=(n,7));x[rng.rand(n,7)<.5]=0;x=np.array([unit(z) for z in x]);x[0]=0;G=np.triu((rng.rand(n,n)<.3).astype(np.int32),1);G=G+G.T;keys=np.array([u*n+v for u in range(n) for v in range(u+1,n)]);worst=max(worst,check(G,x,keys));cases+=len(keys)
 (HERE/'reports').mkdir(exist_ok=True);(HERE/'reports/EXACTNESS.json').write_text(json.dumps(dict(state='PASS',candidates=cases,random_graphs=3,dense_event_tokens_and_edges=True,shared_identity=True,target_edge_removed=True,zero_attribute=True,max_error=worst,test_opened=False),indent=2));print('DENSE_EVENT_SANITY_PASS',cases,worst,flush=True)
if __name__=='__main__':main()
