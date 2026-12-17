"""Exact piecewise-affine Cartesian pooling. Ranks are fixed, weights trainable.

The range backward implements torch.amax's equal sharing among ALL maximal
tokens, including multiplicities; ReLU's derivative at zero is zero.
It does not change the frozen R-HSPE encoder or its rank definitions.
"""
import torch


def tokens(a, b):
    aa, bb = torch.broadcast_tensors(a[:, None], b[None, :])
    return torch.stack((aa+bb, (aa-bb).abs(), aa*bb, torch.ones_like(aa)), -1)


def naive(a, b, weights):
    if not a.numel() or not b.numel():
        return weights.sum(1)*0, weights.sum(1)*0
    z = (tokens(a,b).reshape(-1,4) @ weights.T).relu()
    return z.mean(0), z.amax(0)


def chunked(a,b,weights,chunk=64):
    if not a.numel() or not b.numel(): return naive(a,b,weights)
    # Concatenation of per-row maxima requires multiplicity correction;
    # use explicit weighted reduction rather than max over chunk maxima.
    return _Weighted.apply(a,b,weights,chunk)


class _Weighted(torch.autograd.Function):
    @staticmethod
    def forward(ctx,a,b,w,chunk):
        total=w.new_zeros(w.shape[0]); mx=total.clone(); count=total.clone()
        gradmean=w.new_zeros(w.shape); gradmax=gradmean.clone()
        for aa in a.split(chunk):
            t=tokens(aa,b).reshape(-1,4); z=t @ w.T; active=z>0
            total+=z.relu().sum(0); gradmean+=active.T.to(w.dtype) @ t
            local=z.relu().amax(0); new=torch.maximum(mx,local)
            keep=mx==new; gradmax*=keep[:,None]; count*=keep
            equal=(z==new)&(new>0)
            gradmax+=equal.T.to(w.dtype) @ t; count+=equal.sum(0); mx=new
        ctx.save_for_backward(gradmean/(len(a)*len(b)),gradmax/count.clamp_min(1)[:,None])
        return total/(len(a)*len(b)), mx
    @staticmethod
    def backward(ctx,gm,gx):
        dm,dx=ctx.saved_tensors
        return None,None,gm[:,None]*dm+gx[:,None]*dx,None


def unique_weighted(a,b,w):
    return _Range.apply(a,b,w,True)[:2]


def range_pool(a,b,w):
    return _Range.apply(a,b,w,False)[:2]


def candidate_pool(supports,w,method='range'):
    """Aggregate true support-wise Cartesian multisets, with global max ties."""
    supports=[(a,b) for a,b in supports if a.numel() and b.numel()]
    if not supports:return w.sum(1)*0,w.sum(1)*0
    if method=='naive':
        t=torch.cat([tokens(a,b).reshape(-1,4) for a,b in supports])
        z=(t@w.T).relu();return z.mean(0),z.amax(0)
    if method=='chunked':
        # Independent candidate wrapper uses bounded support Cartesian chunks;
        # global max reduction tracks original-token multiplicities explicitly.
        return _CandidateChunked.apply(supports,w)
    outputs=[_Range.apply(a,b,w,method=='unique_weighted') for a,b in supports]
    denom=sum(len(a)*len(b) for a,b in supports)
    mean=sum(o[0]*(len(a)*len(b)) for o,(a,b) in zip(outputs,supports))/denom
    mx=torch.stack([o[1].detach() for o in outputs]).amax(0)
    counts=[o[2].detach()*(o[1].detach()==mx) for o in outputs]
    total=sum(counts).clamp_min(1)
    differentiable_max=mx+sum((o[1]-o[1].detach())*c/total for o,c in zip(outputs,counts))
    return mean,differentiable_max


class _CandidateChunked(torch.autograd.Function):
    @staticmethod
    def forward(ctx,supports,w):
        total=w.new_zeros(w.shape[0]);mx=total.clone();count=total.clone()
        dm=torch.zeros_like(w);dx=torch.zeros_like(w);nt=0
        for a,b in supports:
            nt+=len(a)*len(b)
            for aa in a.split(64):
                t=tokens(aa,b).reshape(-1,4);z=t@w.T
                total+=z.relu().sum(0);dm+=(z>0).T.to(w.dtype)@t
                new=torch.maximum(mx,z.relu().amax(0));keep=mx==new
                dx*=keep[:,None];count*=keep
                eq=(z==new)&(new>0);dx+=eq.T.to(w.dtype)@t;count+=eq.sum(0);mx=new
        ctx.save_for_backward(dm/nt,dx/count.clamp_min(1)[:,None]);return total/nt,mx
    @staticmethod
    def backward(ctx,gm,gx):
        dm,dx=ctx.saved_tensors;return None,gm[:,None]*dm+gx[:,None]*dx


