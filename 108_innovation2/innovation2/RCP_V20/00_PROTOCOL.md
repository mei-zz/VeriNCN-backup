# V20 — RCP STRUCTURAL VALIDATION
# Relation Concentration Pyramid for CHRI
#
# GOAL:
# Test whether the distribution/concentration profile of cross-hyperedge
# relation evidence adds predictive value beyond canonical RAW CHRI pooling.
#
# THIS IS A STRUCTURAL HYPOTHESIS TEST.
# NOT A HYPERPARAMETER SEARCH.
# NOT A TEST-SET EXPERIMENT.
# NOT A NOVELTY CLAIM YET.

STATUS: READY_TO_EXECUTE

==================================================
0. WORKSPACE GUARD
==================================================

Confirm workspace:

    DCDLP-main

If workspace name differs:

    STOP immediately.

Use only the existing DCDLP-main project/server workflow.

Read relevant artifacts:

    result/innovation2/CHRI_V18/
    result/innovation2/CHRI_V18_1/
    result/innovation2/CHRI_V18_1R/
    result/innovation2/CHRI_V18_1C/
    result/innovation2/CHRI_V18_1S/
    result/innovation2/FCI_V19/

Confirm historical states:

V18.1C:
    CANONICAL_SIGNAL_PRESENT

V18.1S:
    CHRI_PHENOMENON_CONFIRMED_METHOD_NOT_IMPROVED

V19:
    FCI_REJECTED_NO_GAIN

Confirm canonical protocol:

    CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1

Confirm deterministic grouped aggregation uses the verified
torch.segment_reduce path.

Innovation 1:

    R-HSPE = FINAL_FROZEN

Do not modify Innovation 1.

Do not overwrite any historical experiment directory.

Create:

    result/innovation2/RCP_V20/

==================================================
1. SCIENTIFIC QUESTION
==================================================

Known empirical facts:

1.
RAW CHRI > Z on Cora and PubMed under the deterministic canonical protocol.

2.
Residualization / zero-init / gating did not improve RAW.

3.
Endpoint-factor contrast FCI did not generalize across datasets.

Therefore the next hypothesis is:

The useful information in the cross-hyperedge relation field may not
primarily depend on endpoint factor identity.

Instead, link-predictive value may depend on HOW relation evidence is
distributed across the whole relation set:

    isolated strong peak
    vs
    small cluster of strong relations
    vs
    broad persistent moderate evidence.

Canonical RAW mean/max pooling cannot fully distinguish these cases.

The experiment asks:

    Does a multi-scale relation concentration profile provide useful
    predictive information beyond canonical RAW CHRI?

==================================================
2. FREEZE RAW CHRI
==================================================

For candidate link (u,v):

    E_u = incident hyperedges of u
    E_v = incident hyperedges of v

Use the exact same:

    target masking
    incident-hyperedge construction
    hyperedge encoder
    relation encoder
    candidate population
    negatives
    NCNC backbone
    Z representation

as CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1.

For:

    e_i in E_u
    f_j in E_v

compute exact canonical relation tokens:

    r_ij = phi(h_ei, h_fj)

Flatten them as:

    R = {r_t}_{t=1..N}

where:

    N = |E_u| * |E_v|

Canonical RAW representation remains unchanged:

    R_RAW = [mean(r_t), max(r_t)]

Do not change RAW branch.

==================================================
3. RCP CORE DEFINITION
==================================================

RCP = Relation Concentration Pyramid.

For each relation token r_t, compute an evidence score:

    a_t = w^T r_t + b

Use ONE shared linear scorer only.

No attention.
No candidate-conditioned query.
No MLP scorer.
No temperature parameter.
No learned thresholds.

Sort relation tokens for each candidate by descending score:

    a_(1) >= a_(2) >= ... >= a_(N)

with corresponding relation tokens:

    r_(1), r_(2), ..., r_(N)

Use fixed retention ratios:

    Q = {0.10, 0.25, 0.50, 1.00}

For each q in Q:

    k_q = max(1, ceil(q * N))

