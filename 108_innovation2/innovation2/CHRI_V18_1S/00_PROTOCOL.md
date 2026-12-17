# V18.1S — CHRI DETERMINISTIC RESIDUALIZATION & STABILITY OPTIMIZATION
#
# PURPOSE:
# Convert the now-reproduced CHRI phenomenon into a stronger and more stable
# method by removing Z-predictable relation content and constraining harmful
# relation corrections.
#
# CANONICAL BASIS:
# CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1
#
# DO NOT use historical atomic scatter_mean results as the numerical baseline.
# DO NOT open test.
# DO NOT modify Innovation 1.

STATUS: READY_TO_EXECUTE

==================================================
0. WORKSPACE / HISTORY CHECK
==================================================

Confirm:

    workspace = DCDLP-main

If not:

    STOP.

Read:

    result/innovation2/CHRI_V18/
    result/innovation2/CHRI_V18_1/
    result/innovation2/CHRI_V18_1R/
    result/innovation2/CHRI_V18_1C/

Confirm:

V18:
    historical only

V18.1:
    historical reproduction mismatch

V18.1R:
    HISTORICAL_ROOT_CAUSE_IDENTIFIED

V18.1C:
    CANONICAL_SIGNAL_PRESENT

Canonical numerical protocol:

    CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1

Confirm:

    torch.segment_reduce path
    deterministic duplicate hashes
    fixed splits
    fixed candidates
    fixed negatives
    fixed NCNC backbone
    fixed Z
    fixed R_CAT
    fixed evaluator

Innovation 1:

    R-HSPE = FINAL_FROZEN

Do not modify it.

Create:

    result/innovation2/CHRI_V18_1S/

==================================================
1. REFERENCE SIGNAL
==================================================

The canonical RAW relation results from V18.1C are the baseline.

Known classification:

    Cora   = STRONG_SIGNAL
    PubMed = STRONG_SIGNAL

Primary phenomenon:

    RAW > Z on CE
    RAW > SHUFFLE on CE

on both datasets.

Important qualification:

    Cora RAW-vs-SHUFFLE mean DeltaMRR < 0

Therefore this phase asks:

    Can we isolate the relation-specific component
    that Z does not already explain,
    while reducing harmful ranking corrections?

==================================================
2. FROZEN COMPONENTS
==================================================

Freeze exactly:

    B
    P_u
    P_v
    C handling
    Z
    R_CAT encoder
    hyperedge encoder
    candidate construction
    target masking
    shuffle mapping procedure
    negative sampling
    NCNC checkpoint
    optimizer family
    base learning rate
    batch size
    evaluator
    deterministic reductions

No new hyperedge features.
No new motif statistics.
No new relation encoder.
No attention architecture search.
No R-HSPE changes.

==================================================
3. BASE DEFINITIONS
==================================================

Let:

    z = Z_uv

and:

    r = R_CAT(Eu, Ev)

where r is exactly the canonical V18.1C relation representation.

The purpose is NOT to make R stronger.

The purpose is to separate:

    relation information predictable from Z

from:

    relation information not predictable from Z.

==================================================
4. NUISANCE PREDICTOR
==================================================

Train a small nuisance predictor:

    m_psi(z) -> r

with:

    L_nuis =
        MSE(
            m_psi(z),
            stopgrad(r)
        )

The nuisance predictor:

    MUST NOT use labels
    MUST NOT read test data
    MUST NOT modify R_CAT
    MUST NOT feed gradients into r target

Record:

    nuisance MSE
    explained variance / R^2
    cosine similarity
    residual variance

Define:

    r_delta =
        r
        -
        stopgrad(m_psi(z))

Interpretation:

    component of the relation representation
    not predictable from the competing state Z.

==================================================
5. FIXED VARIANTS
==================================================

Only run these variants.

--------------------------------
V0 — Z ONLY
--------------------------------

    q0(y | z)

Canonical control.

--------------------------------
VRAW — RAW RELATION
--------------------------------

Same as V18.1C:

    q_raw(y | z, r)

This is the method that must be beaten
for a genuine method contribution.

