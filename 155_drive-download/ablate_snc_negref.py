"""SNC with known-negative calibration reference vs all-candidate reference."""
import os,numpy as np,scipy.sparse as sp
HERE=os.path.dirname(os.path.abspath(__file__)); SNAP=os.path.dirname(HERE); DATA=os.path.join(SNAP,'DATASETS','citation'); RUNS=os.path.join(HERE,'resp_hn_runs')
def load(ds):
 z=np.load(os.path.join(DATA,ds+'.npz')); return {k:z[k] for k in ('x','train','valid_pos','valid_neg')}
def graph(ds):
 a=load(ds); n=len(a['x']); tr=np.asarray(a['train']); g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; g.sort_indices(); return a,(g@g).tocsr()
def vals(M,p): p=np.asarray(p).reshape(-1,2); return np.asarray(M[p[:,0],p[:,1]]).ravel().astype(np.float64)
def mrr(pos,neg): r=1+(neg>pos[:,None]).sum(1)+0.5*(neg==pos[:,None]).sum(1); return float((1/r).mean())
def cdf_u(s,c,refs):
 u=np.empty_like(s,dtype=np.float64)
 for k in np.unique(c):
  arr=refs.get(k); x=s[c==k]
  if arr is None or len(arr)==0: u[c==k]=x; continue
  lo=np.searchsorted(arr,x,'left'); hi=np.searchsorted(arr,x,'right'); u[c==k]=(lo+hi)/2/len(arr)
 return u
def cv(pos,neg,cp,cn,use_neg_ref=False,tau=.2):
 q,k=neg.shape; pp=pos.copy(); nn=neg.copy(); ph=float((np.r_[cp,cn.ravel()]>=1).mean())
 if ph<.25: return mrr(pos,neg)
 fold=np.arange(q)%5
 for f in range(5):
  tr=np.where(fold!=f)[0]; te=np.where(fold==f)[0]; sc=[]; cc=[]
  for i in tr:
   s=np.r_[pos[i],neg[i]]; c=np.minimum(np.r_[cp[i],cn[i]].astype(int),2)
   if use_neg_ref: s=s[1:]; c=c[1:]
   sc.append(s); cc.append(c)
  sc=np.concatenate(sc); cc=np.concatenate(cc); refs={c:np.sort(sc[cc==c]) for c in np.unique(cc)}
  for i in te:
   s=np.r_[pos[i],neg[i]]; c=np.r_[cp[i],cn[i]]; counts=[int(((c>=2) if b==2 else (c==b)).sum()) for b in [0,1,2]]; d=1-max(counts)/len(c)
   if d<tau: pp[i]=s[0]; nn[i]=s[1:]; continue
   u=cdf_u(s,np.minimum(c.astype(int),2),refs); pp[i]=u[0]; nn[i]=u[1:]
 return mrr(pp,nn)
for ds in ['citeseer','cora']:
 a,CN=graph(ds); vp=np.asarray(a['valid_pos']).reshape(-1,2); cp=vals(CN,vp)
 for arm in ['M0','RAW_SET']:
  for pool in ['A_10_6_4','D_random2hop']:
   rows=[]
   for seed in [0,1,2,3,4]:
    pth=os.path.join(RUNS,ds,arm+'_mix','seed%d'%seed,'scores.npz')
    if not os.path.exists(pth): continue
    z=np.load(pth); pos=z['mix_%s_pos'%pool].astype(np.float64); neg=z['mix_%s_neg'%pool].astype(np.float64); npairs=np.load(os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool)),allow_pickle=True)['negative'].reshape(-1,2); cn=vals(CN,npairs).reshape(len(vp),20)
    rows.append((mrr(pos,neg),cv(pos,neg,cp,cn,False),cv(pos,neg,cp,cn,True)))
   if rows: print(ds,arm,pool,'raw %.4f all %.4f neg %.4f'%(np.mean([x[0] for x in rows]),np.mean([x[1] for x in rows]),np.mean([x[2] for x in rows])))
