import os, json, numpy as np, scipy.sparse as sp
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(os.path.dirname(HERE),'DATASETS','citation'); RUNS=os.path.join(HERE,'resp_hn_runs')
def mrr(p,n): return float((1/(1+(n<p[:,None]).sum(1)+.5*(n==p[:,None]).sum(1))).mean())
for ds in ['citeseer','cora']:
    z=np.load(os.path.join(DATA,ds+'.npz')); tr=np.asarray(z['train']); t=np.load(os.path.join(DATA,'test_%s.npz'%ds)); tp=np.asarray(t['test_pos']).reshape(-1,2); tn=np.asarray(t['test_neg']).reshape(-1,20,2)
    n=int(max(tr.max(),tp.max(),tn.max()))+1
    g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; deg=np.asarray(g.sum(1)).ravel(); CN=(g@g).tocsr(); invd=np.where(deg>0,1/np.maximum(deg,1),0); RA=(g@sp.diags(invd)@g).tocsr()
    def sc(M,a): a=a.reshape(-1,2); return np.asarray(M[a[:,0],a[:,1]]).ravel()
    cp=sc(CN,tp); cn=sc(CN,tn).reshape(-1,20); rp=sc(RA,tp); rn=sc(RA,tn).reshape(-1,20)
    dmin=np.minimum(deg[tp[:,0]],deg[tp[:,1]]); bucket=np.digitize(dmin,[1,3,6,21])
    print(ds,'counts',np.bincount(bucket,minlength=5),flush=True)
    for name,p,nn in [('CN',cp,cn),('RA',rp,rn)]:
        print(name,[round(mrr(p[bucket==b],nn[bucket==b]),4) if (bucket==b).sum() else None for b in range(5)],flush=True)
    for arm in ['M0_mix','MIX_HN_M0_anneal50']:
        per=[]
        for seed in [0,1,2]:
            pth=os.path.join(RUNS,ds,arm,'seed%d'%seed,'scores.npz')
            if not os.path.exists(pth): continue
            zz=np.load(pth); p=zz['test_random_pos'].astype(float); nn=zz['test_random_neg'].astype(float)
            per.append([mrr(p[bucket==b],nn[bucket==b]) if (bucket==b).sum() else np.nan for b in range(5)])
        if per: print(arm,'n',len(per),np.round(np.nanmean(per,0),4),flush=True)
