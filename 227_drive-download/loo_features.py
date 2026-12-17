"""Candidate-masked analytic responses. No labels or trained model inference."""
import numpy as np
from numba import njit,prange
NAMES=['SIGNED_REDUNDANCY','SHARED_COMPENSATION','DIRECTIONAL_LEVERAGE','MATCHED_REPLACEMENT','PROVENANCE_INFLUENCE','CROSS_SELF_CANCELLATION','TAYLOR_REMAINDER','ROLE_COALITION','PAIR_SYNERGY','EGO_INFLUENCE']
SLICES={name:(2*i,2*i+2) for i,name in enumerate(NAMES)}
SLICES.update(SHARED_ID_PERM=(20,22),REPLACE_RANDOM=(22,24),PROVENANCE_PERM=(24,26),CROSS_SELF_PERM=(26,28),ROLE_RANDOM=(28,30),PAIR_RANDOM=(30,32),EGO_RESPONSE_PERM=(32,34),RESPONSE_GENERIC=(34,38),DEGREE_COHERENCE=(38,42),GEOMETRY_GENERIC=(42,44),TAYLOR_LINEAR=(44,46),RAW_FOUR=(46,50),OLD_EGO=(50,52),LOO_DUP=(52,54))
CONTROLS={'SIGNED_REDUNDANCY':'SIGNED_REDUNDANCY__SHUFFLE','SHARED_COMPENSATION':'SHARED_ID_PERM','DIRECTIONAL_LEVERAGE':'DIRECTIONAL_LEVERAGE__SHUFFLE','MATCHED_REPLACEMENT':'REPLACE_RANDOM','PROVENANCE_INFLUENCE':'PROVENANCE_PERM','CROSS_SELF_CANCELLATION':'CROSS_SELF_PERM','TAYLOR_REMAINDER':'TAYLOR_REMAINDER__SHUFFLE','ROLE_COALITION':'ROLE_RANDOM','PAIR_SYNERGY':'PAIR_RANDOM','EGO_INFLUENCE':'EGO_RESPONSE_PERM'}
GENERICS=['LOO_DUP','RESPONSE_GENERIC','DEGREE_COHERENCE','GEOMETRY_GENERIC','TAYLOR_LINEAR','RAW_FOUR','OLD_EGO']
ARMS=NAMES+list(CONTROLS.values())+GENERICS
@njit
def dotnodes(ptr,ix,val,u,v):
 a=ptr[u];b=ptr[v];s=0.
 while a<ptr[u+1] and b<ptr[v+1]:
  if ix[a]==ix[b]:s+=val[a]*val[b];a+=1;b+=1
  elif ix[a]<ix[b]:a+=1
  else:b+=1
 return s
@njit
def dotrow(ptr,ix,val,u,y):
 out=0.
 for j in range(ptr[u],ptr[u+1]):out+=val[j]*y[ix[j]]
 return out
@njit
def locate(ptr,ix,u,v):
 lo=ptr[u];hi=ptr[u+1]
 while lo<hi:
  mid=(lo+hi)//2
  if ix[mid]<v:lo=mid+1
  else:hi=mid
 return lo if lo<ptr[u+1] and ix[lo]==v else -1
@njit
def step(s):
 s^=s<<np.uint64(13);s^=s>>np.uint64(7);s^=s<<np.uint64(17);return s
@njit
def permute(n,key):
 p=np.arange(n);s=np.uint64(key)^np.uint64(0x9e3779b97f4a7c15)
 for j in range(n-1,0,-1):
  s=step(s);k=int(s%np.uint64(j+1));a=p[j];p[j]=p[k];p[k]=a
 return p
@njit(parallel=True)
def references(ptr,ix,xptr,xix,xval,x,S,order,bptr,binid):
 m=len(ix);refs=np.full((m,16),-1,np.int32);meta=np.zeros((m,16,3),np.float64);h=np.zeros(m,np.float64);fallback=np.zeros(m,np.uint8)
 for i in prange(len(x)):
  for edge in range(ptr[i],ptr[i+1]):
   w=ix[edge];h[edge]=dotrow(xptr,xix,xval,w,S[i]);target=dotnodes(xptr,xix,xval,i,w);bucket=binid[w];pool=np.empty(32,np.int32);L=0
   for distance in range(len(bptr)-1):
    for direction in range(1 if distance==0 else 2):
     b=bucket if distance==0 else bucket-distance if direction==0 else bucket+distance
     if b<0 or b>=len(bptr)-1:continue
     for q in range(bptr[b],bptr[b+1]):
      z=order[q]
      if z==i or locate(ptr,ix,i,z)>=0:continue
      pool[L]=z;L+=1
      if L==32:break
     if L:break
    if L:
     fallback[edge]=1 if distance>0 else 0;break
   errors=np.empty(L,np.float64)
   for j in range(L):errors[j]=abs(dotnodes(xptr,xix,xval,i,pool[j])-target)
   sort=np.argsort(errors,kind='mergesort')
   for j in range(min(8,L)):
    for kind in range(2):
     slot=j+8*kind;z=pool[sort[j]] if kind==0 else pool[j];refs[edge,slot]=z;meta[edge,slot,0]=dotrow(xptr,xix,xval,z,S[i]);meta[edge,slot,1]=dotnodes(xptr,xix,xval,w,z);meta[edge,slot,2]=abs(dotnodes(xptr,xix,xval,i,z)-target)
 return refs,meta,h,fallback
