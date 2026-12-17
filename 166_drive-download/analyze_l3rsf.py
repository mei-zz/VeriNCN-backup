import sys, json, numpy as np, torch
sys.path.insert(0,'/home/ubuntu2/DCDLP_RESP/CITATION_SCREEN_20261021')
import runner as r
DS='citeseer';SEED=0;NEG=20;EP=100
dest=r.HERE/'cache'/DS/('seed%d_n%d'%(SEED,NEG));rd=r.HERE/'results'/DS/'L3_RAW_SUM'/('seed%d_n%d_e%d_rl0p0'%(SEED,NEG,EP))
model,pred,opt,data,tr,aux=r.make(DS,SEED,'L3_RAW_SUM',NEG)
ck=torch.load(rd/'final.pt',map_location='cuda');model.load_state_dict(ck['model']);pred.load_state_dict(ck['pred']);model.eval();pred.eval()
vp=np.load(dest/'valid_pos.npy');vn=np.load(dest/'valid_neg.npy');Q=len(vp);K=vn.shape[1]
@torch.no_grad()
def parts(p):
    outs=[];h=model(data.x,data.adj_t)
    for j in range(0,len(p),512):
        e=torch.as_tensor(p[j:j+512],device='cuda').T
        base=pred.old(h,data.adj_t,e).flatten();l3=pred.l3(pred.ctx.batch(e));raw=pred.raw(pred.bank.batch(e))
        outs.append(torch.stack((base,l3,raw),1).cpu().numpy())
    return np.concatenate(outs,0)
P=parts(vp);N=parts(vn.reshape(-1,2));bP,lP,rP=P[:,0],P[:,1],P[:,2];bN,lN,rN=N[:,0],N[:,1],N[:,2]
keys=np.load(dest/'keys.npy');ptr=np.load(dest/'ptr.npy');ix=np.load(dest/'ix.npy');train=np.load(dest/'train.npy');n=len(np.load(dest/'x.npy',mmap_mode='r'))
trkeys=np.sort(r.keys(train,n))
def rel(p):
    u,v=p[:,0],p[:,1];present=np.isin(r.keys(p,n),trkeys).astype(np.int64);du=ptr[u+1]-ptr[u]-present;dv=ptr[v+1]-ptr[v]-present
    return du,dv,du+dv
duP,dvP,TP=rel(vp);duN,dvN,TN=rel(vn.reshape(-1,2))
def met(gP,gN):return r.metrics(bP+gP*lP+rP,(bN+gN*lN+rN).reshape(Q,K))
allm={}
allm['sum']=met(1,1);allm['off']=met(0,0)
gates={
 'T_gt0':(TP>0,TN>0),
 'deg_min_gt0':(np.minimum(duP,dvP)>0,np.minimum(duN,dvN)>0),
 'balanced':((TP>0)&(2*np.minimum(duP,dvP)/np.maximum(TP,1)>=.5),(TN>0)&(2*np.minimum(duN,dvN)/np.maximum(TN,1)>=.5)),
}
# q50 from training candidate T (training-visible)
duT,dvT,TT=rel(train);q50=float(np.quantile(TT,.5));gates['T_ge_q50']=(TP>=q50,TN>=q50)
for k,(gp,gn) in gates.items():allm[k]=met(gp.astype(float),gn.astype(float))
# per-bin L3 on-off deltas
bins={}
for name,mp,mn in [('T0',TP==0,TN==0),('Tgt0',TP>0,TN>0),('deg_min0',np.minimum(duP,dvP)==0,np.minimum(duN,dvN)==0),('deg_min1',np.minimum(duP,dvP)==1,np.minimum(duN,dvN)==1),('deg_min2p',np.minimum(duP,dvP)>=2,np.minimum(duN,dvN)>=2)]:
    q=int(mp.sum())
    if q==0:continue
    idxp=np.flatnonzero(mp);idxv=np.flatnonzero(mn) if name!='T0' else None
    # on-off per query for queries in bin; negatives full pool (query-level)
    on=r.metrics((bP+lP+rP)[idxp],(bN+lN+rN).reshape(Q,K)[idxp]);off=r.metrics((bP+rP)[idxp],(bN+rN).reshape(Q,K)[idxp]);bins[name]=dict(n=q,on=on,off=off,delta_mrr=on['mrr']-off['mrr'])
allm['bins']=bins;allm['q50_train_T']=q50
print(json.dumps(allm,indent=2));open(rd/'component_analysis.json','w').write(json.dumps(allm,indent=2))
