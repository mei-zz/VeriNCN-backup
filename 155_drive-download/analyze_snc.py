"""Structural Null Calibration (SNC): CDF within CN buckets, gate, cross-fit."""
import os,json,numpy as np,scipy.sparse as sp
HERE=os.path.dirname(os.path.abspath(__file__)); SNAP=os.path.dirname(HERE); DATA=os.path.join(SNAP,'DATASETS','citation'); RUNS=os.path.join(HERE,'resp_hn_runs')
def load(ds):
    z=np.load(os.path.join(DATA,ds+'.npz')); return {k:z[k] for k in ('x','train','valid_pos','valid_neg')}
def graph(ds):
    a=load(ds); n=len(a['x']); tr=np.asarray(a['train']); g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; g.sort_indices(); return a,(g@g).tocsr()
def vals(M,p):
    p=np.asarray(p).reshape(-1,2); return np.asarray(M[p[:,0],p[:,1]]).ravel().astype(np.float64)
def metrics(pos,neg):
    r=1+(neg>pos[:,None]).sum(1)+0.5*(neg==pos[:,None]).sum(1); s=np.r_[pos,neg.ravel()].astype(np.float64); y=np.r_[np.ones(len(pos)),np.zeros(neg.size)]; o=np.argsort(s); sl=y[o][::-1]; tp=np.cumsum(sl); ap=float((tp/np.arange(1,len(s)+1)*sl).sum()/y.sum()); srt=np.argsort(s); rk=np.empty(len(s)); rk[srt]=np.arange(1,len(s)+1); auc=float((rk[y==1].sum()-len(pos)*(len(pos)+1)/2)/(len(pos)*neg.size)); return dict(mrr=float((1/r).mean()),ap=ap,auc=auc)
def cdf_transform(scores,cn,ref):
    b=np.minimum(cn.astype(int),2); u=np.empty_like(scores,dtype=np.float64)
    for k in [0,1,2]:
        m=b==k; arr=ref.get(k)
        if arr is None or len(arr)==0: u[m]=scores[m]; continue
        x=scores[m]; lo=np.searchsorted(arr,x,'left'); hi=np.searchsorted(arr,x,'right'); u[m]=(lo+hi)/2.0/len(arr)
    return u
def cv_snc(pos,neg,cp,cn,tau=0.20,folds=5,pool_phard=0.5):
    q,k=neg.shape; pp=pos.copy(); nn=neg.copy();
    if pool_phard < 0.25: return metrics(pos,neg)
    fold=np.arange(q)%folds
    for f in range(folds):
        tr=np.where(fold!=f)[0]; te=np.where(fold==f)[0]
        sc=[]; cc=[]
        for i in tr:
            sc.append(np.r_[pos[i],neg[i]]); cc.append(np.r_[cp[i],cn[i]])
        sc=np.concatenate(sc); cc=np.concatenate(cc); ref={}
        for kk in [0,1,2]: ref[kk]=np.sort(sc[np.minimum(cc.astype(int),2)==kk])
        for i in te:
            s=np.r_[pos[i],neg[i]]; c=np.r_[cp[i],cn[i]]; counts=[int(((c>=2) if b==2 else (c==b)).sum()) for b in [0,1,2]]; d=1-max(counts)/len(c)
            if d>=tau: u=cdf_transform(s,c,ref)
            else: u=s
            pp[i]=u[0]; nn[i]=u[1:]
    return metrics(pp,nn)
def main():
    out={}
    for ds in ['citeseer','cora','pubmed','amazon_photo','coauthor_cs','amazon_computers']:
        try:
            a,CN=graph(ds); vp=np.asarray(a['valid_pos']).reshape(-1,2); cp=vals(CN,vp); out[ds]={}
        except Exception as e:
            print('ERR load',ds,e); continue
        for arm,tag,seeds in [('M0','mix',[0,1,2,3,4]),('RAW_SET','mix',[0,1,2,3,4]),('RESP_SET','mix',[0,1,2]),('M0','mix6',[0,1,2]),('GCN_DOT','ext',[0,1,2])]:
            rdir=os.path.join(RUNS,ds,arm+'_'+tag)
            if not os.path.isdir(rdir): continue
            pools=['random','hard','A_10_6_4','B_5_5_10','C_15_3_2','D_random2hop','E_7_7_6']
            out[ds][arm]={}
            for pool in pools:
                rows=[]
                for seed in seeds:
                    pth=os.path.join(rdir,'seed%d'%seed,'scores.npz')
                    if not os.path.exists(pth): continue
                    z=np.load(pth)
                    if pool=='random':
                        if 'random_pos' not in z.files: continue
                        pos=z['random_pos'].astype(np.float64); neg=z['random_neg'].astype(np.float64); npairs=np.asarray(a['valid_neg']).reshape(-1,2)
                    elif pool=='hard':
                        if 'hard_pos' not in z.files: continue
                        pos=z['hard_pos'].astype(np.float64); neg=z['hard_neg'].astype(np.float64); npairs=np.load(os.path.join(HERE,'hard_pool_%s.npz'%ds),allow_pickle=True)['negative'].reshape(-1,2)
                    else:
                        key='mix_%s'%pool
                        if key+'_pos' not in z.files: continue
                        pos=z[key+'_pos'].astype(np.float64); neg=z[key+'_neg'].astype(np.float64); npairs=np.load(os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool)),allow_pickle=True)['negative'].reshape(-1,2)
                    cn=vals(CN,npairs).reshape(len(vp),20)
                    raw=metrics(pos,neg); allcn=np.r_[cp,np.asarray(cn).ravel()]; ph=float((allcn>=1).mean()); snc=cv_snc(pos,neg,cp,cn,pool_phard=ph); rows.append(dict(seed=seed,raw=raw,snc=snc,pool_phard=ph))
                if rows: out[ds][arm][pool]=rows
                print(ds,arm,pool,'n',len(rows),'raw %.4f snc %.4f'%(np.mean([r['raw']['mrr'] for r in rows]),np.mean([r['snc']['mrr'] for r in rows])) if rows else '')
    json.dump(out,open(os.path.join(HERE,'SNC_FINAL.json'),'w'),indent=2)
if __name__=='__main__': main()
