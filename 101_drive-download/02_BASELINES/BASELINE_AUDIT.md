# Baseline audit

| Method | Source/version | Protocol | Status |
|---|---|---|---|
| CN | Exact common-neighbor count from the training adjacency | Same fixed validation/test candidates; zero parameters | RUN |
| Adamic-Adar | Sum 1/log(degree(z)) over common neighbors in the training graph | Same fixed candidates; zero parameters | RUN |
| Resource Allocation | Sum 1/degree(z) over common neighbors in the training graph | Same fixed candidates; zero parameters | RUN |
| NCN | Vendored NeuralCommonNeighbor source snapshot 11d597013750da17ce7468e344bec756a7af39a4 | Frozen V17.4 host-generalization protocol | RUN |
| NCNC | Same vendored upstream adapter, frozen NCFG | Main M0 | RUN |
| SEAL | No compatible frozen adapter/checkpoint verified | Would require a separate reproduction and tuning | NOT_COMPARABLE |
| BUDDY | No compatible frozen adapter/checkpoint verified | Would require a separate reproduction and tuning | NOT_COMPARABLE |
| Neo-GNN | No compatible frozen adapter/checkpoint verified | Would require a separate reproduction and tuning | NOT_COMPARABLE |
| LPFormer | No compatible adapter/config in locked stack verified | Would require a separate reproduction and tuning | NOT_COMPARABLE |

No complex external model is reimplemented from memory. Classical baselines access only the training graph and fixed candidates. Record exact source/version, split, features, parameters, training budget and checkpoint rule in the result ledger.
