import os, numpy as np, scipy.sparse as sp
from ablate_final_6ds import graph, vals, pq, crossfit_cdf, crossfit_means, asnc
HERE=os.path.dirname(os.path.abspath(__file__)); EXT=os.path.join(HERE,'external_runs')
for ds in ['coauthor_physics','ogbl_collab']:
    a,CN=graph(ds); vp=np.asarray(a['valid_pos']).reshape(-1,2); cp=vals(CN,vp)
    n=len(a['x']); tr=np.asarray(a['train'])
    g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; deg=np.asarray(g.sum(1)).ravel(); invlog=np.where(deg>1,1/np.log(np.maximum(deg,2)),0); invdeg=np.where(deg>0,1/np.maximum(deg,1),0)
    RA=(g@sp.diags(invdeg)@g).tocsr(); CNm=(g@g).tocsr()
    for pool in ['A_10_6_4','B_5_5_10','D_random2hop']:
        p=os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool))
        if not os.path.exists(p): continue
        negp=np.load(p,allow_pickle=True)['negative'].reshape(-1,2); cn=vals(CNm,negp).reshape(len(vp),20); ph=float((np.r_[cp,cn.ravel()]>=1).mean())
        # RA
        rp=vals(RA,vp); rn=vals(RA,negp).reshape(len(vp),20)
        print(ds,pool,'ph %.2f'%ph,'RA raw %.4f'%pq(rp,rn)['mrr'],'RA cdf %.4f'%pq(*crossfit_cdf(rp,rn,cp,cn,True))['mrr'],'RA mean %.4f'%pq(*crossfit_means(rp,rn,cp,cn))['mrr'])
        spth=os.path.join(EXT,ds,'GCN_DOT','seed0','scores.npz')
        if os.path.exists(spth):
            z=np.load(spth); gp=z['mix_%s_pos'%pool].astype(float); gn=z['mix_%s_neg'%pool].astype(float)
            print('  GCN raw %.4f cdf %.4f mean %.4f asnc %.4f'%(pq(gp,gn)['mrr'],pq(*crossfit_cdf(gp,gn,cp,cn,True))['mrr'],pq(*crossfit_means(gp,gn,cp,cn))['mrr'],asnc(gp,gn,cp,cn)[0]['mrr']))
