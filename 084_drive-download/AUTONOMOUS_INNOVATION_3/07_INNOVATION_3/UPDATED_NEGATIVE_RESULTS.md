# Updated Negative Results — V35A SCLR

Date: 2026-10-10. Workspace: DCDLP-main. Closeout only; no training.

**Idea family:** Structure-conditioned listwise ranking (SCLR, V35A).  
**Decision:** PERFORMANCE=EXPLORATORY; STRUCTURE_MECHANISM=UNRESOLVED; THIRD_INNOVATION=NOT_ESTABLISHED.

**Evidence:** 168 completed five-epoch validation runs (63 discovery, 105 confirmation), all marked test=false. M3 arms A0–A5 were parameter matched; A6 used a smaller M1 host. Four early Cora discovery records A0–A3 seed 0 used a prior runner hash; the resume audit verified candidate/negative and output hashes, and documented a later A4 derangement-index conversion. No canonical per-run config hash exists; available source/protocol/data/init/parameter/checkpoint/score provenance was audited.

PubMed confirmation A3 mean MRR was 0.822782, with paired mean differences +0.009168 vs A1, +0.005316 vs A2, +0.004106 vs A4, and +0.007813 vs A5. But A3 beat shuffled A4 on only 2/5 seeds; one seed supplied 90.9% of the positive A3−A4 margin, and removing it yields −0.000944. Cora and CiteSeer confirmation did not reproduce a positive pattern over the generic and structural controls. A3/A5 weights were strongly correlated (Pearson 0.830–0.868; Spearman 0.890–0.910).

Post-hoc matching against known positives in source-train arrays found 56 collisions among 294,608 training-negative draws (0.019008% overall); evaluation negatives had no known-positive overlap. This identifies only collisions against supplied labels, not unknown real links. It was not used for model training or selection and does not explain the result.

Discovery and confirmation candidates are disjoint subsets of the same source-train population and share the inner-train graph. PubMed was selected by discovery; five optimizer seeds are not independent graph splits. Treat confirmation as an inspected candidate holdout, not fresh blind replication.

**Action:** preserve all records; close SCLR as not promoted. Do not rename generic N-pair/listwise loss as a new innovation. No rescue training. No raw historical test artifacts were opened or reevaluated. I1/I2 remain frozen.

This entry is appended to the canonical negative-results ledger at ../02_IDEAS/NEGATIVE_RESULTS.md. Current research state records the closeout and a proposed pivot to fresh-split DSR routing validation.