--------------------------------
V1 — RESIDUALIZED CONCAT
--------------------------------

    q1(y | z, r_delta)

This isolates the effect of residualization only.

--------------------------------
V2 — ZERO-INIT ADDITIVE RELATION RESIDUAL
--------------------------------

Base predictor:

    s0 = q0_logit(z)

Relation correction:

    delta =
        g(r_delta)

Initialize final layer of g so that:

    delta = 0

at initialization.

Final:

    s = s0 + delta

This prevents the relation branch from damaging
the baseline at initialization.

--------------------------------
V3 — ZERO-INIT GATED RELATION RESIDUAL
--------------------------------

Use:

    delta =
        g(r_delta)

and:

    alpha =
        sigmoid(
            a([z, r_delta])
        )

Final:

    s =
        s0
        +
        alpha * delta

The correction head MUST still be zero-initialized,
so the initial predictor equals q0 exactly.

This is the main stabilization candidate.

==================================================
6. CONTROLS
==================================================

For selected residual variants construct:

NULL:
    identical architecture and parameter count
    but relation input replaced by zero/null

SHUFFLE:
    relation representation replaced by the same
    matched-shuffle relation procedure from V18.1C

Important:

do not weaken the shuffle control.

The same candidate, negatives, seed and training order
must be paired across:

    true
    shuffle
    null

==================================================
7. DETERMINISM PRECHECK
==================================================

Before full execution:

for each new variant V1/V2/V3:

run:

    PubMed seed0

twice independently.

Require exact:

    checkpoint hash
    validation score-vector hash

If any fails:

    DETERMINISTIC_PROTOCOL_FAILURE
    STOP.

Do not run efficacy study on a nondeterministic variant.

==================================================
8. PHASE A — 3-SEED METHOD SCREEN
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

    V0
    VRAW
    V1
    V2
    V3

For V3 additionally:

    V3-NULL
    V3-SHUFFLE

If V1/V2 outperform V3 strongly,
their null/shuffle controls may be run after selection,
but at minimum V3 controls are mandatory.

==================================================
9. METRICS
==================================================

Report:

    CE
    MRR
    Hits@10
    Hits@20
    AUC

For every variant compute paired:

vs Z:

    DeltaCE
    DeltaMRR

vs RAW:

    DeltaCE
    DeltaMRR

For controlled variants:

vs SHUFFLE
vs NULL

Positive DeltaCE means the first method is better.

==================================================
10. METHOD-SELECTION OBJECTIVE
==================================================

The target is NOT:

    best single-seed result.

The target is:

    improve over RAW
    while preserving the CHRI relation-specific signal.

Rank variants using:

1.
mean DeltaCE vs RAW across Cora + PubMed

2.
minimum per-dataset mean DeltaCE vs RAW

3.
CE seed wins vs RAW

4.
mean DeltaMRR vs RAW

5.
ranking behavior vs SHUFFLE

6.
parameter cost

A variant that beats Z but not RAW
is NOT a method improvement.

==================================================
11. PHASE A PASS CONDITIONS
==================================================

A variant may advance if:

Cora:

    mean DeltaCE(new vs RAW) >= 0
    AND
    >= 2/3 CE wins vs Z

PubMed:

    mean DeltaCE(new vs RAW) > 0
    AND
    >= 2/3 CE wins vs Z

Across both datasets:

    mean DeltaCE(new vs Z) > 0

and:

    mean DeltaMRR(new vs Z) >= 0

For relation specificity:

    true > shuffle
    in mean DeltaCE
    on both datasets.

Also require:

    true > null
    in mean DeltaCE
    on both datasets.

==================================================
12. CORA RANKING-SPECIFICITY CHECK
==================================================

Because canonical RAW had:

    Cora RAW-vs-SHUFFLE
    mean DeltaMRR < 0

explicitly report:

    RAW-vs-SHUFFLE DeltaMRR
    new-vs-SHUFFLE DeltaMRR

Classify:

RANKING_SPECIFICITY_RECOVERED:

    new-vs-SHUFFLE mean DeltaMRR >= 0

RANKING_TENSION_REDUCED:

    still < 0,
    but less negative than RAW

