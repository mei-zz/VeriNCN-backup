"""Exact candidate-masked projection variances, no dense covariance storage."""
import numpy as np
import torch

def derived(raw):
    raw=np.asarray(raw,dtype=np.float64);a,b,c,d=raw[:,:4].T
    s=.5*(c+d-a-b);total=.5*(a+b+c+d)
    return np.c_[s,s/(1e-8+total)].astype(np.float32)

class ProjectedMoments:
    def __init__(self,x,ptr,ix,permutation,device='cuda'):
        self.device=torch.device(device);self.x=torch.as_tensor(np.asarray(x),device=device,dtype=torch.float64)
        self.permutation=np.asarray(permutation);self.xperm=self.x[:,torch.as_tensor(permutation,device=device)]
        self.ptr=torch.as_tensor(np.asarray(ptr),device=device,dtype=torch.long);self.ix=torch.as_tensor(np.asarray(ix),device=device,dtype=torch.long)
    @torch.no_grad()
    def compute(self,pairs):
        p=torch.as_tensor(np.asarray(pairs).copy(),device=self.device,dtype=torch.long);u,v=p[:,0],p[:,1];B=len(p)
        xu=self.x[u];xv=self.x[v];xp=self.xperm[u];yp=self.xperm[v];answer=[]
        for anchor,other in [(u,v),(v,u)]:
            count=self.ptr[anchor+1]-self.ptr[anchor];offset=torch.cat((count.new_zeros(1),torch.cumsum(count,0)));rows=torch.repeat_interleave(torch.arange(B,device=self.device),count)
            loc=torch.arange(int(offset[-1]),device=self.device)-torch.repeat_interleave(offset[:-1],count)+torch.repeat_interleave(self.ptr[anchor],count);neighbors=self.ix[loc];keep=neighbors!=other[rows];neighbors=neighbors[keep];rows=rows[keep]
            agg=torch.zeros((B,10),device=self.device,dtype=torch.float64)
            chunk=max(512,min(131072,4000000//self.x.shape[1]))
            for j in range(0,len(rows),chunk):
                rr=rows[j:j+chunk];xx=self.x[neighbors[j:j+chunk]]
                pu=(xx*xu[rr]).sum(1);pv=(xx*xv[rr]).sum(1);pp=(xx*xp[rr]).sum(1);pq=(xx*yp[rr]).sum(1)
                vals=torch.stack((pu,pv,pu*pu,pv*pv,(pu-pv)**2,pp,pq,pp*pp,pq*pq,torch.ones_like(pu)),1)
                agg.index_add_(0,rr,vals)
            n=agg[:,9];den=n.clamp(min=1);mu=agg[:,0]/den;mv=agg[:,1]/den;mp=agg[:,5]/den;mq=agg[:,6]/den
            var=torch.stack((agg[:,2]/den-mu*mu,agg[:,3]/den-mv*mv,agg[:,4]/den-(mu-mv)**2,agg[:,7]/den-mp*mp,agg[:,8]/den-mq*mq),1)
            assert bool(torch.isfinite(var).all()) and float(var.min())>=-1e-10,'INVALID_PROJECTED_VARIANCE'
            var=var.clamp(min=0);var[n<=1]=0;answer.append(var)
        U,V=answer
        raw=torch.stack((U[:,0],V[:,1],V[:,0],U[:,1],U[:,2],V[:,2],U[:,3],V[:,4],V[:,3],U[:,4]),1)
        return raw.cpu().numpy()

def brute(x,neighbors,u,v,perm):
    def cov(i,other):
        ids=sorted(set(neighbors[i])-{other})
        if len(ids)<=1:return np.zeros((x.shape[1],x.shape[1]))
        X=x[ids];mean=X.mean(0);return X.T@X/len(X)-np.outer(mean,mean)
    C=cov(u,v);D=cov(v,u);xu,xv=x[u],x[v];pu,pv=x[u,perm],x[v,perm];d=xu-xv
    return np.array([xu@C@xu,xv@D@xv,xu@D@xu,xv@C@xv,d@C@d,d@D@d,pu@C@pu,pv@D@pv,pu@D@pu,pv@C@pv])
