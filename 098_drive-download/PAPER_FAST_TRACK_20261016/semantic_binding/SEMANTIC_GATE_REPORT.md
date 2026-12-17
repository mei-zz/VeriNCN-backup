# Fixed semantic-binding feasibility screen

2026-10-16. New training-derived 80/10/10 partitions prepared by the parent runner;
only the four-key discovery archive was read. Historical validation/test and sealed
confirmation were not read. Frozen Innovation 1/2 files were not modified.

The locked semantic feature is q_w=cos(x_u,x_w)cos(x_v,x_w). Supports come from
the individually target-masked raw-star representation. The permutation moves q
only among supports with equal token multiplicity, preserving the unweighted and
token-weighted q marginals and maintaining one q per support. All candidates are
canonicalized for endpoint invariance. A graph-realizable counterexample with
actual attributes passed locally; target masking agrees with physical edge removal.

The predeclared feasibility threshold was at least 5% changed joint-moment
candidates in BOTH train and discovery validation. This is a feasibility threshold,
not a statistical significance or effect-size threshold. Validation populations
include all candidate identities from the discovery archive, without truth labels
used for construction, permutation, or threshold design. Uniform fixed-seed samples
were capped at 10,000 candidates per population; Cora and CiteSeer populations
below that cap were fully checked. No thresholds were loosened after results.

| Dataset | Train joint-moment change | Discovery joint-moment change | Discovery q changed | Decision |
|---|---:|---:|---:|---|
| Cora | 30.2507% | 2.6187% | 3.8748% | STOP_CONTROL_POWER_TOO_WEAK |
| PubMed | 52.5700% | 4.0600% | 4.3600% | STOP_CONTROL_POWER_TOO_WEAK |
| CiteSeer | 26.9057% | 1.5758% | 2.1544% | STOP_CONTROL_POWER_TOO_WEAK |

Accordingly JOINT, MARGINAL, ATTR_SUPPORT, and BIND_SHUFFLE neural models are
NOT_RUN. This rejects promotion under the declared screen, not the mathematical
existence of size–semantic binding information. Low all-candidate coverage can
coexist with stronger coverage among supported candidates; reporting only the
supported subgroup would silently change the gate. No formula rescue is attempted.

Independent reference H=NCNC+R-HSPE+ordinary endpoint COS remains planned to
measure known attribute utility alongside M0/M1/M3 and the external baseline.
H carries no novelty claim and is not evidence that the failed binding mechanism
works. Its 33-parameter historical COS adapter is standardized on actual new
training occurrences only, with no discovery-label fitting.

Authoritative raw records: `runtime/{cora,pubmed,citeseer}/PRECHECK.json` and
`sample_diagnostics.npz` on the server. The precheck is resumable by dataset;
it does not launch training. The shared supervisor controls reference training.
