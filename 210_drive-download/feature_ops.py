"""Exact candidate-local semantics; no labels, fitted losses or evaluation graphs."""
import numpy as np
from numba import njit,prange
NAMES=['SIGNED_COORD','NEIGHBOR_DOMINANCE','DIRECTION_ENERGY_RANK','IDENTITY_RESIDUAL_METRIC','SEMANTIC_P3','ENDPOINT_COV_EXCESS','CROSS_BRANCH_EXCESS','LOCAL_SPAN_RIDGE16','LOO_INFLUENCE','EGO_SUPPORT_ORGANIZATION']
@njit
def dotrow(ptr,ix,val,u,y):
 s=0.
 for j in range(ptr[u],ptr[u+1]):s+=val[j]*y[ix[j]]
 return s
@njit
def dotnodes(ptr,ix,val,u,v):
 a=ptr[u];b=ptr[v];s=0.
 while a<ptr[u+1] and b<ptr[v+1]:
  if ix[a]==ix[b]:s+=val[a]*val[b];a+=1;b+=1
  elif ix[a]<ix[b]:a+=1
  else:b+=1
 return s
@njit
def contains(ptr,ix,u,v):
 lo=ptr[u];hi=ptr[u+1]
 while lo<hi:
  mid=(lo+hi)//2
  if ix[mid]<v:lo=mid+1
  else:hi=mid
 return lo<ptr[u+1] and ix[lo]==v
@njit
def directions(xptr,xix,xval,u,v,su,sv,nu,nv):
 cu=dotrow(xptr,xix,xval,u,sv)/nv if nv>1e-12 else 0.;cv=dotrow(xptr,xix,xval,v,su)/nu if nu>1e-12 else 0.;ou=dotrow(xptr,xix,xval,u,su)/nu if nu>1e-12 else 0.;ov=dotrow(xptr,xix,xval,v,sv)/nv if nv>1e-12 else 0.
 return cu,cv,ou,ov
@njit
def energy_rank(tu,tv):
 if len(tu)==0 or len(tv)==0:return 0.,0.
 a=np.sort(tu);b=np.sort(tv);nb=len(b);na=len(a);totalb=b.sum();prefix=0.;lo=0;hi=0;cross=0.;rank=0.
 for x in a:
  while lo<nb and b[lo]<x-1e-12:prefix+=b[lo];lo+=1
  if hi<lo:hi=lo
  while hi<nb and b[hi]<=x+1e-12:hi+=1
  cross+=x*(2*lo-nb)+totalb-2*prefix;rank+=lo-(nb-hi)
 within_a=0.;within_b=0.
 for i in range(na):within_a+=(2*i-na+1)*a[i]
 for i in range(nb):within_b+=(2*i-nb+1)*b[i]
 e=2*cross/(na*nb)-2*within_a/(na*na)-2*within_b/(nb*nb)
 return rank/(na*nb),max(0.,e)
@njit
def quad(y,P,other,remove):
 value=0.;yp=0.;op=0.
 for i in range(len(y)):
  for j in range(len(y)):
   value+=y[i]*P[i,j]*y[j]
   if remove:yp+=y[i]*P[i,j]*other[j];op+=other[i]*P[i,j]*other[j]
 return value+yp*yp/max(1-op,1e-12) if remove else value
@njit
def ego_stat(ptr,ix,u,v,t):
 if len(t)==0:return 0.
 avg=t.mean();numerator=0.;denominator=0.;skip=contains(ptr,ix,u,v);counter=0
 for j in range(ptr[u],ptr[u+1]):
  a=ix[j]
  if a==v:continue
  za=t[counter]-avg;counter+=1
  for k in range(ptr[a],ptr[a+1]):
   b=ix[k]
   if b==v:continue
   lo=ptr[u];hi=ptr[u+1]
   while lo<hi:
    mid=(lo+hi)//2
    if ix[mid]<b:lo=mid+1
    else:hi=mid
   if lo<ptr[u+1] and ix[lo]==b:
    pos=lo-ptr[u]-(1 if skip and b>v else 0);zb=t[pos]-avg;numerator+=za*zb;denominator+=za*za
 return numerator/denominator if denominator>1e-16 else 0.