Define:

    T_q
        = mean_{t=1..k_q} r_(t)

Thus:

    T_10
    T_25
    T_50
    T_100

where:

    T_100 = full mean relation representation.

Define adjacent-scale contrast representations:

    D_10_25 = T_10 - T_25

    D_25_50 = T_25 - T_50

    D_50_100 = T_50 - T_100

Define concentration features:

    R_RCP =
        concat(
            T_10,
            T_25,
            T_50,
            D_10_25,
            D_25_50,
            D_50_100
        )

Do not include T_100 separately because RAW already contains full mean.

Final predictor receives:

    Z
    R_RAW
    R_RCP

Use the simplest extension of the canonical RAW decoder.

==================================================
4. IMPORTANT SORTING / GRADIENT POLICY
==================================================

The rank ordering induced by:

    a_t

may be non-differentiable through the sorting indices.

That is acceptable for this experiment.

Gradients should still flow through:

    selected r_t
    scorer outputs where supported by the implementation

but do NOT introduce softsort / neural sort / Sinkhorn / Gumbel tricks.

Keep this as a simple hard ranking mechanism.

Document exactly how gradients behave through the chosen PyTorch sorting path.

==================================================
5. SMALL N EDGE CASE
==================================================

If:

    N = 0

use zero relation features consistently with canonical CHRI behavior.

If:

    N >= 1

all scales are valid because:

    k_q = max(1, ceil(q*N))

Multiple scales may select the same number of tokens for small N.

Do NOT fabricate extra tokens.

Record how often candidate-specific scale sizes collapse:

For each dataset report fractions where:

    k_10 = k_25
    k_25 = k_50
    k_50 = k_100

and number of distinct k values per candidate.

Save:

    01_SCALE_VALIDITY.json

==================================================
6. PRIMARY VARIANTS
==================================================

Run exactly these variants.

--------------------------------
A0 — Z
--------------------------------

Canonical non-relation control.

--------------------------------
A1 — RAW
--------------------------------

Canonical validated RAW CHRI.

--------------------------------
A2 — RCP
--------------------------------

RAW + full learned-score concentration pyramid.

This is the main candidate.

--------------------------------
A3 — RCP-RANDOM
--------------------------------

Capacity / ordering control.

Use the exact same:

    scales
    dimensions
    decoder
    parameters
    pooling

but rank relation tokens using a deterministic random permutation
derived from:

    dataset
    candidate id
    seed

Do not alter token values.

Do not alter token count.

Do not alter Z.

Do not alter RAW branch.

Purpose:

Test whether performance gain comes from meaningful evidence
concentration rather than simply extra multi-scale pooling capacity.

--------------------------------
A4 — RCP-SINGLE
--------------------------------

Single-scale control.

Use only:

    T_25

in addition to RAW.

Match decoder treatment as fairly as possible.

Purpose:

Test whether a pyramid is needed,
or one extra top-fraction pooling is sufficient.

--------------------------------
A5 — RCP-ABS
--------------------------------

Parameter-free ranking control.

Rank relation tokens by:

    a_t = ||r_t||_2

Use exactly the same:

    Q = {0.10, 0.25, 0.50, 1.00}
    T_q
    D scale differences
    decoder shape

as RCP.

The only change is:

    learned linear ranking
    vs
    relation norm ranking.

Purpose:

Test whether learning a relation-evidence ranking matters.

==================================================
7. OPTIONAL MEAN/MAX CAPACITY CONTROL
==================================================

If implementation is cheap, add:

A6 — RAW-WIDE

Keep RAW mean/max relation representation,
but add a parameter-matched MLP branch so the total parameter count
approximates RCP.

Do NOT construct ranked scales.

Purpose:

Rule out "RCP only wins because decoder is wider."

If a fair parameter match is awkward, mark:

    NOT_RUN

Do not invent an invalid control.

==================================================
8. DETERMINISM PRECHECK
==================================================

Before full Phase A:

Dataset:

    PubMed

Seed:

    0

Variants:

    RCP
    RCP-RANDOM
    RCP-ABS

Run each twice independently.