RANKING_TENSION_PERSISTS:

    no improvement or worse

This is descriptive,
not the primary CE gate.

==================================================
13. SELECT EXACTLY ONE VARIANT
==================================================

If multiple variants pass:

select one using:

1.
largest minimum dataset DeltaCE vs RAW

2.
more CE wins vs RAW

3.
larger mean DeltaCE vs RAW

4.
larger DeltaMRR vs RAW

5.
fewer added parameters

Do not select based on a single seed.

Call selected method:

    CHRI-STABLE-v1

working name only.

Do not freeze the paper name yet.

==================================================
14. IF NO VARIANT BEATS RAW
==================================================

If:

    RAW remains best
    or residualized variants only match RAW

then:

    CHRI_PHENOMENON_CONFIRMED
    METHOD_IMPROVEMENT_NOT_FOUND

This is still a useful outcome.

Do not continue tuning.

Do not search deeper architectures.

Stop.

==================================================
15. PHASE B — 5-SEED VALIDATION
==================================================

Only if one variant clearly passes Phase A.

Freeze its architecture.

Datasets:

    Cora
    PubMed

Seeds:

    0,1,2,3,4

Epochs:

    10

Validation only.

Run:

B0:
    Z

B1:
    RAW

B2:
    selected CHRI-STABLE-v1

B3:
    selected NULL

B4:
    selected SHUFFLE

No tuning.

==================================================
16. PHASE B GATES
==================================================

For both Cora and PubMed:

CHRI-STABLE-v1 vs Z:

    mean DeltaCE > 0
    median DeltaCE > 0
    >= 3/5 CE wins

Prefer:

    >= 4/5

Against RAW:

at least:

    mean DeltaCE >= 0

and on at least one dataset:

    mean DeltaCE > 0

with no substantial degradation on the other.

Also require:

    selected > SHUFFLE
    mean DeltaCE > 0

    selected > NULL
    mean DeltaCE > 0

MRR:

    mean DeltaMRR vs Z >= 0

If new method improves CE but consistently reduces MRR:

classify:

    CALIBRATION_ONLY_GAIN

Do not call method fully validated.

==================================================
17. INSTABILITY / CORRECTION ANALYSIS
==================================================

Compare RAW vs selected method:

    relation representation norm
    residual representation norm
    correction magnitude
    correction variance
    beneficial correction fraction
    harmful correction fraction
    correction sign
    gate distribution
    gate vs baseline confidence
    nuisance R^2

Key question:

Does residualization/gating improve performance by:

    removing Z-redundant relation content
    and suppressing harmful corrections?

Do not overclaim causality.

==================================================
18. NO CONDITIONAL-NULL REGULARIZATION YET
==================================================

Do NOT implement full CRIB conditional-null loss in this experiment.

This phase only tests:

    residualization
    zero-init
    gating

If CHRI-STABLE-v1 is supported,
the NEXT experiment will test:

    conditional-null regularization / CRIB

as a separate method contribution.

==================================================
19. NO I1 + I2 TEST YET
==================================================

Do not combine with R-HSPE yet.

First establish that:

    CHRI-STABLE-v1

beats or improves RAW CHRI.

Innovation 1 complementarity comes next.

==================================================
20. TEST SEAL
==================================================

Do not open:

    Cora test
    PubMed test
    Citeseer test

Validation only.

==================================================
21. REQUIRED ARTIFACTS
==================================================

Create:

result/innovation2/CHRI_V18_1S/

At minimum:

00_PROTOCOL.md
01_DETERMINISM_PRECHECK.json
02_NUISANCE_DIAGNOSTICS.json
03_PHASE_A_RESULTS.json
04_VARIANT_COMPARISON.md
05_SELECTED_VARIANT.json
06_RANKING_SPECIFICITY.md
07_PHASE_B_RESULTS.json
08_CORRECTION_ANALYSIS.md
SOURCE_HASHES.json
RUN_MANIFEST.json
FINAL_REPORT.md

If Phase B is not run:

write:

    NOT_RUN
    reason

