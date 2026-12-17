"""Zero-training evidence reorganization and numerical representation example."""
import json,csv,statistics
from pathlib import Path
import numpy as np
ROOT=Path('E:/Z/后续实验结果_20261018');A=ROOT/'39_L3_RESEARCH_REDIRECTION_20261021';A.mkdir(parents=True,exist_ok=True)
names=['SIGNED_REDUNDANCY','SHARED_COMPENSATION','DIRECTIONAL_LEVERAGE','MATCHED_REPLACEMENT','PROVENANCE_INFLUENCE','CROSS_SELF_CANCELLATION','TAYLOR_REMAINDER','ROLE_COALITION','PAIR_SYNERGY','EGO_INFLUENCE'];dslist=['cora','pubmed','citeseer'];rows=list(csv.DictReader((ROOT/'37_L3_LOO_TEN100_20261021/reports/ALL_MEAN_SD.csv').open(encoding='utf-8-sig')));ext=list(csv.DictReader((ROOT/'37_L3_LOO_TEN100_20261021/complete_analysis/EXTERNAL100_PER_SEED.csv').open(encoding='utf-8-sig')));comparisons=[]
for ds in dslist:
 for name in names:
  cur=next(z for z in rows if z['dataset']==ds and z['arm']==name)
  for ctrl in ['NCNC','BUDDY']:
   for m in ['mrr','ap']:
    ref=statistics.mean(float(z[m]) for z in ext if z['dataset']==ds and z['arm']==ctrl);comparisons.append(dict(dataset=ds,candidate=name,baseline=ctrl,metric=m,candidate_mean=float(cur[m]),baseline_mean=ref,delta=float(cur[m])-ref))
with (A/'ALL_TEN_EXTERNAL_COMPARISONS.csv').open('w',newline='',encoding='utf-8-sig') as z:w=csv.DictWriter(z,fieldnames=list(comparisons[0]));w.writeheader();w.writerows(comparisons)
coverage={}
for ds in dslist:
 folder=ROOT/'37_L3_LOO_TEN100_20261021'
 with np.load(folder/'cache'/ds/'valid.npz') as z:keys=z['keys'];diag=z['diagnostics']
 with np.load(folder/'reports'/('VALID_PAIR_INDEX_'+ds+'.npz')) as z:n=int(z['n']);pp=z['positive'];nn=z['negative']
 active=(diag[:,6]>0)|(diag[:,1]>0)
 def ids(p):
  k=np.minimum(p[...,0],p[...,1])*n+np.maximum(p[...,0],p[...,1]);ix=np.searchsorted(keys,k);assert np.array_equal(keys[ix],k);return ix
 pi=ids(pp);ni=ids(nn);counts=diag[:,0].astype(np.float64)
 coverage[ds]=dict(unique_candidates=len(keys),ego_or_shared_identity_nonempty_fraction=float(active.mean()),positive_queries=len(pp),positive_graph_nonempty_fraction=float(active[pi].mean()),negative_occurrences=ni.size,negative_graph_nonempty_fraction=float(active[ni].mean()),event_count_quantiles=np.quantile(counts,[0,.5,.9,.99,1]).tolist(),total_validation_event_nodes=int(counts.sum()),minimum_static_event_bytes_6floats_plus_id=int(counts.sum()*28),scope='existing unique validation candidates only; graph has per-side ego edges and shared-witness identity links; no cost/coverage claim for collab or full training population')
def unit(x):
 norm=np.linalg.norm(x);return x/norm if norm>1e-12 else np.zeros_like(x)
G=np.zeros((7,7),np.int32)
for u,v in [(0,2),(0,3),(0,4),(0,5),(2,3),(3,4),(4,5),(5,2),(1,6)]:G[u,v]=G[v,u]=1
results=[]
for label,attrs in [('ABAB',[0,1,0,1]),('AABB',[0,0,1,1])]:
 X=np.zeros((7,2));X[0,0]=1;X[1,1]=1;X[6,0]=1
 for node,which in zip(range(2,6),attrs):X[node,which]=1
 def qb(g):
  mu=unit(g[0].dot(X));mv=unit(g[1].dot(X));return .5*(X[0].dot(mv)+X[1].dot(mu)),.5*(X[0].dot(mu)+X[1].dot(mv))
 q,b=qb(G);events=[];delta={}
 for side in [0,1]:
  for w in np.flatnonzero(G[side]):
   gg=G.copy();gg[side,w]=gg[w,side]=0;qq,bb=qb(gg);events.append([float(q-qq),float(b-bb),float((q-b)-(qq-bb))]);delta[(side,int(w))]=events[-1][2]
 edge_product=sum(delta[(0,u)]*delta[(0,v)] for u,v in [(2,3),(3,4),(4,5),(5,2)]);readout=sum(max(2*delta[(0,u)]+sum(delta[(0,int(v))] for v in np.flatnonzero(G[u]) if v in [2,3,4,5]),0) for u in [2,3,4,5])/4
 results.append(dict(configuration=label,old_r=float(q-b),endpoint_degrees=[4,1],common_neighbors=0,role_size=[0,0],loo_extrema=[max(z[2] for z in events),max(-z[2] for z in events)],response_multiset=sorted(np.round(events,14).tolist()),ego_response_edge_product=float(edge_product),one_layer_example_mean_relu_2self_plus_neighbors=float(readout),A_induced_edges=sum(int(attrs[u-2]==0 and attrs[v-2]==0) for u,v in [(2,3),(3,4),(4,5),(5,2)])))
assert results[0]['response_multiset']==results[1]['response_multiset'];assert np.allclose([z['old_r'] for z in results],[.5,.5]);assert np.allclose([z['ego_response_edge_product'] for z in results],[-.2,0])
evidence=dict(external_mean_comparisons=len(comparisons),external_positive_comparisons=sum(z['delta']>0 for z in comparisons),retention_standard='external competitiveness may preserve a full-system candidate even when below originalL3; requires separate scoped contribution evidence',coverage=coverage,toy=dict(results=results,legal_unit_attributes=True,what_proved='same degree/CN/ROLE_SIZE and complete response multiset can have different response-topology alignment',what_not_proved='RAW attribute graph GNN AND existing EGO response statistic already distinguish this pair; does not prove new neural model necessary or original information unavailable to old full input'),new_training=False,test_opened=False)
(A/'ZERO_TRAINING_EVIDENCE.json').write_text(json.dumps(evidence,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(dict(external_comparisons=len(comparisons),positive=sum(z['delta']>0 for z in comparisons),coverage=coverage,toy_edge_products=[z['ego_response_edge_product'] for z in results],new_training=False),ensure_ascii=False))