Require exact:

    final checkpoint hash
    final validation score-vector hash
    training trajectory hash

Also require unchanged:

    cached feature hashes
    candidate ordering
    negatives
    training permutation

If any duplicate differs:

    FINAL_STATUS = DETERMINISTIC_PROTOCOL_FAILURE
    STOP.

==================================================
9. PHASE A
==================================================

Datasets:

    Cora
    PubMed

Seeds:

    0,1,2

Epochs:

    5

Validation only.

Run:

    Z
    RAW
    RCP
    RCP-RANDOM
    RCP-SINGLE
    RCP-ABS

and RAW-WIDE if implemented.

Do not run:

    Citeseer
    test
    Phase B
    Innovation-1 combination

yet.

==================================================
10. METRICS
==================================================

Record:

    CE
    MRR
    Hits@10
    Hits@20
    AUC

Primary comparisons:

RCP vs RAW

    DeltaCE
    DeltaMRR
    seed wins

RCP vs RCP-RANDOM

    DeltaCE
    DeltaMRR
    seed wins

RCP vs RCP-SINGLE

    DeltaCE
    DeltaMRR
    seed wins

RCP vs RCP-ABS

    DeltaCE
    DeltaMRR
    seed wins

Secondary:

RCP vs Z

RCP vs RAW-WIDE if available.

Definition:

    DeltaCE(A,B) = CE(B) - CE(A)

Positive DeltaCE means A is better.

==================================================
11. PRIMARY GATE
==================================================

RCP is considered structurally promising only if ALL are true.

Cora:

    mean DeltaCE(RCP, RAW) > 0
    AND >= 2/3 CE wins vs RAW

PubMed:

    mean DeltaCE(RCP, RAW) > 0
    AND >= 2/3 CE wins vs RAW

Ordering control:

    mean DeltaCE(RCP, RCP-RANDOM) > 0

on BOTH datasets.

Multi-scale control:

    mean DeltaCE(RCP, RCP-SINGLE) > 0

on BOTH datasets.

Also:

    mean DeltaCE(RCP, Z) > 0

on BOTH datasets.

If RAW-WIDE is run:

    mean DeltaCE(RCP, RAW-WIDE) > 0

should hold on at least one dataset and must not be clearly negative
on the other.

==================================================
12. RANKING-SPECIFIC CHECK
==================================================

Because RAW CHRI previously showed CE/MRR tension on Cora,
explicitly evaluate:

Cora:

    DeltaMRR(RCP, RAW)
    DeltaMRR(RCP, RCP-RANDOM)
    DeltaMRR(RCP, RCP-SINGLE)

PubMed:

    same

Classify per dataset:

RANKING_IMPROVED:
    mean DeltaMRR(RCP, RAW) > 0

RANKING_NEUTRAL:
    approximately zero without systematic degradation

RANKING_DEGRADED:
    mean DeltaMRR(RCP, RAW) < 0

Do NOT add ranking loss in this experiment.

==================================================
13. CONCENTRATION DIAGNOSTICS
==================================================

For each candidate record diagnostic quantities.

Relation-score distribution:

    mean(a_t)
    std(a_t)
    max(a_t)
    min(a_t)

Top concentration:

    top10 score mean
    top25 score mean
    top50 score mean
    full score mean

Scale separation:

    ||T_10 - T_25||
    ||T_25 - T_50||
    ||T_50 - T_100||

Representation norms:

    ||T_10||
    ||T_25||
    ||T_50||
    ||T_100||

Also compute scalar concentration descriptors for diagnostics only:

    max(a) - mean(a)

    mean(top10) - mean(all)

    mean(top25) - mean(all)

    score coefficient of variation where numerically valid

Do NOT feed these scalar diagnostic values into the model.

==================================================
14. LEARNED RANKING DIAGNOSTIC
==================================================

Compare RCP learned ranking with RCP-ABS norm ranking.

For each candidate calculate:

    Spearman correlation between learned score order and ||r_t||

    top-10% overlap
    top-25% overlap

Aggregate per dataset.

Purpose:

Determine whether learned ranking is discovering something beyond
simply selecting high-norm relation tokens.

==================================================
15. RANDOM ORDER CONTROL CHECK
==================================================

Verify RCP-RANDOM exactly preserves:

    relation-token multiset
    N
    scale sizes
    feature dimensions
    decoder architecture

Only ordering differs.

For every candidate verify:

    sorted multiset of token hashes
    ==
    random-order multiset of token hashes

Save:

    07_RANDOM_CONTROL_AUDIT.json

==================================================
16. PYRAMID NECESSITY CHECK
==================================================

RCP-SINGLE uses only T_25.

If:

    RCP ~= RCP-SINGLE

then classify:

    MULTISCALE_NOT_SUPPORTED

even if both beat RAW.

If:

    RCP > RCP-SINGLE

consistently across datasets,
then multi-scale concentration receives empirical support.

==================================================
17. NO RESCUE TUNING
==================================================

If RCP fails:

DO NOT:

    alter Q
    add more scales
    sweep top-k ratios
    add attention
    add soft sorting
    add ranking loss
    increase epochs
    change scorer depth
    tune hidden dimension
    change learning rate

The correct outcome is rejection.

==================================================
18. FINAL INTERPRETATION STATES
==================================================

Allowed states:

A.
RCP_IMPLEMENTATION_ERROR

B.
DETERMINISTIC_PROTOCOL_FAILURE

C.
RCP_REJECTED_NO_GAIN

Meaning:

    RCP does not consistently beat RAW.

D.
RCP_REJECTED_CAPACITY_OR_ORDERING

Meaning:

    RCP may beat RAW,
    but RANDOM / RAW-WIDE matches it.

E.
RCP_REJECTED_MULTISCALE

Meaning:

    concentration ranking may help,
    but pyramid is not better than SINGLE.

F.
RCP_PROMISING_CONCENTRATION_SIGNAL

Meaning ALL primary gates pass:

    RCP > RAW
    RCP > RANDOM
    RCP > SINGLE

on both Cora and PubMed.

G.
RCP_PROMISING_WITH_RANKING_GAIN

Same as F plus:

    Cora mean DeltaMRR(RCP,RAW) > 0
    PubMed mean DeltaMRR(RCP,RAW) >= 0

This is the strongest desired outcome.

==================================================
19. IMPORTANT CLAIM BOUNDARY
==================================================

Even if RCP passes:

DO NOT claim:

    novel top-k pooling
    novel ranking mechanism
    first multi-scale relation pooling
    first concentration pyramid

At this stage the only supported empirical statement may be:

    multi-scale concentration profiles of candidate-specific
    cross-hyperedge relation evidence provide predictive value
    beyond canonical flat RAW pooling and matched controls.

Novelty audit comes AFTER empirical success.

==================================================
20. TEST SEAL
==================================================

Strictly do not access:

    Cora test
    PubMed test
    Citeseer test

If any test split is accessed:

    FINAL_STATUS = TEST_SEAL_VIOLATION
    STOP.

==================================================
21. REQUIRED ARTIFACTS
==================================================

Create:

result/innovation2/RCP_V20/

At minimum:

00_PROTOCOL.md
01_SCALE_VALIDITY.json
02_DETERMINISM_PRECHECK.json
03_PHASE_A_RESULTS.json
04_PAIRED_CONTRASTS.json
05_RANKING_ANALYSIS.md
06_CONCENTRATION_DIAGNOSTICS.json
07_RANDOM_CONTROL_AUDIT.json
08_LEARNED_VS_ABS_RANKING.json
09_PYRAMID_NECESSITY.md
10_DECISION.md
SOURCE_HASHES.json
RUN_MANIFEST.json
RUN_STATUS.json
FINAL_REPORT.md

Keep raw per-seed checkpoints and score arrays sufficient for review.

==================================================
22. FINAL REPORT MUST ANSWER
==================================================

1.
Did deterministic duplicates pass exactly?

2.
How often do pyramid scale sizes collapse for small N?

