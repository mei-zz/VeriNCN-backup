# V27 feature leakage audit

Only train incidence and candidate identities enter the structural kernel. train-edge membership detection determines target masking identically for all positive/negative candidates; labels are never passed. Validation candidate identities define queries only; no validation edges enter membership. Endpoint-exclusive hyperedges remove direct common-membership witnesses from HDP. Ordinary intermediate nodes may be reused across paths; hyperedge IDs may not.

The graph control is the2-section of the same fully masked training-star hypergraph, not the raw training adjacency or the frozen NCNC minibatch message graph. Endpoints themselves are excluded from common-support counts. Hyperedge center IDs and sorted members remain canonical. Residual features use the fixed requested2D formulas, with no learned/data/validation normalization.

Shuffle seeds SHA256(dataset,split,seed,sorted candidate key), independent of labels. Binary double-edge swaps preserve individual row and column sums, hence S/M exactly; all invariants asserted for every candidate. Different support grouping only. Structurally unshufflable cases are exhaustively detected and reported, not interpreted as a powerful control. No train-feature matching/extraction is repeated per epoch.

Historical source/results/cache hashes frozen. Independent PubMedseed0 feature preprocessing performed twice for the duplicate gate. Test sealed; no K3, max-flow, path-GNN or rescue.
