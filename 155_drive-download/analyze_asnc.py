"""Adaptive Structural Null Calibration (ASNC): apply SNC only if calibration CV shows gain."""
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
  s=np.r_[pos[i],neg[i]]; y=np.r_[1,np.zeros(k)]; r=1+(neg[i]>pos[i]).sum()+0.5*(neg[i]==pos[i]).sum(); mrr.append(1/r); o=np.argsort(-s,kind='stable'); yy=y[o]; tp=np.cumsum(yy); ap.append(float((tp/np.arange(1,k+2)*yy).sum())); auc.append(float(((neg[i]<pos[i]).sum()+0.5*(neg[i]==pos[i]).sum())/k))
 return dict(mrr=float(np.mean(mrr)),ap=float(np.mean(ap)),auc=float(np.mean(auc)))
def cdf_u(s,c,refs):
 u=np.empty_like(s,dtype=np.float64)
 for k in np.unique(c):
  arr=refs.get(k); x=s[c==k]
  if arr is None or len(arr)==0: u[c==k]=x; continue
  lo=np.searchsorted(arr,x,'left'); hi=np.searchsorted(arr,x,'right'); u[c==k]=(lo+hi)/2/len(arr)
 return u
def fit_refs(neg,cn,idx):
 sc=[]; cc=[]
 for i in idx: sc.append(neg[i]); cc.append(np.minimum(cn[i].astype(int),2))
 sc=np.concatenate(sc); cc=np.concatenate(cc); return {c:np.sort(sc[cc==c]) for c in np.unique(cc)}
def apply_snc(pos,neg,cp,cn,idx,refs):
 pp=pos.copy(); nn=neg.copy()
 for i in idx:
  s=np.r_[pos[i],neg[i]]; c=np.r_[cp[i],cn[i]]; counts=[int(((c>=2) if b==2 else (c==b)).sum()) for b in [0,1,2]]; d=1-max(counts)/len(c)
  if d<.2: pp[i]=s[0]; nn[i]=s[1:]; continue
  u=cdf_u(s,np.minimum(c.astype(int),2),refs); pp[i]=u[0]; nn[i]=u[1:]
 return pp,nn
def asnc(pos,neg,cp,cn,thr=0.0,folds=5):
 q,k=neg.shape; pp=pos.copy(); nn=neg.copy(); ph=float((np.r_[cp,cn.ravel()]>=1).mean()); applied=0
 if ph<.25: return pq(pos,neg),ph,0
 outer=np.arange(q)%folds
 for f in range(folds):
  cal=np.where(outer!=f)[0]; test=np.where(outer==f)[0]
  # inner CV on cal: 4 folds by local index
  inner=np.arange(len(cal))%4; gains=[]
  for g in range(4):
   itr=cal[np.where(inner!=g)[0]]; ite=cal[np.where(inner==g)[0]]
   refs=fit_refs(neg,cn,itr); tp,tn=apply_snc(pos,neg,cp,cn,ite,refs)
   gains.append(pq(tp[ite],tn[ite])['mrr']-pq(pos[ite],neg[ite])['mrr'])
  if np.mean(gains)>thr:
   refs=fit_refs(neg,cn,cal); tp,tn=apply_snc(pos,neg,cp,cn,test,refs); pp[test]=tp[test]; nn[test]=tn[test]; applied+=1
  # else leave raw
 return pq(pp,nn),ph,applied/folds
def get_pool(ds,a,pool):
 vp=np.asarray(a['valid_pos']).reshape(-1,2)
 if pool=='random': return vp,np.asarray(a['valid_neg']).reshape(-1,2),'random'
 if pool=='hard': return vp,np.load(os.path.join(HERE,'hard_pool_%s.npz'%ds),allow_pickle=True)['negative'].reshape(-1,2),'hard'
 return vp,np.load(os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool)),allow_pickle=True)['negative'],'mix'
out={}
for ds in ['citeseer','cora','pubmed','amazon_photo','coauthor_cs','amazon_computers']:
 try: a,CN=graph(ds)
 except Exception as e: print('ERR',ds,e); continue
 vp=np.asarray(a['valid_pos']).reshape(-1,2); cp=vals(CN,vp); out[ds]={}
 arms=[]
 for name,tag,seeds in [('M0','mix',[0,1,2,3,4]),('M0','mix6',[0,1,2]),('RAW_SET','mix',[0,1,2,3,4]),('RESP_SET','mix',[0,1,2])]:
  if os.path.isdir(os.path.join(RUNS,ds,name+'_'+tag)): arms.append((name,os.path.join(RUNS,ds,name+'_'+tag),seeds))
 if os.path.isdir(os.path.join(EXT,ds,'GCN_DOT')): arms.append(('GCN_DOT',os.path.join(EXT,ds,'GCN_DOT'),[0,1,2]))
 if os.path.isdir(os.path.join(EXT,ds,'ELPH')): arms.append(('ELPH',os.path.join(EXT,ds,'ELPH'),[0,1,2]))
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
    pos=pos.astype(np.float64); neg=neg.astype(np.float64); cn=vals(CN,npairs).reshape(len(vp),20); raw=pq(pos,neg); cal,ph,ap=asnc(pos,neg,cp,cn); rows.append(dict(seed=seed,raw=raw,snc=cal,pool_phard=ph,applied=ap))
   if rows: out[ds][arm][pool]=rows
  for pool in out[ds][arm]:
   rows=out[ds][arm][pool]; print(ds,arm,pool,'n',len(rows),'raw %.4f asnc %.4f applied %.2f'%(np.mean([r['raw']['mrr'] for r in rows]),np.mean([r['snc']['mrr'] for r in rows]),np.mean([r['applied'] for r in rows])))
json.dump(out,open(os.path.join(HERE,'ASNC_FINAL.json'),'w'),indent=2)
