import os, numpy as np, scipy.sparse as sp
from ablate_final_6ds import graph, vals, pq, crossfit_cdf, crossfit_means, asnc
HERE=os.path.dirname(os.path.abspath(__file__)); EXT=os.path.join(HERE,'external_runs')
ds='coauthor_physics'; a,CN=graph(ds); vp=np.asarray(a['valid_pos']).reshape(-1,2); cp=vals(CN,vp); n=len(a['x']); tr=np.asarray(a['train'])
g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; deg=np.asarray(g.sum(1)).ravel(); invdeg=np.where(deg>0,1/np.maximum(deg,1),0); RA=(g@sp.diags(invdeg)@g).tocsr()
for pool in ['A_10_6_4','B_5_5_10','D_random2hop']:
    negp=np.load(os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool)),allow_pickle=True)['negative'].reshape(-1,2); cn=vals(CN,negp).reshape(len(vp),20)
    rp=vals(RA,vp); rn=vals(RA,negp).reshape(len(vp),20)
    print(pool,'RA raw %.4f cdf %.4f mean %.4f'%(pq(rp,rn)['mrr'],pq(*crossfit_cdf(rp,rn,cp,cn,True))['mrr'],pq(*crossfit_means(rp,rn,cp,cn))['mrr']),flush=True)
    z=np.load(os.path.join(EXT,ds,'GCN_DOT','seed0','scores.npz')); gp=z['mix_%s_pos'%pool].astype(float); gn=z['mix_%s_neg'%pool].astype(float)
    print(' GCN raw %.4f cdf %.4f mean %.4f asnc %.4f'%(pq(gp,gn)['mrr'],pq(*crossfit_cdf(gp,gn,cp,cn,True))['mrr'],pq(*crossfit_means(gp,gn,cp,cn))['mrr'],asnc(gp,gn,cp,cn)[0]['mrr']),flush=True)