@njit
def pair_summary(ids,delta,tau,H,start,count,n,T,kappa,xptr,xix,xval,random,key):
 if count<2:return 0.,0.,0
 chosen=permute(count,key)[:min(4,count)] if random else np.argsort(-np.abs(delta[start:start+count]),kind='mergesort')[:min(4,count)];p=0.;q=0.;num=0;f0=kappa*T/n if n>1e-12 else 0.
 for ii in range(len(chosen)):
  for jj in range(ii+1,len(chosen)):
   a=start+chosen[ii];b=start+chosen[jj];w=ids[a];z=ids[b];nw=1. if xptr[w+1]>xptr[w] else 0.;nz=1. if xptr[z+1]>xptr[z] else 0.;nn=np.sqrt(max(n*n+nw+nz+2*dotnodes(xptr,xix,xval,w,z)-2*H[a]-2*H[b],0.)) if count>2 else 0.;fa=kappa*(T-tau[a]-tau[b])/nn if nn>1e-10 else 0.;interaction=fa-f0+delta[a]+delta[b];p+=max(interaction,0.);q+=max(-interaction,0.);num+=1
 return p/num,q/num,num
@njit
def coalition(ids,delta,tau,mask,start,count,group_common,i,other,present,S,x,n,T,kappa):
 number=0;ts=0.;ds=0.
 for j in range(start,start+count):
  if mask[j]==group_common:number+=1;ts+=tau[j];ds+=delta[j]
 if number<2 or number>=count:return 0.,0
 remain=np.zeros(x.shape[1],np.float64)
 if number<=count-number:
  remain[:]=S[i]
  if present:remain-=x[other]
  for j in range(start,start+count):
   if mask[j]==group_common:remain-=x[ids[j]]
 else:
  for j in range(start,start+count):
   if mask[j]!=group_common:remain+=x[ids[j]]
 norm=np.sqrt(np.dot(remain,remain));after=kappa*(T-ts)/norm if norm>1e-10 else 0.;before=kappa*T/n if n>1e-12 else 0.;return abs(after-before+ds),1
@njit
def ego(ptr,ix,ids,values,start,count):
 if count<2:return 0.,0
 mean=values[start:start+count].mean();num=0.;den=0.;edges=0
 for j in range(start,start+count):
  a=ids[j];za=values[j]-mean
  for k in range(ptr[a],ptr[a+1]):
   b=ix[k];lo=start;hi=start+count
   while lo<hi:
    mid=(lo+hi)//2
    if ids[mid]<b:lo=mid+1
    else:hi=mid
   if lo<start+count and ids[lo]==b:num+=za*(values[lo]-mean);den+=za*za;edges+=1
 return (num/den if den>1e-16 else 0.),edges
@njit
def cancellation(q,b,start,count,permutation):
 mass=0.;difference=0.;product=0.;q2=0.;b2=0.
 for j in range(count):
  a=q[start+j];z=b[start+permutation[j]];mass+=abs(a)+abs(z);difference+=abs(a-z);product+=a*z;q2+=a*a;b2+=z*z
 return mass,difference,product,q2,b2