class _Range(torch.autograd.Function):
    @staticmethod
    def forward(ctx,a,b,w,explicit_unique):
        h=w.shape[0]
        if not a.numel() or not b.numel():
            ctx.save_for_backward(torch.zeros_like(w),torch.zeros_like(w))
            return w.new_zeros(h),w.new_zeros(h),w.new_zeros(h)
        av,ac=torch.unique(a,sorted=True,return_counts=True)
        bv,bc=torch.unique(b,sorted=True,return_counts=True)
        ac=ac.to(w.dtype); bc=bc.to(w.dtype)
        if explicit_unique:
            t=tokens(av,bv).reshape(-1,4); mass=(ac[:,None]*bc[None,:]).reshape(-1)
            z=t@w.T; active=z>0; mx=z.relu().amax(0)
            dm=(active.to(w.dtype)*mass[:,None]).T@t/(len(a)*len(b))
            eq=(z==mx)&(mx>0); em=eq.to(w.dtype)*mass[:,None]
            dx=(em.T@t)/em.sum(0).clamp_min(1)[:,None]
            mean=(z.relu()*mass[:,None]).sum(0)/(len(a)*len(b))
            ctx.save_for_backward(dm,dx); return mean,mx,em.sum(0)
        # A row per unique left rank and neuron, two monotone affine pieces.
        x=av[:,None].expand(-1,h); aw=ac[:,None].expand_as(x)
        split=torch.searchsorted(bv,av,right=True)[:,None].expand_as(x)
        n=len(bv); zero=torch.zeros_like(split); full=torch.full_like(split,n)
        pc=torch.cat((bc.new_zeros(1),bc.cumsum(0)))
        ps=torch.cat((bv.new_zeros(1),(bv*bc).cumsum(0)))
        def val(index):
            y=bv[index.clamp(0,n-1)]
            # Same elementary feature construction as explicit implementation.
            return (x+y)*w[:,0]+(x-y).abs()*w[:,1]+x*y*w[:,2]+w[:,3]
        def stats(lo,hi,left):
            cnt=pc[hi]-pc[lo]; sy=ps[hi]-ps[lo]
            return torch.stack((cnt*x+sy,(cnt*x-sy) if left else (sy-cnt*x),x*sy,cnt),-1)
        segments=[]; maximum=w.new_zeros(x.shape)
        for left,lo,hi in ((True,zero,split),(False,split,full)):
            alpha=w[:,0]+(-w[:,1] if left else w[:,1])+x*w[:,2]
            inc=alpha>=0
            lv=val(lo); rv=val((hi-1).clamp_min(0))
            maximum=torch.maximum(maximum,torch.where(hi>lo,torch.maximum(lv,rv),torch.zeros_like(lv)))
            l=lo.clone(); r=hi.clone()
            # Find first positive for increasing, first nonpositive for decreasing.
            for _ in range((n+1).bit_length()):
                mid=(l+r)//2; v=val(mid)
                move=torch.where(inc,v<=0,v>0)&(l<r)
                r=torch.where((~move)&(l<r),mid,r); l=torch.where(move,mid+1,l)
            poslo=torch.where(inc,l,lo); poshi=torch.where(inc,hi,l)
            segments.append((left,lo,hi,inc,stats(poslo,poshi,left)))
        mx=maximum.amax(0)
        dm=w.new_zeros(w.shape); dx=dm.clone(); nt=w.new_zeros(h)
        for left,lo,hi,inc,ss in segments:
            dm+=(ss*aw[:,:,None]).sum(0)
            # Equal-max interval, including every duplicated rank, not just endpoints.
            bounds=[]
            for strict in (False,True):
                l=lo.clone();r=hi.clone()
                for _ in range((n+1).bit_length()):
                    mid=(l+r)//2; v=val(mid)
                    if strict: move=torch.where(inc,v<=mx,v>=mx)&(l<r)
                    else: move=torch.where(inc,v<mx,v>mx)&(l<r)
                    r=torch.where((~move)&(l<r),mid,r);l=torch.where(move,mid+1,l)
                bounds.append(l)
            ms=stats(bounds[0],bounds[1],left)*aw[:,:,None]*(mx>0)[None,:,None]
            dx+=ms.sum(0);nt+=ms[:,:,3].sum(0)
        dm/=len(a)*len(b);dx/=nt.clamp_min(1)[:,None]
        # Summing aggregate sufficient statistics avoids all Cartesian activations.
        mean=(dm*w).sum(1)
        ctx.save_for_backward(dm,dx)
        return mean,mx,nt
    @staticmethod
    def backward(ctx,gm,gx,gcount):
        dm,dx=ctx.saved_tensors
        return None,None,gm[:,None]*dm+gx[:,None]*dx,None
