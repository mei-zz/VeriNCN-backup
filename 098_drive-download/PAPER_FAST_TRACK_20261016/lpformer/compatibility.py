"""Coordinate aligned lookup fixing upstream explicit-zero sparse index bug.

No learned layers or equations change. Unlike multiplication of sparse tensors,
direct lookup cannot silently retain/drop mismatched explicit zeros in torch 2.8.
"""
import torch
from models.link_transformer import LinkTransformer as OfficialLinkTransformer

class LinkTransformer(OfficialLinkTransformer):
    def get_ppr_vals(self,batch,pair_diff_adj,test_set=False):
        pair_diff_adj=pair_diff_adj.coalesce()
        ix=pair_diff_adj.indices();types=pair_diff_adj.values()
        ix=ix[:,types!=0];types=types[types!=0]
        ppr=self.get_ppr(test_set).coalesce()
        n=ppr.size(1);keys=ppr.indices()[0]*n+ppr.indices()[1]
        def lookup(nodes):
            q=nodes[ix[0]]*n+ix[1]
            pos=torch.searchsorted(keys,q)
            safe=pos.clamp(max=max(0,keys.numel()-1))
            ok=(pos<keys.numel())&(keys[safe]==q)
            return torch.where(ok,ppr.values()[safe],torch.zeros_like(q,dtype=ppr.dtype))
        return ix,types,lookup(batch[0]),lookup(batch[1])
