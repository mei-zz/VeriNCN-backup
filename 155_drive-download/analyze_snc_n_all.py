"""Final SNC-N: negative-reference structural null calibration, 6 datasets."""
import os,json,numpy as np,scipy.sparse as sp
HERE=os.path.dirname(os.path.abspath(__file__)); SNAP=os.path.dirname(HERE); DATA=os.path.join(SNAP,'DATASETS','citation'); RUNS=os.path.join(HERE,'resp_hn_runs'); EXT=os.path.join(HERE,'external_runs')
def load(ds):
 z=np.load(os.path.join(DATA,ds+'.npz')); return {k:z[k] for k in ('x','train','valid_pos','valid_neg')}
def graph(ds):
 a=load(ds); n=len(a['x']); tr=np.asarray(a['train']); g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; g.sort_indices(); return a,(g@g).tocsr()
def vals(M,p): p=np.asarray(p).reshape(-1,2); return np.asarray(M[p[:,0],p[:,1]]).ravel().astype(np.float64)
def pq(pos,neg):
 q,k=neg.shape; mrr=[]; ap=[]; auc=[]
 for i in range(q):
  s=np.r_[pos[i],neg[i]]; y=np.r_[1,np.zeros(k)]; r=1+(neg[i]>pos[i]).sum()+0.5*(neg[i]==pos[i]).sum(); mrr.append(1/r)
  o=np.argsort(-s,kind='stable'); yy=y[o]; tp=np.cumsum(yy); ap.append(float((tp/np.arange(1,k+2)*yy).sum())); auc.append(float(((neg[i]<pos[i]).sum()+0.5*(neg[i]==pos[i]).sum())/k))
 return dict(mrr=float(np.mean(mrr)),ap=float(np.mean(ap)),auc=float(np.mean(auc)))
def cdf_u(s,c,refs):
 u=np.empty_like(s,dtype=np.float64)
 for k in np.unique(c):
  arr=refs.get(k); x=s[c==k]
  if arr is None or len(arr)==0: u[c==k]=x; continue
  lo=np.searchsorted(arr,x,'left'); hi=np.searchsorted(arr,x,'right'); u[c==k]=(lo+hi)/2/len(arr)
 return u
def snc(pos,neg,cp,cn,tau=.2,folds=5):
 q,k=neg.shape; pp=pos.copy(); nn=neg.copy(); ph=float((np.r_[cp,cn.ravel()]>=1).mean())
 if ph<.25: return metrics_from_arrays(pos,neg),ph
 fold=np.arange(q)%folds
 for f in range(folds):
  tr=np.where(fold!=f)[0]; te=np.where(fold==f)[0]; sc=[]; cc=[]
  for i in tr:
   # calibration negatives ONLY (known non-edges)
   s=neg[i]; c=np.minimum(cn[i].astype(int),2); sc.append(s); cc.append(c)
  sc=np.concatenate(sc); cc=np.concatenate(cc); refs={c:np.sort(sc[cc==c]) for c in np.unique(cc)}
  for i in te:
   s=np.r_[pos[i],neg[i]]; c=np.r_[cp[i],cn[i]]; counts=[int(((c>=2) if b==2 else (c==b)).sum()) for b in [0,1,2]]; d=1-max(counts)/len(c)
   if d<tau: pp[i]=s[0]; nn[i]=s[1:]; continue
   u=cdf_u(s,np.minimum(c.astype(int),2),refs); pp[i]=u[0]; nn[i]=u[1:]
 return metrics_from_arrays(pp,nn),ph
def metrics_from_arrays(pos,neg): return pq(pos,neg)
def get_pool(ds,a,pool):
 vp=np.asarray(a['valid_pos']).reshape(-1,2)
 if pool=='random': return vp,np.asarray(a['valid_neg']).reshape(-1,2),'random'
 if pool=='hard': return vp,np.load(os.path.join(HERE,'hard_pool_%s.npz'%ds),allow_pickle=True)['negative'].reshape(-1,2),'hard'
 return vp,np.load(os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool)),allow_pickle=True)['negative'],'mix'
def main():
 out={}
 for ds in ['citeseer','cora','pubmed','amazon_photo','coauthor_cs','amazon_computers']:
  a,CN=graph(ds); vp=np.asarray(a['valid_pos']).reshape(-1,2); cp=vals(CN,vp); out[ds]={}
  arms=[]
  if os.path.isdir(os.path.join(RUNS,ds,'M0_mix')): arms.append(('M0',os.path.join(RUNS,ds,'M0_mix'),[0,1,2,3,4]))
  if os.path.isdir(os.path.join(RUNS,ds,'M0_mix6')): arms.append(('M0',os.path.join(RUNS,ds,'M0_mix6'),[0,1,2]))
  if os.path.isdir(os.path.join(RUNS,ds,'RAW_SET_mix')): arms.append(('RAW_SET',os.path.join(RUNS,ds,'RAW_SET_mix'),[0,1,2,3,4]))
  if os.path.isdir(os.path.join(RUNS,ds,'RESP_SET_mix')): arms.append(('RESP_SET',os.path.join(RUNS,ds,'RESP_SET_mix'),[0,1,2]))
  if os.path.isdir(os.path.join(EXT,ds,'GCN_DOT')): arms.append(('GCN_DOT',os.path.join(EXT,ds,'GCN_DOT'),[0,1,2]))
  for arm,rdir,seeds in arms:
   out[ds][arm]={}
   for pool in ['random','hard','A_10_6_4','B_5_5_10','C_15_3_2','D_random2hop','E_7_7_6']:
    try: _,npairs,kind=get_pool(ds,a,pool)
    except Exception: continue
    rows=[]
    for seed in seeds:
     pth=os.path.join(rdir,'seed%d'%seed,'scores.npz')
     if not os.path.exists(pth): continue
     z=np.load(pth)
     if kind=='random': pos=z.get('random_pos'); neg=z.get('random_neg')
     elif kind=='hard': pos=z.get('hard_pos'); neg=z.get('hard_neg')
     else: pos=z.get('mix_%s_pos'%pool); neg=z.get('mix_%s_neg'%pool)
     if pos is None or neg is None: continue
     pos=pos.astype(np.float64); neg=neg.astype(np.float64); cn=vals(CN,npairs).reshape(len(vp),20)
     raw=pq(pos,neg); cal,ph=snc(pos,neg,cp,cn); rows.append(dict(seed=seed,raw=raw,snc=cal,pool_phard=ph))
    if rows: out[ds][arm][pool]=rows
   # print
   for pool in out[ds][arm]:
    rows=out[ds][arm][pool]; print(ds,arm,pool,'n',len(rows),'raw %.4f snc %.4f'%(np.mean([r['raw']['mrr'] for r in rows]),np.mean([r['snc']['mrr'] for r in rows])))
 json.dump(out,open(os.path.join(HERE,'SNC_N_FINAL.json'),'w'),indent=2)
if __name__=='__main__': main()
