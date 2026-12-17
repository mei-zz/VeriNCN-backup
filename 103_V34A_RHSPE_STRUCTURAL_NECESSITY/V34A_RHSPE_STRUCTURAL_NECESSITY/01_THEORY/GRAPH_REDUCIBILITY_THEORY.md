# Graph reducibility of the frozen raw-star encoder

Let G be the candidate-masked undirected simple training graph, with adjacency A. The implemented raw star at each non-isolated center c is e_c={c}∪N(c), retaining c as a distinct hyperedge identity. If isolated-center singleton stars are included, the incidence matrix is H=I+A. The implementation omits those singleton columns; this changes only diagonal entries of HHᵀ because an isolated center cannot contain a distinct pair. Distinct duplicate member sets remain separate columns because center identity is retained.

For distinct x,w, the number of stars containing both is therefore m(x,w)=Σ_c H[x,c]H[w,c]=2A[x,w]+(A²)[x,w]. The two A terms are the stars centered at x and w when xw is an edge; A² counts common-neighbor centers. The identity is applied to the graph after removing a positive target edge, never to the unmasked training graph for that candidate.

For candidate (u,v), let W be the distinct support vertices other than u,v for which m(u,w)>0 and m(v,w)>0. Then S=|W| and T=Σ_{w∈W}m(u,w)m(v,w). The frozen R-HSPE projection computes the same multiplicities from the raw-star incidence and returns support_count=S and token_count=T. The V17.1 rank-pair descriptors are deterministic functions of the training-only ECDF of active star sizes and the candidate-masked center sizes. They can be rebuilt directly from A, degree and target masking without reading stored hyperedge tokens.

## Source convention and exactness

- Isolated centers: omitted. Their singleton stars cannot affect off-diagonal m(x,w), S or T.
- Duplicate member sets: retained with separate center identities, as required for the two A contributions on an edge.
- Target removal: for a positive target (u,v), construct the candidate-masked neighborhood sets before calculating m, centers or effective star sizes.
- Effective memberships: endpoint-centered stars lose the target neighbor; a star of size one emits no native token.
- Endpoint symmetry: support and token multisets are compared after swapping u and v using the symmetric V17.1 descriptor map.

Exhaustive n=4 and deterministic random toy-graph checks rebuild the graph after target-edge removal and compare the frozen projection, exact graph formula, source token constructor and graph-only token constructor. Real Cora, PubMed and CiteSeer candidate caches repeat the equality check for every cached pair. See `GRAPH_REDUCIBILITY_AUDIT.json` and dataset feature metadata.

## Interpretation

A successful graph-only reconstruction proves that this raw-star hypergraph representation is graph-derived and contains no independent observations unavailable from the original graph. It does not decide whether the candidate-specific rank-pair encoding is a useful inductive bias relative to the tested simpler graph controls.
