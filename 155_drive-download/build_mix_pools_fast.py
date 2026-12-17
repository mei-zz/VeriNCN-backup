"""Fast O(N) mixed-difficulty pool builder using pre-shuffled bucket cursors."""
import argparse,json,os
import numpy as np, scipy.sparse as sp
HERE=os.path.dirname(os.path.abspath(__file__)); SNAP=os.path.dirname(HERE); DATA=os.path.join(SNAP,'DATASETS','citation')
MIXES={'A_10_6_4':(10,6,4),'B_5_5_10':(5,5,10),'C_15_3_2':(15,3,2),'E_7_7_6':(7,7,6)}; SEED=20261022
def build(ds,candidates=2_500_000):
    z=np.load(os.path.join(DATA,ds+'.npz')); tr=np.asarray(z['train']); pos=np.asarray(z['valid_pos']); vn=np.asarray(z['valid_neg']).reshape(-1,2); n=len(z['x'])
    g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; g.sort_indices(); CN=(g@g).tocsr()
    rng=np.random.RandomState(SEED); u=rng.randint(n,size=candidates); v=rng.randint(n,size=candidates); keep=u!=v; u,v=u[keep],v[keep]; lo=np.minimum(u,v); hi=np.maximum(u,v); key=lo.astype(np.int64)*n+hi
    trk=np.sort(np.minimum(tr[:,0],tr[:,1]).astype(np.int64)*n+np.maximum(tr[:,0],tr[:,1])); vpk=np.sort(np.minimum(pos[:,0],pos[:,1]).astype(np.int64)*n+np.maximum(pos[:,0],pos[:,1])); vnk=np.sort(np.minimum(vn[:,0],vn[:,1]).astype(np.int64)*n+np.maximum(vn[:,0],vn[:,1]))
    def pres(sk,q):
        j=np.searchsorted(sk,q); return (j<len(sk))&(sk[np.clip(j,0,len(sk)-1)]==q)
    bad=pres(trk,key)|pres(vpk,key)|pres(vnk,key); u,v,lo,hi,key=u[~bad],v[~bad],lo[~bad],hi[~bad],key[~bad]; _,uq=np.unique(key,return_index=True); u,v,lo,hi=u[uq],v[uq],lo[uq],hi[uq]
    cn=np.asarray(CN[lo,hi]).ravel().astype(np.int64); b=np.digitize(cn,[1,2]); base={k:np.flatnonzero(b==k) for k in range(3)}; hard=np.r_[base[1],base[2]]
    def cursor_take(pool,cursor,want,rng):
        if len(pool)==0 or want<=0: return np.empty(0,np.int64),cursor
        if cursor+want>len(pool): pool=pool[rng.permutation(len(pool))]; cursor=0
        return pool[cursor:cursor+want],cursor+want
    qn=len(pos)
    for name,(n0,n1,n2) in MIXES.items():
        neg=np.empty((qn,20,2),np.int64); bl=np.full((qn,20),-1,np.int64); pools={k:base[k].copy() for k in range(3)}; cur={k:0 for k in range(3)}; rng2=np.random.RandomState(SEED+ord(name[0]))
        for k in range(3): pools[k]=pools[k][rng2.permutation(len(pools[k]))]
        for i in range(qn):
            col=0
            for k,want in enumerate([n0,n1,n2]):
                pick,cur[k]=cursor_take(pools[k],cur[k],want,rng2); take=len(pick)
                neg[i,col:col+take,0]=u[pick]; neg[i,col:col+take,1]=v[pick]; bl[i,col:col+take]=k; col+=take
            if col<20:
                fill=np.r_[pools[0],pools[1]]; pick=fill[rng2.randint(len(fill),size=20-col)] if len(fill) else np.empty(0,np.int64); take=len(pick); neg[i,col:col+take,0]=u[pick]; neg[i,col:col+take,1]=v[pick]; bl[i,col:col+take]=np.where(cn[pick]==0,0,1)
        out=os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,name)); np.savez_compressed(out,positive=pos,negative=neg,bucket=bl,meta=json.dumps(dict(dataset=ds,mix=name,counts=[n0,n1,n2],seed=SEED))); print(out)
    neg=np.empty((qn,20,2),np.int64); bl=np.full((qn,20),-1,np.int64); rng2=np.random.RandomState(SEED+99); p0=base[0][rng2.permutation(len(base[0]))]; ph=hard[rng2.permutation(len(hard))]; c0=ch=0
    for i in range(qn):
        pick,c0=cursor_take(p0,c0,10,rng2); take=len(pick); neg[i,:take,0]=u[pick]; neg[i,:take,1]=v[pick]; bl[i,:take]=0
        pick,ch=cursor_take(ph,ch,10,rng2); take=len(pick); neg[i,10:10+take,0]=u[pick]; neg[i,10:10+take,1]=v[pick]; bl[i,10:10+take]=np.where(cn[pick]==0,0,np.where(cn[pick]==1,1,2))
    out=os.path.join(HERE,'mix_pool_%s_D_random2hop.npz'%ds); np.savez_compressed(out,positive=pos,negative=neg,bucket=bl,meta=json.dumps(dict(dataset=ds,mix='D_random2hop',counts=[10,-1,-1],seed=SEED))); print(out)
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--ds',nargs='+',default=['amazon_photo','coauthor_cs','amazon_computers']); z=ap.parse_args()
    for ds in z.ds: build(ds)
