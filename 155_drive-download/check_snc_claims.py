"""Check SNC per-query AP/AUC, tie rates, and no-harm on random/hard pools."""
import os,json,numpy as np,scipy.sparse as sp
HERE=os.path.dirname(os.path.abspath(__file__)); SNAP=os.path.dirname(HERE); DATA=os.path.join(SNAP,'DATASETS','citation'); RUNS=os.path.join(HERE,'resp_hn_runs')
def load(ds):
    z=np.load(os.path.join(DATA,ds+'.npz')); return {k:z[k] for k in ('x','train','valid_pos','valid_neg')}
def graph(ds):
    a=load(ds); n=len(a['x']); tr=np.asarray(a['train']); g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; g.sort_indices(); return a,(g@g).tocsr()
def vals(M,p):
    p=np.asarray(p).reshape(-1,2); return np.asarray(M[p[:,0],p[:,1]]).ravel().astype(np.float64)
def pq(pos,neg):
    q,k=neg.shape; mrr=[]; ap=[]; auc=[]
    for i in range(q):
        s=np.r_[pos[i],neg[i]]; y=np.r_[1,np.zeros(k)]; r=1+(neg[i]>pos[i]).sum()+0.5*(neg[i]==pos[i]).sum(); mrr.append(1/r)
        o=np.argsort(-s,kind='stable'); yy=y[o]; tp=np.cumsum(yy); ap.append(float((tp/np.arange(1,k+2)*yy).sum()))
        auc.append(float(((neg[i]<pos[i]).sum()+0.5*(neg[i]==pos[i]).sum())/k))
    return dict(mrr=float(np.mean(mrr)),ap=float(np.mean(ap)),auc=float(np.mean(auc)),tie_rate=float(np.mean([ (neg[i]==pos[i]).sum()/k for i in range(q)])))
def cdf_u(s,c,refs):
    u=np.empty_like(s,dtype=np.float64)
    for k in np.unique(c):
        arr=refs.get(k); x=s[c==k]
        if arr is None or len(arr)==0: u[c==k]=x; continue
        lo=np.searchsorted(arr,x,'left'); hi=np.searchsorted(arr,x,'right'); u[c==k]=(lo+hi)/2/len(arr)
    return u
def snc_pred(pos,neg,cp,cn,tau=.2,folds=5):
    q,k=neg.shape; pp=pos.copy(); nn=neg.copy(); allcn=np.r_[cp,np.asarray(cn).ravel()]; ph=float((allcn>=1).mean())
    if ph<0.25: return pp,nn,ph
    fold=np.arange(q)%folds
    for f in range(folds):
        tr=np.where(fold!=f)[0]; te=np.where(fold==f)[0]; sc=[]; cc=[]
        for i in tr: sc.append(np.r_[pos[i],neg[i]]); cc.append(np.minimum(np.r_[cp[i],cn[i]].astype(int),2))
        sc=np.concatenate(sc); cc=np.concatenate(cc); refs={c:np.sort(sc[cc==c]) for c in np.unique(cc)}
        for i in te:
            s=np.r_[pos[i],neg[i]]; c=np.r_[cp[i],cn[i]]; counts=[int(((c>=2) if b==2 else (c==b)).sum()) for b in [0,1,2]]; d=1-max(counts)/len(c)
            if d<tau: pp[i]=s[0]; nn[i]=s[1:]; continue
            u=cdf_u(s,np.minimum(c.astype(int),2),refs); pp[i]=u[0]; nn[i]=u[1:]
    return pp,nn,ph
out=[]
for ds in ['citeseer','cora','pubmed']:
    a,CN=graph(ds); vp=np.asarray(a['valid_pos']).reshape(-1,2); cp=vals(CN,vp)
    for arm in ['M0','RAW_SET']:
        for pool in ['random','A_10_6_4','D_random2hop']:
            rows=[]
            for seed in [0,1,2,3,4]:
                pth=os.path.join(RUNS,ds,arm+'_mix','seed%d'%seed,'scores.npz')
                if not os.path.exists(pth): continue
                z=np.load(pth); key=('random' if pool=='random' else 'mix_%s'%pool)
                pos=z[key+'_pos'].astype(np.float64); neg=z[key+'_neg'].astype(np.float64)
                if pool=='random': npairs=np.asarray(a['valid_neg']).reshape(-1,2)
                else: npairs=np.load(os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool)),allow_pickle=True)['negative'].reshape(-1,2)
                cn=vals(CN,npairs).reshape(len(vp),20); raw=pq(pos,neg); pp,nn,ph=snc_pred(pos,neg,cp,cn); cal=pq(pp,nn); rows.append(dict(seed=seed,raw=raw,cal=cal,pool_phard=ph))
            if rows:
                agg={k:{m:float(np.mean([r[k][m] for r in rows])) for m in ['mrr','ap','auc','tie_rate']} for k in ['raw','cal']}
                out.append(dict(dataset=ds,arm=arm,pool=pool,n=len(rows),metrics=agg,pool_phard=float(np.mean([r['pool_phard'] for r in rows]))))
                print(ds,arm,pool,'n',len(rows),'ph',round(out[-1]['pool_phard'],3),'raw', {m:round(agg['raw'][m],4) for m in ['mrr','ap','auc']},'cal',{m:round(agg['cal'][m],4) for m in ['mrr','ap','auc']})
json.dump(out,open(os.path.join(HERE,'SNC_CLAIMS.json'),'w'),indent=2)
