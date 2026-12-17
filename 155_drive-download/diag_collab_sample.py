import os, numpy as np, scipy.sparse as sp
from ablate_final_6ds import vals, pq, crossfit_cdf, crossfit_means
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(os.path.dirname(HERE),'DATASETS','citation')
ds='ogbl_collab'; z=np.load(os.path.join(DATA,ds+'.npz')); tr=np.asarray(z['train']); vp=np.asarray(z['valid_pos']).reshape(-1,2); n=int(max(tr.max(),vp.max()))+1
g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; deg=np.asarray(g.sum(1)).ravel(); inv=np.where(deg>0,1/np.maximum(deg,1),0); RA=(g@sp.diags(inv)@g).tocsr(); CN=(g@g).tocsr()
rng=np.random.RandomState(1); idx=rng.choice(len(vp),size=5000,replace=False); vp=vp[idx]; cp=vals(CN,vp); rp=vals(RA,vp)
for pool in ['A_10_6_4','B_5_5_10','D_random2hop']:
    p=os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool)); negp=np.load(p,allow_pickle=True)['negative'].reshape(-1,2)
    # valid pool negatives are aligned to full vp; need reselect by idx
    negp=negp.reshape(len(z['valid_pos']),20,2)[idx].reshape(-1,2)
    cn=vals(CN,negp).reshape(len(vp),20); rn=vals(RA,negp).reshape(len(vp),20)
    print(pool,'RA raw %.4f cdf %.4f mean %.4f'%(pq(rp,rn)['mrr'],pq(*crossfit_cdf(rp,rn,cp,cn,True))['mrr'],pq(*crossfit_means(rp,rn,cp,cn))['mrr']),flush=True)
