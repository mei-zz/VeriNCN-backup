"""Independent mixed-negative training bank (no evaluation pool reuse)."""
import sys, os, json, numpy as np, scipy.sparse as sp
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(os.path.dirname(HERE),'DATASETS','citation')
ds=sys.argv[1]; M=int(sys.argv[2]) if len(sys.argv)>2 else 5_000_000
z=np.load(os.path.join(DATA,ds+'.npz')); tr=np.asarray(z['train']); vp=np.asarray(z['valid_pos']).reshape(-1,2)
tp=np.asarray(z['test_pos']).reshape(-1,2) if 'test_pos' in z.files else np.empty((0,2),np.int64)
n=int(max(tr.max(),vp.max(),tp.max() if len(tp) else 0))+1
g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; g.sort_indices(); CN=(g@g).tocsr()
pos_all=np.r_[tr,vp,tp] if len(tp) else np.r_[tr,vp]; posk=np.sort(np.minimum(pos_all[:,0],pos_all[:,1]).astype(np.int64)*n+np.maximum(pos_all[:,0],pos_all[:,1]))
rng=np.random.RandomState(20261022); indptr,indices=g.indptr,g.indices; deg=np.diff(indptr)
def filt(u,v):
    keep=u!=v; u,v=u[keep],v[keep]; key=np.minimum(u,v).astype(np.int64)*n+np.maximum(u,v)
    j=np.searchsorted(posk,key); j=np.minimum(j,len(posk)-1); keep=posk[j]!=key; u,v,key=u[keep],v[keep],key[keep]
    _,uq=np.unique(key,return_index=True); return u[uq],v[uq]
# random
u=rng.randint(n,size=M); v=rng.randint(n,size=M); u,v=filt(u,v)
lo=np.minimum(u,v); hi=np.maximum(u,v); cnr=np.asarray(CN[lo,hi]).ravel().astype(np.int64); z0=cnr==0; r0=(lo[z0],hi[z0])
print('random CN0',len(r0[0]),flush=True)
# 2-hop
w=rng.randint(n,size=M); d=deg[w]; ok=d>=2; w=w[ok]; d=d[ok]
a=(rng.random(len(w))*d).astype(np.int64); b=(rng.random(len(w))*d).astype(np.int64)
u=indices[indptr[w]+a]; v=indices[indptr[w]+b]; u,v=filt(u,v)
lo=np.minimum(u,v); hi=np.maximum(u,v); cn2=np.asarray(CN[lo,hi]).ravel().astype(np.int64); z1=cn2==1; z2=cn2>=2
print('2hop CN1/CN2',int(z1.sum()),int(z2.sum()),flush=True)
pools={0:r0,1:(lo[z1],hi[z1]),2:(lo[z2],hi[z2])}; cur={k:0 for k in pools}; ords={k:np.random.RandomState(7+k).permutation(len(pools[k][0])) for k in pools}
N=len(tr); neg=np.empty((N,20,2),np.int64); bl=np.full((N,20),-1,np.int64)
for i in range(N):
    col=0
    for k,want in enumerate([10,6,4]):
        pool=ords[k]
        if len(pool)==0: continue
        if cur[k]+want>len(pool): cur[k]=0
        pick=pool[cur[k]:cur[k]+want]; cur[k]+=want
        neg[i,col:col+len(pick),0]=pools[k][0][pick]; neg[i,col:col+len(pick),1]=pools[k][1][pick]; bl[i,col:col+len(pick)]=k; col+=len(pick)
    if col<20:
        fill=np.r_[ords[0],ords[1]] if len(ords[1]) else ords[0]; pick=fill[rng.randint(len(fill),size=20-col)]
        neg[i,col:,0]=np.r_[pools[0][0],pools[1][0]][pick] if len(ords[1]) else pools[0][0][pick]
        neg[i,col:,1]=np.r_[pools[0][1],pools[1][1]][pick] if len(ords[1]) else pools[0][1][pick]; bl[i,col:]=0
np.savez_compressed(os.path.join(HERE,'mix_train_pool_%s.npz'%ds),positive=tr,negative=neg,bucket=bl,meta=json.dumps(dict(dataset=ds,source='independent_random_2hop',M=M)))
print('saved',neg.shape,[round(float((bl==k).sum()/N),2) for k in [0,1,2]],flush=True)
