# Targeted prior-art review — exploratory module, not a priority claim

Search/check date2026-10-17. Relevant primary papers inspected:

1. [Neo-GNNs: Neighborhood Overlap-aware Graph Neural Networks for Link Prediction](https://arxiv.org/abs/2206.04216), NeurIPS2021. Combines structural overlap-aware and feature-based graph encodings. Broad structure+attribute fusion is established; this candidate does not claim that principle.
2. [Link Prediction on Heterophilic Graphs via Disentangled Representation Learning](https://arxiv.org/abs/2208.01820), DisenLink. Heterophily-aware link prediction and disentangled representations are established. This candidate does not learn factor-specific representations or claim to solve heterophily generally.
3. [On the Impact of Feature Heterophily on Link Prediction with Graph Neural Networks](https://arxiv.org/abs/2409.17475). Feature dissimilarity and feature processing in LP are already investigated. This is particularly close motivation, not evidence of this exact residual module's originality.
4. [Heterogeneous network link prediction based on network schema and cross-neighborhood attention](https://link.springer.com/article/10.1016/j.jksuci.2024.102154),2024. Cross-neighborhood attention for heterogeneous-network LP is established. The present candidate uses no heterogeneous schema, learned neighbor attention or schema projection; it is a deterministic, target-deleted cross-minus-self scalar on a homogeneous graph.
5. [Neural Common Neighbor with Completion for Link Prediction](https://arxiv.org/abs/2302.00890), ICLR2024. The existing host already encodes neighborhood evidence and node attributes. No global expressivity separation from NCNC is claimed.

## Concrete claimed implementation distinction to test

An explicitly target-deleted, endpoint-symmetric cross-versus-self context residual, combined with endpoint cosine through the same33parameter head on frozen R-HSPE/NCNC. The CROSS control tests whether subtracting local self-affinity contributes anything beyond raw cross matching; MEAN tests a simpler context-similarity alternative. This is a modest inductive-bias/module proposal. The elements(normalization, neighborhood means, bilinear comparisons, residual heads) are standard.

The identity r=-(x_u-x_v)^T(m_u-m_v)/2 is a mixed endpoint/context difference product. It makes the operator explainable but also creates overlap risk with feature smoothness, bilinear graph filters and general neighborhood-compatibility models. A targeted search did not locate an exact complete module with this particular centering and host integration. That observation does not establish absence, legal novelty or priority. Broad prior-art risk is MODERATE/HIGH; exact full-module duplication is NOT_IDENTIFIED_IN_TARGETED_REVIEW, not proved absent.

Under the user's revised standard, this is adequate to justify a bounded exploratory efficacy test. Positive predictive results may justify retaining the module for subsequent paper consideration, with closest work cited. They cannot support a claim to invent homophily correction, cross-neighborhood matching or GNN feature fusion. All adverse controls must remain visible.
