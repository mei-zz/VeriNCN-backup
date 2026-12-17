"""Structural conformal calibration: empirical CDF within CN (x degree) cells."""
import os,json,numpy as np,scipy.sparse as sp
HERE=os.path.dirname(os.path.abspath(__file__)); SNAP=os.path.dirname(HERE); DATA=os.path.join(SNAP,'DATASETS','citation'); RUNS=os.path.join(HERE,'resp_hn_runs')
def load(ds):
    z=np.load(os.path.join(DATA,ds+'.npz')); return {k:z[k] for k in ('x','train','valid_pos','valid_neg')}
def graph(ds):
    a=load(ds); n=len(a['x']); tr=np.asarray(a['train']); g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; g.sort_indices(); deg=np.asarray(g.sum(1)).ravel(); return a,(g@g).tocsr(),deg
def vals(M,p):
    p=np.asarray(p).reshape(-1,2); return np.asarray(M[p[:,0],p[:,1]]).ravel().astype(np.float64)
def metric(pos,neg):
    r=1+(neg>pos[:,None]).sum(1)+0.5*(neg==pos[:,None]).sum(1); return float((1/r).mean())
def cell(cn,deg=None,use_deg=False):
    b=np.minimum(cn.astype(int),2)
    if not use_deg: return b
    db=np.digitize(deg,[np.quantile(deg,.33),np.quantile(deg,.66)])
    return b*3+db
def cv_cdf(pos,neg,cp,cn,dp,dn,use_deg=False,folds=5):
    q,k=neg.shape; pp=pos.copy(); nn=neg.copy(); fold=np.arange(q)%folds
    for f in range(folds):
        tr=np.where(fold!=f)[0]; te=np.where(fold==f)[0]
        sc=[]; cc=[]
        for i in tr:
            s=np.r_[pos[i],neg[i]]; c=np.r_[cp[i],cn[i]]; d=np.r_[dp[i],dn[i]] if use_deg else None
            sc.append(s); cc.append(cell(c,d,use_deg))
        sc=np.concatenate(sc); cc=np.concatenate(cc); ref={}
        for c in np.unique(cc): ref[c]=np.sort(sc[cc==c])
        for i in te:
            s=np.r_[pos[i],neg[i]]; c=np.r_[cp[i],cn[i]]; d=np.r_[dp[i],dn[i]] if use_deg else None; cb=cell(c,d,use_deg)
            u=np.empty_like(s)
            for c in np.unique(cb):
                arr=ref.get(c,None)
                if arr is None or len(arr)==0: u[cb==c]=s[cb==c]; continue
                x=s[cb==c]; lo=np.searchsorted(arr,x,'left'); hi=np.searchsorted(arr,x,'right')
                u[cb==c]=(lo+hi)/2.0/len(arr)
            pp[i]=u[0]; nn[i]=u[1:]
    return metric(pp,nn)
out=[]
for ds in ['citeseer','cora']:
    a,CN,deg=graph(ds); vp=np.asarray(a['valid_pos']).reshape(-1,2); cp=vals(CN,vp); dp=deg[vp[:,0]]+deg[vp[:,1]]
    for arm in ['M0','RAW_SET']:
        for pool in ['A_10_6_4','D_random2hop']:
            rows=[]
            for seed in [0,1,2,3,4]:
                pth=os.path.join(RUNS,ds,arm+'_mix','seed%d'%seed,'scores.npz')
                if not os.path.exists(pth): continue
                z=np.load(pth); pos=z['mix_%s_pos'%pool].astype(np.float64); neg=z['mix_%s_neg'%pool].astype(np.float64)
                npairs=np.load(os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool)),allow_pickle=True)['negative'].reshape(-1,2); cn=vals(CN,npairs).reshape(len(vp),20); dn=(deg[npairs[:,0]]+deg[npairs[:,1]]).reshape(len(vp),20)
                r={'raw':metric(pos,neg),'cdf_cn':cv_cdf(pos,neg,cp,cn,dp,dn,False),'cdf_cn_deg':cv_cdf(pos,neg,cp,cn,dp,dn,True)}
                rows.append(r)
            if rows:
                agg={k:float(np.mean([r[k] for r in rows])) for k in rows[0]}; out.append(dict(dataset=ds,arm=arm,pool=pool,n=len(rows),mrr=agg)); print(ds,arm,pool,'n',len(rows),' '.join('%s %.4f'%(k,v) for k,v in agg.items()))
json.dump(out,open(os.path.join(HERE,'SCC_ABLATIONS.json'),'w'),indent=2)
