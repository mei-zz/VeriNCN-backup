# Finite submission revision plan

No manuscript edit or experiment was executed in this audit. The following is the next reviewable, bounded revision.

## MUST_FIX_BEFORE_SUBMISSION

| Issue | Location | Evidence | Action | New compute? | Existing evidence sufficient? |
|---|---|---|---|---|---|
| P0: invalid D7 constant-context control | manuscript.md Section 6.3; Table 5; Figure 5; related V3 evidence map | Wrapper dispatch records CURRENT_VARIANT=B10, checks only literal D7; 30/30 B6/B10 validation arrays, traces, metrics, and model tensors are identical. | Do not retain D7 as a constant-context result. Mark historical arm invalid or omit its plotted/table interpretation. Preserve source CSV unchanged. Any replacement is a separately approved experiment, never a silent edit. Scientific owner review is required before retaining a claim based on it. | Not to withdraw the invalid control. Replacement would require new training and explicit review. | Yes, for the correction and claim withdrawal. |
| Bound claims to dataset-specific evidence | Abstract; Sections 6.1, 6.4, Discussion, Conclusion | M1–M3 are negative on CiteSeer vs M0; M2−M0 is Holm-significant negative. | Keep adverse CiteSeer transfer prominent; limit gains to Cora/PubMed under the fixed protocol; avoid universal or robust-transfer phrasing. | No | Yes |
| Bound R-HSPE mechanism and DSR routing claims | Sections 4, 6.3, Discussion | R1/R7 do not establish rank necessity; R2/R5 duplicate; M3−M2 fails Holm; D8 is close; D7 invalid. | Separate architecture definition/performance from mechanism. Label reused validation as exploratory; count R2/R5 once; state I2 routing as unresolved. | No | Yes |
| Keep locked statistical wording | Abstract/results/Table 3 | Full independent recomputation passes; PubMed M3−M2 adjusted p=.058594. | Retain suggestive/not Holm-significant wording and complete the negative CiteSeer discussion. Do not promote secondary metrics as confirmatory. | No | Yes |

## SHOULD_FIX

| Issue | Location | Action | New compute? |
|---|---|---|---|
| Prior-art distinction | Related Work 2.2–2.3 and Discussion | Explicitly cite hypergraph pair-link prediction and Link-MoE. Describe I1 as implementation-specific; do not claim a novel general DSR routing principle or priority. The literature audit here is focused, so broaden it for a selected venue. | Literature review only |
| External comparability | Table 2, Abstract/Introduction positioning | State that NCNC is the matched test comparator; NCN and CN/AA/RA are validation anchors; SEAL/BUDDY/Neo-GNN/LPFormer lack compatible results. Avoid SOTA claims. | No for bounded claims; new baselines only if desired for broad comparisons |
| Capacity and efficiency wording | Sections 4.3, 5.4, Table 5 and Table 7 | Preserve distinction between declared parameter count and active capacity. Keep unmeasured pre-processing/test-inference costs as NR; avoid complete deployment-efficiency claims. | No |
| Validation selection bias | Section 5.3 and all ablation captions | Ensure every reused validation diagnostic is labeled exploratory and never pooled with test or historical populations. | No |

## OPTIONAL

- Improve Figure 7 label spacing (P2); source data need not change.
- After a venue is selected, apply its page limit, template, citation style, and author metadata.
- Add compatible external baselines only under a separate preregistered protocol if the target venue expects comparative leaderboard claims.

## Exit criteria

Submission can proceed to venue formatting after P0 D7 evidence is withdrawn from scientific interpretation, the manuscript claim boundaries are updated, and the manuscript source/result tables stay traceable. A corrected D7 retraining is not required to make a narrower paper that omits the invalid control.
