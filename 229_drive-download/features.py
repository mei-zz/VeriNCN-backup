"""Exact full-neighborhood logmeanexp evidence; fixed train-only scale."""
import numpy as np
import torch
ARMS=['WITNESS','LINEAR_PAIR','FOUR_LME','SHUFFLED_AXES']
def feature(raw,arm):
 r=np.asarray(raw,dtype=np.float64)
 if arm=='FOUR_LME':return r[:,:4].astype(np.float32)
 q=r[:,:4] if arm=='WITNESS' else r[:,4:8] if arm=='LINEAR_PAIR' else r[:,8:12]
 a,b,c,d=q.T;du=d-a;dv=c-b
 return np.c_[.5*(du+dv),abs(du-dv)].astype(np.float32)

class Evidence:
 def __init__(self,x,g,tau,permutation,device='cuda'):
  self.x=torch.tensor(np.asarray(x),dtype=torch.float64,device=device);self.ptr=torch.tensor(g.indptr.astype(np.int64),device=device);self.ix=torch.tensor(g.indices.astype(np.int64),device=device)
  self.tau=float(tau);assert .02<=tau<=.2;self.permutation=np.asarray(permutation);self.xperm=self.x[:,torch.tensor(permutation,device=device)]
 @torch.no_grad()
 def compute(self,pairs):
  p=torch.tensor(np.asarray(pairs).copy(),device=self.x.device);u,v=p[:,0],p[:,1];B=len(p);xu,xv=self.x[u],self.x[v];xp,yp=self.xperm[u],self.xperm[v];out=[]
  for anchor,other in [(u,v),(v,u)]:
   count=self.ptr[anchor+1]-self.ptr[anchor];off=torch.cat((count.new_zeros(1),count.cumsum(0)));rows=torch.repeat_interleave(torch.arange(B,device=p.device),count)
   loc=torch.arange(int(off[-1]),device=p.device)-torch.repeat_interleave(off[:-1],count)+torch.repeat_interleave(self.ptr[anchor],count);nb=self.ix[loc];keep=nb!=other[rows];nb=nb[keep];rows=rows[keep]
   sums=torch.zeros((B,11),dtype=torch.float64,device=p.device);maximum=torch.zeros((B,2),dtype=torch.float64,device=p.device);chunk=max(512,min(131072,4000000//self.x.shape[1]))
   for j in range(0,len(rows),chunk):
    rr=rows[j:j+chunk];xx=self.x[nb[j:j+chunk]]
    sim=torch.stack(((xx*xu[rr]).sum(1),(xx*xv[rr]).sum(1),(xx*xp[rr]).sum(1),(xx*yp[rr]).sum(1)),1)
    assert float(sim.abs().max())<=1+1e-8
    w=torch.exp((sim-1)/self.tau)
    vals=torch.cat((w,sim[:,:2],w[:,:2]**2,torch.ones((len(rr),1),device=p.device,dtype=torch.float64),torch.zeros((len(rr),2),device=p.device,dtype=torch.float64)),1)
    sums.index_add_(0,rr,vals);maximum.scatter_reduce_(0,rr[:,None].expand(-1,2),w[:,:2],reduce='amax',include_self=True)
   n=sums[:,8];den=n.clamp(min=1);phi=1+self.tau*(sums[:,:4].clamp(min=1e-300).log()-den[:,None].log());phi[n==0]=0
   mean=sums[:,4:6]/den[:,None];neff=sums[:,:2]**2/sums[:,6:8].clamp(min=1e-300);maxw=maximum/sums[:,:2].clamp(min=1e-300)
   out.append((phi,mean,neff,maxw,n))
  U,V=out
  def four(uu,vv):return torch.stack((uu[:,0],vv[:,1],vv[:,0],uu[:,1]),1)
  raw=torch.cat((four(U[0][:,:2],V[0][:,:2]),four(U[1],V[1]),four(U[0][:,2:4],V[0][:,2:4]),four(U[2],V[2]),four(U[3],V[3]),U[4][:,None],V[4][:,None]),1)
  assert bool(torch.isfinite(raw).all());return raw.cpu().numpy()

def brute(x,g,pairs,tau,permutation):
 output=[]
 for u,v in pairs:
  z=[]
  for anchor,other in [(u,v),(v,u)]:
   ids=[w for w in g.getrow(anchor).indices if w!=other];q=np.stack((x[u],x[v],x[u,permutation],x[v,permutation]))
   if not ids:z.append((np.zeros(4),np.zeros(2),np.zeros(2),np.zeros(2),0));continue
   sim=x[ids]@q.T;ww=np.exp((sim-1)/tau);phi=1+tau*(np.log(ww.sum(0))-np.log(len(ids)));mean=sim[:,:2].mean(0);neff=ww[:,:2].sum(0)**2/(ww[:,:2]**2).sum(0);maxw=ww[:,:2].max(0)/ww[:,:2].sum(0);z.append((phi,mean,neff,maxw,len(ids)))
  U,V=z
  def four(a,b):return np.array([a[0],b[1],b[0],a[1]])
  output.append(np.r_[four(U[0][:2],V[0][:2]),four(U[1],V[1]),four(U[0][2:4],V[0][2:4]),four(U[2],V[2]),four(U[3],V[3]),U[4],V[4]])
 return np.array(output)
