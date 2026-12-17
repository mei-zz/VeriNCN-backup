# V34A frozen structural features

All descriptors are generated from the same inner-training graph. An inner-training positive target is removed before feature construction. Discovery and confirmation positives are absent from that graph. The graph is undirected, simple and loop-free.

## C1/C6/C8 R-HSPE inputs

For each candidate and each distinct shared support w, source centers are all retained raw-star identities containing (u,w) or (v,w). For each ordered endpoint-role center pair (e,f), effective sizes are |e| and |f| after candidate masking. Fit the active-star size ECDF on inner-training stars only; map sizes to right-continuous ranks a,b. Each repeated token is `[a+b, |a-b|, a*b, 0, 0, 0]`. Preserve duplicate tokens and their order. C1 uses frozen `Linear(6,8)+ReLU`, mean/max pooling, `log1p(T)`, `log1p(S)`, and zero-initialized `Linear(18,1)`. C6 independently rebuilds the same tokens from graph neighborhoods and center degrees. C8 sets every rank coordinate to zero while retaining the token multiset size, support count and frozen 75-parameter slot.

## Weighted projection

For distinct x,w, `m(x,w)=2A[x,w]+(A^2)[x,w]` in the candidate-masked graph. Let W be the distinct supports other than u,v where both multiplicities are nonzero. `S=|W|`; `T=Σ_w m(u,w)m(v,w)`. C4 is `[log1p(S), log1p(T), log1p(max_w m(u,w)m(v,w)), Σ_w log1p(m(u,w))log1p(m(v,w)), HRA, log1p(Σ_w(m(u,w)+m(v,w)))]`; HRA is the exact frozen source projection statistic.

## C3 classical graph features

`[log1p(min_degree+max_degree), log1p(min_degree*max_degree), log1p(CN), AA, RA, log1p(P3)]`. AA and RA sum `1/log(max(2,d_w))` and `1/max(1,d_w)` over common neighbors. P3 counts simple paths `u-a-b-v` with four distinct vertices in the candidate-masked graph.

## C5 degree-aware profile

`[log1p(min_degree), log1p(max_degree), log1p(CN), log1p(mean d_w), log1p(max d_w), log1p(mean d_w²)]`, where w ranges over common neighbors and empty-set summaries are zero.

## C2/C7 counts

The two count descriptors are `log1p(T)` and `log1p(S)`. Standardize them using only the fixed inner-training candidate population to obtain `(z_T,z_S)`. C2 uses the fixed six-term count-only basis `[z_T,z_S,z_T²,z_S²,z_T z_S,|z_T-z_S|]`, standardized again with inner-training-only statistics, through the same active `Linear(6,8)+ReLU` and zero-initialized `Linear(18,1)` topology as the graph controls. Its output summary duplicates the 8-dimensional hidden vector and appends the two normalized raw counts. Every C2 input is a deterministic function of the two counts; no rank-pair descriptor is used. C7 uses the larger active nonlinear `2→16→8→18→1` count-only adapter (203 parameters).

All definitions, dimensions and transformations were frozen before model fitting. The pretraining amendment is documented in `00_PROTOCOL/PROTOCOL_AMENDMENT_PRETRAINING.md`.