@njit(parallel=True)
def compute(ptr,ix,xptr,xix,xval,x,S,normS,hnode,hperm,refs,refmeta,edgeH,fallback,pairs):
 out=np.zeros((len(pairs),62),np.float32);degree=np.diff(ptr)
 for row in prange(len(pairs)):
  u=min(pairs[row,0],pairs[row,1]);v=max(pairs[row,0],pairs[row,1]);key=u*len(x)+v+20261065;present=locate(ptr,ix,u,v)>=0;e=1 if present else 0;du=degree[u]-e;dv=degree[v]-e;D=du+dv;nxu=1. if xptr[u+1]>xptr[u] else 0.;nxv=1. if xptr[v+1]>xptr[v] else 0.;cos=dotnodes(xptr,xix,xval,u,v);dxnorm=np.sqrt(max(nxu+nxv-2*cos,0.))
  a=dotrow(xptr,xix,xval,u,S[u]);b=dotrow(xptr,xix,xval,v,S[u]);c=dotrow(xptr,xix,xval,u,S[v]);d=dotrow(xptr,xix,xval,v,S[v]);nu=np.sqrt(max(normS[u]**2-2*e*b+e*nxv,0.));nv=np.sqrt(max(normS[v]**2-2*e*c+e*nxu,0.));ou=(a-e*cos)/nu if nu>1e-12 else 0.;cv=(b-e*nxv)/nu if nu>1e-12 else 0.;cu=(c-e*nxu)/nv if nv>1e-12 else 0.;ov=(d-e*cos)/nv if nv>1e-12 else 0.;Tu=a-b-e*(cos-nxv);Tv=c-d-e*(nxu-cos);r0=.5*(cu+cv-ou-ov);out[row,46:50]=np.array([cu,cv,ou,ov]);out[row,38]=np.log1p(D);out[row,39]=abs(np.log1p(du)-np.log1p(dv));hcU=nu/du if du else 0.;hcV=nv/dv if dv else 0.;out[row,40]=.5*(hcU+hcV);out[row,41]=abs(hcU-hcV);out[row,54]=D
  if D==0:continue
  ids=np.empty(D,np.int32);delta=np.zeros(D);tau=np.zeros(D);H=np.zeros(D);qresp=np.zeros(D);bresp=np.zeros(D);geom=np.zeros(D);linear=np.zeros(D);common=np.zeros(D,np.bool_);hp=np.zeros(D);hps=np.zeros(D);repl=np.zeros((D,2));validrepl=0;matchsame=0;tvalid=0;errsum=0.
  at=0
  for side in range(2):
   i=u if side==0 else v;other=v if side==0 else u;count=du if side==0 else dv;n=nu if side==0 else nv;T=Tu if side==0 else Tv;kappa=-.5 if side==0 else .5;crossraw=b-e*nxv if side==0 else c-e*nxu;ownraw=a-e*cos if side==0 else d-e*cos
   for edge in range(ptr[i],ptr[i+1]):
    w=ix[edge]
    if w==other:continue
    ids[at]=w;xu=dotnodes(xptr,xix,xval,u,w);xv=dotnodes(xptr,xix,xval,v,w);tw=xu-xv;own=xu if side==0 else xv;cross=xv if side==0 else xu;h=edgeH[edge]-e*cross;nw=1. if xptr[w+1]>xptr[w] else 0.;nn=np.sqrt(max(n*n+nw-2*h,0.)) if count>1 else 0.;tau[at]=tw;H[at]=h;qm=.5*((crossraw/n if n>1e-12 else 0.)-((crossraw-cross)/nn if nn>1e-10 else 0.));bm=.5*((ownraw/n if n>1e-12 else 0.)-((ownraw-own)/nn if nn>1e-10 else 0.));qresp[at]=qm;bresp[at]=bm;delta[at]=qm-bm
    if n>1e-8:linear[at]=kappa*(tw/n-T*h/(n**3));tvalid+=1
    dotm=(n*n-h)/(n*nn) if n>1e-12 and nn>1e-10 else 0.;rotation=np.sqrt(max(2-2*min(1.,max(-1.,dotm)),0.)) if n>1e-12 and nn>1e-10 else 1. if (n>1e-12 or nn>1e-10) else 0.;geom[at]=.5*dxnorm*rotation;hp[at]=hnode[w];zsrc=hperm[w];hps[at]=hcU if zsrc==u else hcV if zsrc==v else hnode[zsrc]
    for kind in range(2):
     slot=-1
     for j in range(8*kind,8*kind+8):
      z=refs[edge,j]
      if z>=0 and z!=u and z!=v:slot=j;break
     if slot>=0:
      z=refs[edge,slot];tz=dotnodes(xptr,xix,xval,u,z)-dotnodes(xptr,xix,xval,v,z);nz=1. if xptr[z+1]>xptr[z] else 0.;sz=refmeta[edge,slot,0]-e*dotnodes(xptr,xix,xval,other,z);nnr=np.sqrt(max(n*n+nw+nz-2*h+2*sz-2*refmeta[edge,slot,1],0.));before=kappa*T/n if n>1e-12 else 0.;after=kappa*(T-tw+tz)/nnr if nnr>1e-10 else 0.;repl[at,kind]=before-after
      if kind==0:validrepl+=1;matchsame+=1-int(fallback[edge]);errsum+=refmeta[edge,slot,2]
    at+=1
  pos=np.maximum(delta,0.);neg=np.maximum(-delta,0.);psum=pos.sum();nsum=neg.sum();p2=np.dot(pos,pos);n2=np.dot(neg,neg);out[row,0]=psum**2/(D*p2) if p2>1e-20 else 0.;out[row,1]=nsum**2/(D*n2) if n2>1e-20 else 0.;gs=geom.sum();out[row,4]=psum/gs if gs>1e-12 else 0.;out[row,5]=nsum/gs if gs>1e-12 else 0.;out[row,42]=gs/D;out[row,43]=geom.max()
  for kind in range(2):
   p=0.;n=0.
   for j in range(D):p+=max(repl[j,kind],0.);n+=max(-repl[j,kind],0.)
   col=6 if kind==0 else 22;out[row,col]=p/D;out[row,col+1]=n/D
  for kind in range(2):
   hval=hp if kind==0 else hps;total=hval.sum();col=8 if kind==0 else 24;out[row,col]=np.dot(hval,pos)/total if total>1e-12 else 0.;out[row,col+1]=np.dot(hval,neg)/total if total>1e-12 else 0.
  for kind in range(2):
   mass=diff=prod=q2=b2=0.
   for start,count in [(0,du),(du,dv)]:
    pp=np.arange(count) if kind==0 else permute(count,key+count+47+start);ma,di,pr,qv,bv=cancellation(qresp,bresp,start,count,pp);mass+=ma;diff+=di;prod+=pr;q2+=qv;b2+=bv
   col=10 if kind==0 else 26;out[row,col]=(mass-diff)/mass if mass>1e-12 else 0.;out[row,col+1]=prod/np.sqrt(q2*b2) if q2*b2>1e-24 else 0.
  eps=delta-linear;valid=np.zeros(D,np.bool_);valid[:du]=nu>1e-8;valid[du:]=nv>1e-8;eps[~valid]=0.;out[row,12]=np.abs(eps).sum()/D;out[row,13]=np.dot(np.sign(delta),eps)/D;out[row,44]=np.abs(linear).sum()/D;out[row,45]=np.dot(np.sign(delta),linear)/D;out[row,34:38]=np.array([psum/D,nsum/D,p2/D,n2/D]);out[row,52]=max(delta.max(),0.);out[row,53]=max(-delta.min(),0.)
  ci=np.empty(min(du,dv),np.int32);cj=np.empty(min(du,dv),np.int32);i=0;j=du;nc=0
  while i<du and j<D:
   if ids[i]==ids[j]:common[i]=True;common[j]=True;ci[nc]=i;cj[nc]=j;nc+=1;i+=1;j+=1
   elif ids[i]<ids[j]:i+=1
   else:j+=1
  if nc:
   permutation=permute(nc,key+71)
   for mode in range(2):
    p=0.;n=0.
    for j in range(nc):
     product=delta[ci[j]]*delta[cj[j if mode==0 else permutation[j]]];p+=np.sqrt(max(product,0.));n+=np.sqrt(max(-product,0.))
    col=2 if mode==0 else 20;out[row,col]=p/nc;out[row,col+1]=n/nc
  proper=0;pcount=0;egoedges=0
  for mode in range(2):
   for side in range(2):
    start=0 if side==0 else du;count=du if side==0 else dv;n=nu if side==0 else nv;T=Tu if side==0 else Tv;kappa=-.5 if side==0 else .5;i=u if side==0 else v;other=v if side==0 else u;mask=common.copy()
    if mode==1:
     mask[start:start+count]=False;permutation=permute(count,key+side+131)
     for z in range(nc):mask[start+permutation[z]]=True
    for role in range(2):
     value,ok=coalition(ids,delta,tau,mask,start,count,role==0,i,other,present,S,x,n,T,kappa);col=(14 if mode==0 else 28)+role;out[row,col]+=.5*value
     if mode==0:proper+=ok
    p,nv2,num=pair_summary(ids,delta,tau,H,start,count,n,T,kappa,xptr,xix,xval,mode==1,key+side+181);col=16 if mode==0 else 30;out[row,col]+=.5*p;out[row,col+1]+=.5*nv2
    if mode==0:pcount+=num
  org=np.zeros(2);old=np.zeros(2);sham=np.zeros(2)
  for side in range(2):
   start=0 if side==0 else du;count=du if side==0 else dv;value,edges=ego(ptr,ix,ids,delta,start,count);org[side]=value;old[side]=ego(ptr,ix,ids,tau,start,count)[0];permutation=permute(count,key+side+251);fake=delta.copy()
   for j in range(count):fake[start+j]=delta[start+permutation[j]]
   sham[side]=ego(ptr,ix,ids,fake,start,count)[0];egoedges+=edges
  out[row,18]=org.mean();out[row,19]=abs(org[0]-org[1]);out[row,32]=sham.mean();out[row,33]=abs(sham[0]-sham[1]);out[row,50]=old.mean();out[row,51]=abs(old[0]-old[1]);out[row,55]=nc;out[row,56]=validrepl;out[row,57]=matchsame;out[row,58]=proper;out[row,59]=pcount;out[row,60]=egoedges;out[row,61]=tvalid
 return out
