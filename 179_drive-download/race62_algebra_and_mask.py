# coding: utf-8
"""Small train-only numerical prechecks, never a learned ranking comparison."""
from pathlib import Path
import json,time
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from race62_inventory import guarded_connect,BASE

def solve_pair(a,u,v,alpha=.15):
    deg=np.asarray(a.sum(1)).reshape(-1);n=a.shape[0]
    inv=np.zeros(n);inv[deg>0]=1/deg[deg>0]
    p=sparse.diags(inv).dot(a).tocsr()
    # Absorbing isolated nodes, with the same policy before and after masking.
    p=p+sparse.diags((deg==0).astype(float))
    m=(sparse.eye(n)-(1-alpha)*p.T).tocsc();lu=splu(m)
    rhs=np.zeros((n,2));rhs[u,0]=alpha;rhs[v,1]=alpha
    sol=lu.solve(rhs)
    return deg,sol[v,0],sol[u,1],float(np.max(abs(m.dot(sol)-rhs)))

if __name__=='__main__':
    started=time.time();path=BASE/'CORA_EXISTING_TRAIN_VALID_ONLY.npz'
    c=guarded_connect(1)
    try:
        s=c.open_sftp()
        if path.exists():raise RuntimeError('Do not overwrite existing input copy')
        s.get('/home/zhoulihui/DCDLP-main/HYPERGRAPH_RESEARCH/PBD_V30B/sealed_inputs/cora.npz',str(path));s.close()
    finally:c.close()
    with np.load(path,allow_pickle=False) as z:
        assert set(z.files)=={'x','train','valid_pos','valid_neg'}
        tr=z['train'];n=z['x'].shape[0]
    u,v=tr.T;a=sparse.csr_matrix((np.ones(2*len(tr)),(np.r_[u,v],np.r_[v,u])),shape=(n,n));a.sum_duplicates();a.data[:]=1
    d=np.asarray(a.sum(1)).reshape(-1)
    selected=[(int(u),int(v)) for u,v in tr if d[u]>1 and d[v]>1][:8]
    rows=[]
    for u,v in selected:
        dd,f,b,err=solve_pair(a,u,v)
        masked=a.tolil(copy=True);masked[u,v]=0;masked[v,u]=0;masked=masked.tocsr();masked.eliminate_zeros()
        dm,fm,bm,errm=solve_pair(masked,u,v)
        assert masked[u,v]==0 and masked[v,u]==0
        rows.append(dict(u=u,v=v,ppr_u_v_before=f,ppr_v_u_before=b,ppr_u_v_after=fm,ppr_v_u_after=bm,normalised_reversibility_error_before=abs(f/dd[v]-b/dd[u]),normalised_reversibility_error_after=abs(fm/dm[v]-bm/dm[u]),equation_error=max(err,errm),deleted_both_directions=True))
    # Exact coefficient map: affine residualization + unconstrained linear head
    # has the same hypothesis class as direct context/evidence concatenation.
    rng=np.random.RandomState(20261062);context=rng.normal(size=(200,7));evidence=rng.normal(size=(200,4));A=rng.normal(size=(7,4));a0=rng.normal(size=4);bc=rng.normal(size=7);br=rng.normal(size=4);bias=.3
    residual=evidence-context.dot(A)-a0
    residual_score=context.dot(bc)+residual.dot(br)+bias
    direct_score=context.dot(bc-A.dot(br))+evidence.dot(br)+bias-a0.dot(br)
    eq=float(abs(residual_score-direct_score).max());assert eq<1e-12
    report=dict(state='PARTIAL_NUMERIC_PRECHECK_COMPLETE',dataset='cora',alpha_teleport=.15,rows=rows,max_reversibility_error=max(max(r['normalised_reversibility_error_before'],r['normalised_reversibility_error_after']) for r in rows),affine_residual_direct_equivalence_error=eq,examples_not_representative_performance=True,train_fits=0,test_opened=False,elapsed_seconds=time.time()-started)
    with (BASE/'PPR_MASK_AND_RESIDUAL_ALGEBRA_CHECK.json').open('x',encoding='utf8') as f:json.dump(report,f,indent=2)
    print(json.dumps({k:v for k,v in report.items() if k!='rows'}))