==================================================
22. FINAL REPORT MUST ANSWER
==================================================

1.
Were V1/V2/V3 deterministic?

2.
How much of R is predictable from Z?

3.
Does residualization alone help?

4.
Does zero-init additive residual help?

5.
Does gating help?

6.
Which method beats RAW on CE?

7.
Cora:
    DeltaCE vs Z
    DeltaCE vs RAW
    DeltaMRR vs Z
    DeltaMRR vs RAW
    wins

8.
PubMed:
    same metrics

9.
Does true relation remain better than SHUFFLE?

10.
Does true relation remain better than NULL?

11.
Was Cora ranking specificity recovered/reduced/persistent?

12.
Is there a method contribution beyond raw CHRI?

==================================================
23. ALLOWED FINAL STATES
==================================================

A.

DETERMINISTIC_PROTOCOL_FAILURE

B.

CHRI_PHENOMENON_CONFIRMED_METHOD_NOT_IMPROVED

Meaning:

    RAW CHRI remains useful,
    but residualization/gating does not improve it.

C.

CHRI_STABILITY_IMPROVED

Meaning:

    selected method improves RAW in Phase A
    but Phase B not yet strong enough.

D.

CHRI_STABLE_METHOD_SUPPORTED

Meaning:

    Phase B supports the selected method,
    true > shuffle,
    true > null,
    no major ranking degradation.

E.

CALIBRATION_ONLY_GAIN

Meaning:

    CE improves,
    but ranking metrics systematically worsen.

==================================================
24. HISTORICAL INTEGRITY
==================================================

Do not rewrite:

    V18
    V18.1
    V18.1R
    V18.1C

V18.1C is the canonical pre-method baseline.

Future comparisons in this experiment use:

    CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1

==================================================
25. FINAL C2C HANDOFF
==================================================

STATUS: EXECUTED

TASK:
CHRI_V18_1S_RESIDUALIZATION_STABILITY

WORKSPACE:
DCDLP-main

CANONICAL_PROTOCOL:
CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1

DETERMINISM:
PASS / FAIL

RAW_CANONICAL_SIGNAL:
CONFIRMED

NUISANCE_R2:
Cora ...
PubMed ...

V1:
...

V2:
...

V3:
...

SELECTED_VARIANT:
V1 / V2 / V3 / NONE

CORA:
DeltaCE_vs_Z ...
DeltaCE_vs_RAW ...
DeltaMRR_vs_Z ...
DeltaMRR_vs_RAW ...
CE_wins ...

PUBMED:
DeltaCE_vs_Z ...
DeltaCE_vs_RAW ...
DeltaMRR_vs_Z ...
DeltaMRR_vs_RAW ...
CE_wins ...

TRUE_VS_SHUFFLE:
...

TRUE_VS_NULL:
...

CORA_RANKING_SPECIFICITY:
RECOVERED / REDUCED / PERSISTS

PHASE_B:
PASS / FAIL / NOT_RUN

TEST_OPENED:
NO

INNOVATION_1_MODIFIED:
NO

FINAL_STATUS:
DETERMINISTIC_PROTOCOL_FAILURE
/
CHRI_PHENOMENON_CONFIRMED_METHOD_NOT_IMPROVED
/
CHRI_STABILITY_IMPROVED
/
CHRI_STABLE_METHOD_SUPPORTED
/
CALIBRATION_ONLY_GAIN

PRIMARY_ARTIFACT:
result/innovation2/CHRI_V18_1S/FINAL_REPORT.md

NEXT_EXPECTED_STEP:

If CHRI_STABLE_METHOD_SUPPORTED:
    run V18.2:
    conditional-null / CRIB validation
    plus Innovation-1 complementarity audit.

If CHRI_STABILITY_IMPROVED:
    review Phase-B failure before any further method change.

If CHRI_PHENOMENON_CONFIRMED_METHOD_NOT_IMPROVED:
    keep CHRI as phenomenon contribution;
    do not broad-search architectures.

If CALIBRATION_ONLY_GAIN:
    decide whether CE-only improvement is sufficient;
    do not open test.

Stop.
Do not start Innovation 3.