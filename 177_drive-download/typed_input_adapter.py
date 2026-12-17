"""Draft input-only adapter. No model, sampler, training loop or test reader."""
import numpy as np

class TypedInputAdapter:
    def __init__(self, edges, node_types, schema, target_relation, symmetric_target=False):
        self.edges=np.unique(np.asarray(edges,dtype=np.int64),axis=0)
        self.types=np.asarray(node_types,dtype=np.int64)
        self.schema={int(k):tuple(v) for k,v in schema.items()}
        self.target=int(target_relation);self.symmetric=bool(symmetric_target)
        self.inverse_offset=max(self.schema)+1
        assert self.edges.ndim==2 and self.edges.shape[1]==3
        for r,(ht,tt) in self.schema.items():
            rows=self.edges[self.edges[:,1]==r]
            assert np.all(self.types[rows[:,0]]==ht) and np.all(self.types[rows[:,2]]==tt)
        assert set(self.edges[:,1])<=set(self.schema)

    def normalise_query(self,u,r,v):
        u,r,v=int(u),int(r),int(v)
        if u<0 or v<0 or u>=len(self.types) or v>=len(self.types):raise ValueError('Node out of range')
        if r==self.target+self.inverse_offset:u,v,r=v,u,self.target
        if r!=self.target:raise ValueError('Only the predeclared target relation is scored')
        ht,tt=self.schema[r]
        if self.types[u]!=ht or self.types[v]!=tt:raise ValueError('Illegal typed query')
        if u==v:raise ValueError('Self-links excluded by the draft protocol')
        if self.symmetric and u>v:u,v=v,u
        return u,r,v

    def masked_arcs(self,u,r,v):
        u,r,v=self.normalise_query(u,r,v);e=self.edges
        drop=(e[:,0]==u)&(e[:,1]==r)&(e[:,2]==v)
        if self.symmetric:drop|=(e[:,0]==v)&(e[:,1]==r)&(e[:,2]==u)
        forward=e[~drop]
        inverse=forward[:,[2,1,0]].copy();inverse[:,1]+=self.inverse_offset
        arcs=np.unique(np.concatenate([forward,inverse]),axis=0)
        assert not np.any((arcs[:,0]==u)&(arcs[:,1]==r)&(arcs[:,2]==v))
        assert not np.any((arcs[:,0]==v)&(arcs[:,1]==r+self.inverse_offset)&(arcs[:,2]==u))
        return arcs

    def flat_context_edges(self,u,r,v):
        u,r,v=self.normalise_query(u,r,v);arcs=self.masked_arcs(u,r,v)
        # Projection is an explicit adapter, never a relation-aware encoder claim.
        # Refuse candidates for which an unrelated parallel relation would make
        # legacy pair deletion inconsistent with relation-specific masking.
        parallel=((arcs[:,0]==u)&(arcs[:,2]==v))|((arcs[:,0]==v)&(arcs[:,2]==u))
        if np.any(parallel):raise ValueError('Parallel relation: legacy pair projection is ambiguous')
        pairs=np.sort(arcs[:,[0,2]],axis=1)
        pairs=pairs[pairs[:,0]!=pairs[:,1]]
        return np.unique(pairs,axis=0)

    def scalar_l3_features(self,x,u,r,v):
        u,r,v=self.normalise_query(u,r,v);edges=self.flat_context_edges(u,r,v)
        x=np.asarray(x,dtype=np.float64)
        x=x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
        mu=[]
        for p in (u,v):
            ns=np.r_[edges[edges[:,0]==p,1],edges[edges[:,1]==p,0]]
            z=x[ns].sum(0);mu.append(z/max(np.linalg.norm(z),1e-12))
        q=(x[u].dot(mu[1])+x[v].dot(mu[0]))/2
        b=(x[u].dot(mu[0])+x[v].dot(mu[1]))/2
        return np.asarray([x[u].dot(x[v]),q-b])

def load_released_inputs(folder):
    """Do not accidentally feed a review draft into a training queue."""
    from pathlib import Path
    import json
    folder=Path(folder)
    release=folder/'PROTOCOL_RELEASE.json'
    if not release.is_file():raise RuntimeError('Protocol not released; approval still pending')
    status=json.loads(release.read_text(encoding='utf8'))
    if status.get('approved') is not True:raise RuntimeError('Protocol not approved')
    with np.load(folder/'VISIBLE_TYPED_DRAFT.npz',allow_pickle=False) as z:
        return {k:z[k].copy() for k in z.files}