3.
Cora:
    RCP vs RAW DeltaCE / wins / DeltaMRR
    RCP vs RANDOM DeltaCE / wins / DeltaMRR
    RCP vs SINGLE DeltaCE / wins / DeltaMRR
    RCP vs ABS DeltaCE / wins / DeltaMRR

4.
PubMed:
    same metrics

5.
Does RCP beat Z?

6.
If RAW-WIDE is run:
    does RCP beat the parameter-matched wider RAW decoder?

7.
Does learned scoring differ materially from norm ranking?

8.
Does true evidence ordering beat random ordering?

9.
Is the full pyramid better than a single top-25% pool?

10.
Does Cora ranking improve?

11.
Is the effect consistent across Cora and PubMed?

12.
Should RCP receive:
    REJECT
    or
    PROMISING CONCENTRATION SIGNAL?

==================================================
23. HISTORICAL INTEGRITY
==================================================

Do not modify:

    CHRI_V18
    CHRI_V18_1
    CHRI_V18_1R
    CHRI_V18_1C
    CHRI_V18_1S
    FCI_V19

Do not modify R-HSPE.

V18.1C remains the canonical RAW CHRI evidence.

V20 is a new structural-candidate experiment.

==================================================
24. FINAL C2C HANDOFF
==================================================

STATUS: EXECUTED

TASK:
RCP_V20_STRUCTURAL_VALIDATION

WORKSPACE:
DCDLP-main

CANONICAL_PROTOCOL:
CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1

DETERMINISM:
PASS / FAIL

SCALE_VALIDITY:
Cora ...
PubMed ...

CORA_RCP_VS_RAW:
DeltaCE ...
CE_wins ...
DeltaMRR ...

CORA_RCP_VS_RANDOM:
DeltaCE ...
CE_wins ...
DeltaMRR ...

CORA_RCP_VS_SINGLE:
DeltaCE ...
CE_wins ...
DeltaMRR ...

CORA_RCP_VS_ABS:
DeltaCE ...
CE_wins ...
DeltaMRR ...

PUBMED_RCP_VS_RAW:
DeltaCE ...
CE_wins ...
DeltaMRR ...

PUBMED_RCP_VS_RANDOM:
DeltaCE ...
CE_wins ...
DeltaMRR ...

PUBMED_RCP_VS_SINGLE:
DeltaCE ...
CE_wins ...
DeltaMRR ...

PUBMED_RCP_VS_ABS:
DeltaCE ...
CE_wins ...
DeltaMRR ...

LEARNED_VS_ABS:
...

MULTISCALE_NECESSITY:
SUPPORTED / NOT_SUPPORTED

RANKING_STATUS:
Cora ...
PubMed ...

TEST_OPENED:
NO

INNOVATION_1_MODIFIED:
NO

HISTORICAL_CHRI_MODIFIED:
NO

FINAL_STATUS:
RCP_IMPLEMENTATION_ERROR
/
DETERMINISTIC_PROTOCOL_FAILURE
/
RCP_REJECTED_NO_GAIN
/
RCP_REJECTED_CAPACITY_OR_ORDERING
/
RCP_REJECTED_MULTISCALE
/
RCP_PROMISING_CONCENTRATION_SIGNAL
/
RCP_PROMISING_WITH_RANKING_GAIN
/
TEST_SEAL_VIOLATION

PRIMARY_ARTIFACT:
result/innovation2/RCP_V20/FINAL_REPORT.md

NEXT_EXPECTED_STEP:

If RCP_PROMISING_CONCENTRATION_SIGNAL
or RCP_PROMISING_WITH_RANKING_GAIN:

    STOP.
    Do not open test.
    Do not extend the architecture.
    Hand results back for targeted novelty audit of:

        "multi-scale concentration profiling of
         candidate-specific cross-incident-hyperedge
         relation evidence for link prediction"

If any RCP_REJECTED_*:

    STOP.
    Do not rescue-tune RCP.
    Return the negative result and diagnostics.

    The next search space should no longer modify
    pooling over the existing r_ij field.

    Instead, redesign how r_ij itself is constructed.

Stop after handoff.