@njit(parallel=True)
def compute(ptr,ix,edgecos,xptr,xix,xval,x,S1,norm1,T2,norm2,SW,normw,cohsum,Z,SZ,Q,Pinv,R,SR,pairs):
 out=np.zeros((len(pairs),34),np.float32);d=np.diff(ptr)
 for row in prange(len(pairs)):
  u=min(pairs[row,0],pairs[row,1]);v=max(pairs[row,0],pairs[row,1]);present=contains(ptr,ix,u,v);e=1 if present else 0;du=d[u]-e;dv=d[v]-e;c=dotnodes(xptr,xix,xval,u,v)
  su=S1[u];sv=S1[v];nu=norm1[u];nv=norm1[v]
  if present:su=S1[u]-x[v];sv=S1[v]-x[u];nu=np.sqrt(max(np.dot(su,su),0.));nv=np.sqrt(max(np.dot(sv,sv),0.))
  cu,cv,ou,ov=directions(xptr,xix,xval,u,v,su,sv,nu,nv);r=.5*(cu+cv-ou-ov)
  out[row,20]=nu;out[row,21]=nv;out[row,22]=cu;out[row,23]=cv;out[row,24]=ou;out[row,25]=ov
  a=xptr[u];b=xptr[v];pos=0.;neg=0.
  while a<xptr[u+1] or b<xptr[v+1]:
   ia=xix[a] if a<xptr[u+1] else x.shape[1]+1;ib=xix[b] if b<xptr[v+1] else x.shape[1]+1
   if ia==ib:k=ia;dx=xval[a]-xval[b];a+=1;b+=1
   elif ia<ib:k=ia;dx=xval[a];a+=1
   else:k=ib;dx=-xval[b];b+=1
   dm=(su[k]/nu if nu>1e-12 else 0.)-(sv[k]/nv if nv>1e-12 else 0.);z=-.5*dx*dm;pos+=max(z,0.);neg+=max(-z,0.)
  out[row,0]=pos;out[row,1]=neg
  tu=np.empty(du,np.float64);tv=np.empty(dv,np.float64);au=0.;av=0.;ii=0;dd=np.sqrt(max((1. if xptr[u+1]>xptr[u] else 0.)+(1. if xptr[v+1]>xptr[v] else 0.)-2*c,0.));rmin=r;rmax=r;Lu=.5*(cv-ou);Lv=.5*(cu-ov)
  for j in range(ptr[u],ptr[u+1]):
   w=ix[j]
   if w==v:continue
   t=dotnodes(xptr,xix,xval,u,w)-dotnodes(xptr,xix,xval,v,w);tu[ii]=t/dd if dd>1e-12 else 0.;au+=-np.sign(t);ii+=1
   nnew=np.sqrt(max(nu*nu+(1. if xptr[w+1]>xptr[w] else 0.)-2*dotrow(xptr,xix,xval,w,su),0.)) if du>1 else 0.;replacement=.5*((cv-ou)*nu+t)/nnew if nnew>1e-10 else 0.;rw=r-Lu+replacement;rmin=min(rmin,rw);rmax=max(rmax,rw)
  ii=0
  for j in range(ptr[v],ptr[v+1]):
   w=ix[j]
   if w==u:continue
   t=dotnodes(xptr,xix,xval,u,w)-dotnodes(xptr,xix,xval,v,w);tv[ii]=t/dd if dd>1e-12 else 0.;av+=np.sign(t);ii+=1
   nnew=np.sqrt(max(nv*nv+(1. if xptr[w+1]>xptr[w] else 0.)-2*dotrow(xptr,xix,xval,w,sv),0.)) if dv>1 else 0.;replacement=.5*((cu-ov)*nv-t)/nnew if nnew>1e-10 else 0.;rw=r-Lv+replacement;rmin=min(rmin,rw);rmax=max(rmax,rw)
  fu=au/du if du else 0.;fv=av/dv if dv else 0.;out[row,2]=.5*(fu+fv);out[row,3]=abs(fu-fv);aa,ee=energy_rank(tu,tv);out[row,4]=aa;out[row,5]=ee
  # Identity-metric is a trainable arm using node sketches and cols20:22.
  out[row,6]=r;out[row,7]=c
  out[row,16]=r-rmin;out[row,17]=rmax-r;eu=ego_stat(ptr,ix,u,v,tu);ev=ego_stat(ptr,ix,v,u,tv);out[row,18]=.5*(eu+ev);out[row,19]=abs(eu-ev)
  paths=0;weighted=0.;tsa=0.;tsb=0.;tab=0.;ta2=0.;tb2=0.
  for j in range(ptr[u],ptr[u+1]):
   a=ix[j]
   if a==v:continue
   for k in range(ptr[a],ptr[a+1]):
    b=ix[k]
    if b==u or b==v or b==a:continue
    if contains(ptr,ix,v,b):
     paths+=1;weighted+=edgecos[k];ta=(dotnodes(xptr,xix,xval,u,a)-dotnodes(xptr,xix,xval,v,a))/dd if dd>1e-12 else 0.;tb=(dotnodes(xptr,xix,xval,u,b)-dotnodes(xptr,xix,xval,v,b))/dd if dd>1e-12 else 0.;tsa+=ta;tsb+=tb;tab+=ta*tb;ta2+=ta*ta;tb2+=tb*tb
  if paths:
   s=weighted/paths;bg=.5*((cohsum[u]-e*c)/du+(cohsum[v]-e*c)/dv);out[row,8]=np.log1p(paths)*(s-bg);out[row,9]=np.log1p(paths)*s;ab=tab/paths;mprod=tsa*tsb/(paths*paths);J=ab-mprod;vara=max(ta2/paths-(tsa/paths)**2,0);varb=max(tb2/paths-(tsb/paths)**2,0);variance=vara*varb;out[row,12]=J;out[row,13]=J/np.sqrt(variance) if variance>1e-18 else 0.;out[row,30]=ab;out[row,31]=mprod;out[row,32]=vara;out[row,33]=varb
  covdot=0.;covu2=0.;covv2=0.;pu=np.zeros(Z.shape[1]);pv=np.zeros(Z.shape[1]);direction=Z[u]-Z[v];dn=np.sqrt(np.dot(direction,direction));direction=direction/dn if dn>1e-12 else direction*0.
  if du>0 and dv>0:
   for j in range(Z.shape[1]):
    um=(SZ[u,j]-e*Z[v,j])/du;vm=(SZ[v,j]-e*Z[u,j])/dv
    for k in range(Z.shape[1]):
     un=(SZ[u,k]-e*Z[v,k])/du;vn=(SZ[v,k]-e*Z[u,k])/dv
     uc=(Q[u,j,k]-e*Z[v,j]*Z[v,k])/du-um*un;vc=(Q[v,j,k]-e*Z[u,j]*Z[u,k])/dv-vm*vn;covdot+=uc*vc;covu2+=uc*uc;covv2+=vc*vc;pu[j]+=uc*direction[k];pv[j]+=vc*direction[k]
   excess=2*np.dot(pu,pv)-np.dot(direction,pu)*np.dot(direction,pv);scale=np.sqrt(covu2*covv2);normalized=excess/(scale+1e-8);out[row,10]=excess;out[row,11]=normalized;out[row,26]=covdot;out[row,27]=covdot-excess;out[row,28]=scale;out[row,29]=normalized
  euv=quad(Z[v],Pinv[u],Z[v],present);euu=quad(Z[u],Pinv[u],Z[v],present);evu=quad(Z[u],Pinv[v],Z[u],present);evv=quad(Z[v],Pinv[v],Z[u],present);xu=euv-euu;xv=evu-evv;out[row,14]=.5*(xu+xv);out[row,15]=abs(xu-xv)
 return out
