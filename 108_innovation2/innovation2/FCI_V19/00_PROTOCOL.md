# V19 — FCI STRUCTURAL VALIDATION
# Factor-Contrast Interaction for CHRI
#
# GOAL:
# Test whether leave-one-out endpoint-factor contrast adds predictive
# information beyond the already validated RAW CHRI relation field.
#
# THIS IS A STRUCTURAL INNOVATION VALIDATION.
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

Read current relevant artifacts:

    result/innovation2/CHRI_V18/
    result/innovation2/CHRI_V18_1/
    result/innovation2/CHRI_V18_1R/
    result/innovation2/CHRI_V18_1C/
    result/innovation2/CHRI_V18_1S/

Confirm historical states:

V18:
    historical CHRI evidence

V18.1:
    historical reproduction mismatch

V18.1R:
    HISTORICAL_ROOT_CAUSE_IDENTIFIED

V18.1C:
    CANONICAL_SIGNAL_PRESENT

V18.1S:
    CHRI_PHENOMENON_CONFIRMED_METHOD_NOT_IMPROVED

Confirm canonical protocol:

    CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1

Confirm deterministic grouped aggregation uses the
V18.1R/V18.1C verified torch.segment_reduce path.

Innovation 1:

    R-HSPE = FINAL_FROZEN

Do not modify Innovation 1.

Do not rewrite or overwrite any previous experiment directory.

Create:

    result/innovation2/FCI_V19/

==================================================
1. SCIENTIFIC QUESTION
==================================================

We already know:

    RAW CHRI > Z

on Cora and PubMed under the deterministic canonical protocol.

The new question is:

Does a cross-hyperedge relation contain useful
pair-specific deviation beyond the broad relation tendencies
of its U-side and V-side incident hyperedges?

The hypothesis is NOT:

    "relations should be residualized against Z"

and NOT:

    "relations need attention/message passing"

and NOT:

    "FCI is causal interaction"

Instead:

For relation token r_ij, useful evidence may be:

    relation strength specific to (e_i, f_j)

after subtracting:

    broad tendency of e_i toward other f_k
    broad tendency of f_j toward other e_l

while retaining the validated RAW relation branch.

==================================================
2. FREEZE THE RAW CHRI DEFINITION
==================================================

For candidate link (u,v):

    E_u = incident hyperedges of u
    E_v = incident hyperedges of v

with the same target masking and training-visible construction
used by canonical CHRI.

For:

    e_i in E_u
    f_j in E_v

use the EXACT SAME canonical relation encoder as RAW CHRI:

    r_ij = phi(h_ei, h_fj)

Do not change phi.

Do not change hyperedge embeddings.

Do not change relation-token dimensionality.

Do not change the RAW pooling branch.

The existing RAW relation representation remains:

    R_RAW = canonical mean/max pooling of {r_ij}

and stays present in FCI.

==================================================
3. FCI CORE DEFINITION
==================================================

For each relation token r_ij define leave-one-out factor means.

Let:

    m = |E_u|
    n = |E_v|

For m >= 2 and n >= 2:

U-side leave-one-out factor tendency:

    mu_U[i,j]
        = mean_{k != j} r_ik

V-side leave-one-out factor tendency:

    mu_V[i,j]
        = mean_{l != i} r_lj

Background excluding row i and column j:

    mu_BG[i,j]
        = mean_{l != i, k != j} r_lk

Define:

    c_ij
        = r_ij
          - mu_U[i,j]
          - mu_V[i,j]
          + mu_BG[i,j]

This is the FCI contrast token.

Interpret only as:

    pair-specific factor contrast

Do NOT call it:

    causal interaction
    Shapley interaction
    pure statistical interaction
    counterfactual effect

==================================================
4. IMPORTANT ALGEBRAIC SANITY TEST
==================================================

Before any real experiment, add a unit/synthetic test.

Construct synthetic relation fields of the form:

    r_ij = a_i + b_j + constant

with random vector-valued a_i and b_j.

For all valid i,j require numerically:

    c_ij ~= 0

within floating tolerance.

Also test a synthetic field:

    r_ij = a_i + b_j + s_ij

where only one known cell or small subset has nonzero s_ij.

Require FCI to recover the injected pair-specific deviation
up to the expected centering effect.

Save:

    01_ALGEBRAIC_SANITY.json

If the additive test does not reduce to zero:

    STATUS = FCI_IMPLEMENTATION_ERROR
    STOP.

==================================================
5. SMALL-SET EDGE CASE
==================================================

If:

    m < 2
    OR
    n < 2

FCI contrast is undefined.

Do NOT fabricate pseudo means.

Set:

    C_FCI = zero vector

and add one explicit scalar:

    contrast_valid = 0

Otherwise:

    contrast_valid = 1

RAW CHRI still operates normally.

Report dataset statistics:

    fraction m<2
    fraction n<2
    fraction contrast_valid=1

for train/validation candidate populations.

==================================================
6. FCI CONTRAST ENCODER
==================================================

For valid c_ij:

use a small shared MLP:

    q_ij = psi(c_ij)

Keep psi deliberately small.

Recommended first implementation:

    Linear(d_r, d_c)
    ReLU
    Linear(d_c, d_c)
    ReLU

Choose d_c using an existing canonical hidden width if one already
exists naturally in the CHRI implementation.

Do NOT sweep hidden dimensions.

Do NOT add attention.

Do NOT add message passing.

Do NOT add gating.

Do NOT add ranking loss.

Pool:

    C_mean = mean(q_ij)
    C_max  = max(q_ij)
    C_rms  = sqrt(mean(q_ij * q_ij) + eps)

Define:

    C_FCI =
        concat(
            C_mean,
            C_max,
            C_rms,
            contrast_valid
        )

Final FCI predictor receives:

    Z
    R_RAW
    C_FCI

Use the simplest decoder extension consistent with the
existing RAW CHRI decoder.

Do not replace the RAW branch.

==================================================
7. PRIMARY VARIANTS
==================================================

Run exactly these main variants.

--------------------------------
A0 — Z
--------------------------------

Canonical non-relation control.

--------------------------------
A1 — RAW
--------------------------------

Canonical validated RAW CHRI.

--------------------------------
A2 — FCI
--------------------------------

RAW + true FCI contrast branch.

--------------------------------
A3 — DIRECT
--------------------------------

Capacity control.

Use the SAME psi architecture and SAME pooling dimensions as FCI,
but feed:

    r_ij

directly instead of:

    c_ij

So:

    q_ij_direct = psi(r_ij)

and concatenate the resulting branch to RAW exactly as in FCI.

Purpose:

Does improvement come only from adding another nonlinear
relation-processing branch?

Parameter count should match FCI exactly whenever possible.

--------------------------------
A4 — FCI-SHUFFLE
--------------------------------

Structure falsification control.

Keep the same set of r_ij values for the same candidate.

Randomly permute the row/column factor assignment BEFORE
computing FCI contrast.

Important:

Do not shuffle across candidates.

Do not change token count.

Do not change marginal tensor values.

Do not change Z.

Do not change RAW branch.

Only destroy which relation tokens share the same U-side or V-side
factor identity.

The shuffled mapping must be deterministic from the experiment seed.

--------------------------------
A5 — FCI-U
--------------------------------

One-sided ablation:

    c^U_ij = r_ij - mu_U[i,j]

Use same psi/pooling pattern.

--------------------------------
A6 — FCI-V
--------------------------------

One-sided ablation:

    c^V_ij = r_ij - mu_V[i,j]

Use same psi/pooling pattern.

==================================================
8. OPTIONAL PARAMETER-MATCHED NULL
==================================================

If implementation is cheap, also run:

A7 — FCI-NULL

Same FCI branch architecture and parameter count,
but set C_FCI input/output contribution to zero in a way that
preserves trainable capacity as fairly as practical.

If this becomes awkward or changes optimization semantics,
mark NOT_RUN rather than inventing a weak control.

DIRECT is the mandatory capacity control.

==================================================
9. DETERMINISM PRECHECK
==================================================

Before the full screen run:

Dataset:

    PubMed

Seed:

    0

Variants:

    FCI
    DIRECT
    FCI-SHUFFLE

Run each twice independently.

Require exact:

    final checkpoint hash
    final validation score-vector hash

Also require:

    cached feature hashes unchanged
    candidate order unchanged
    training permutation unchanged

If any duplicate pair differs:

    FINAL_STATUS = DETERMINISTIC_PROTOCOL_FAILURE
    STOP.

==================================================
10. PHASE A EXPERIMENT
==================================================

Datasets:

    Cora
    PubMed

Seeds:

    0,1,2

Epochs:

    5

Validation only.

Use the canonical V18.1C experimental setup.

Run:

    Z
    RAW
    FCI
    DIRECT
    FCI-SHUFFLE
    FCI-U
    FCI-V

Do not run test.

Do not run Citeseer yet.

Do not tune.

==================================================
11. METRICS
==================================================

Record:

    CE
    MRR
    Hits@10
    Hits@20
    AUC

Primary comparisons:

FCI vs RAW

    DeltaCE
    DeltaMRR
    seed wins

FCI vs DIRECT

    DeltaCE
    DeltaMRR
    seed wins

FCI vs FCI-SHUFFLE

    DeltaCE
    DeltaMRR
    seed wins

Secondary:

FCI vs Z

FCI vs FCI-U

FCI vs FCI-V

Positive DeltaCE means first method is better:

    DeltaCE(A,B) = CE(B) - CE(A)

==================================================
12. PRIMARY VALIDATION GATE
==================================================

FCI is considered structurally promising only if ALL are true.

On Cora:

    mean DeltaCE(FCI, RAW) > 0
    AND >= 2/3 CE wins vs RAW

On PubMed:

    mean DeltaCE(FCI, RAW) > 0
    AND >= 2/3 CE wins vs RAW

Capacity control:

    mean DeltaCE(FCI, DIRECT) > 0

on BOTH Cora and PubMed.

Structure control:

    mean DeltaCE(FCI, FCI-SHUFFLE) > 0

on BOTH Cora and PubMed.

Additionally require overall:

    mean DeltaCE(FCI, Z) > 0

on BOTH datasets.

==================================================
13. RANKING-SPECIFIC CHECK
==================================================

Because canonical RAW CHRI previously showed a Cora CE/MRR tension,
explicitly report:

Cora:

    DeltaMRR(FCI, RAW)
    DeltaMRR(FCI, FCI-SHUFFLE)

PubMed:

    same

Classify:

RANKING_IMPROVED:
    mean DeltaMRR(FCI,RAW) > 0

RANKING_NEUTRAL:
    approximately zero without systematic degradation

RANKING_DEGRADED:
    mean DeltaMRR(FCI,RAW) < 0

Do not change the training objective to rescue MRR in this run.

==================================================
14. MECHANISM DIAGNOSTICS
==================================================

For FCI collect validation diagnostics.

Report distributions of:

    ||r_ij||
    ||mu_U||
    ||mu_V||
    ||mu_BG||
    ||c_ij||

Also report:

    ||c_ij|| / (||r_ij|| + eps)

For each candidate aggregate:

    FCI contrast mean norm
    FCI contrast max norm
    FCI contrast RMS norm

Measure how predictable FCI contrast is from raw relation token:

Fit a lightweight post-hoc probe on TRAIN only:

    c_ij_hat = Linear(r_ij)

Evaluate validation:

    R^2
    cosine similarity
    MSE

This probe is diagnostic only.

Do NOT feed it back into training.

Interpretation:

If c_ij is almost perfectly predictable from r_ij
AND FCI does not beat DIRECT:

    evidence suggests FCI is mostly reparameterizing RAW.

==================================================
15. FACTOR-IDENTITY DIAGNOSTIC
==================================================

Measure the direct difference between:

    true FCI contrast tensors

and:

    shuffled-factor FCI contrast tensors

using:

    mean absolute difference
    cosine similarity
    norm ratio

Purpose:

confirm the shuffle meaningfully changes the factor-contrast field
without changing the underlying raw token multiset.

==================================================
16. NO RESCUE TUNING
==================================================

If FCI fails the gate:

DO NOT:

    increase hidden dimension
    add attention
    add message passing
    add ranking loss
    change learning rate
    sweep dropout
    add extra epochs
    alter contrast formula

The correct outcome is rejection.

==================================================
17. INTERPRETATION STATES
==================================================

Allowed final states:

A.
FCI_IMPLEMENTATION_ERROR

B.
DETERMINISTIC_PROTOCOL_FAILURE

C.
FCI_REJECTED_NO_GAIN

Meaning:

    FCI does not consistently beat RAW.

D.
FCI_REJECTED_CAPACITY_EXPLANATION

Meaning:

    FCI may beat RAW,
    but DIRECT matches or beats it.

E.
FCI_REJECTED_FACTOR_IDENTITY

Meaning:

    FCI may beat RAW,
    but FCI-SHUFFLE matches or beats it.

F.
FCI_PROMISING_STRUCTURAL_SIGNAL

Meaning ALL primary gates pass:

    FCI > RAW
    FCI > DIRECT
    FCI > FCI-SHUFFLE

on both Cora and PubMed in the specified mean/win sense.

G.
FCI_PROMISING_WITH_RANKING_GAIN

Same as F plus:

    Cora mean DeltaMRR(FCI,RAW) > 0
    PubMed mean DeltaMRR(FCI,RAW) >= 0

This is the strongest desired outcome.

==================================================
18. IMPORTANT CLAIM BOUNDARY
==================================================

Even if FCI passes:

DO NOT write:

    "novel interaction decomposition"
    "causal interaction"
    "first factor interaction method"
    "pure second-order interaction"

At this stage the only experimentally supported statement may be:

    leave-one-out endpoint-factor contrast provides predictive
    information beyond RAW relation processing and matched controls.

Novelty audit comes AFTER empirical success.

==================================================
19. TEST SEAL
==================================================

Strictly do not access:

    Cora test
    PubMed test
    Citeseer test

If any test split is accessed:

    FINAL_STATUS = TEST_SEAL_VIOLATION
    STOP.

==================================================
20. REQUIRED ARTIFACTS
==================================================

Create:

result/innovation2/FCI_V19/

At minimum:

00_PROTOCOL.md
01_ALGEBRAIC_SANITY.json
02_DATASET_CONTRAST_VALIDITY.json
03_DETERMINISM_PRECHECK.json
04_PHASE_A_RESULTS.json
05_PAIRED_CONTRASTS.json
06_CAPACITY_CONTROL.md
07_FACTOR_SHUFFLE_CONTROL.md
08_RANKING_ANALYSIS.md
09_FCI_DIAGNOSTICS.json
10_DECISION.md
SOURCE_HASHES.json
RUN_MANIFEST.json
RUN_STATUS.json
FINAL_REPORT.md

Keep raw per-seed outputs/checkpoints sufficient for later review.

==================================================
21. FINAL REPORT MUST ANSWER
==================================================

1.
Did the additive synthetic sanity test give c_ij ~= 0?

2.
What fraction of candidates has valid FCI contrast?

3.
Did deterministic duplicates pass exactly?

4.
Cora:
    FCI vs RAW DeltaCE / wins
    FCI vs DIRECT DeltaCE / wins
    FCI vs SHUFFLE DeltaCE / wins
    FCI vs RAW DeltaMRR

5.
PubMed:
    same metrics

6.
Does FCI beat both one-sided ablations?

7.
Does the factor-identity shuffle materially change c_ij?

8.
How predictable is c_ij from r_ij?

9.
Is improvement explained by simple added capacity?

10.
Is improvement explained without true row/column factor identity?

11.
Did Cora ranking improve?

12.
Should FCI receive:
    REJECT
    or
    PROMISING STRUCTURAL SIGNAL?

==================================================
22. HISTORICAL INTEGRITY
==================================================

Do not modify:

    CHRI_V18
    CHRI_V18_1
    CHRI_V18_1R
    CHRI_V18_1C
    CHRI_V18_1S

Do not modify R-HSPE.

V18.1C remains canonical RAW CHRI evidence.

V19 is a new structural-candidate experiment.

==================================================
23. FINAL C2C HANDOFF
==================================================

STATUS: EXECUTED

TASK:
FCI_V19_STRUCTURAL_VALIDATION

WORKSPACE:
DCDLP-main

CANONICAL_PROTOCOL:
CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1

ALGEBRAIC_SANITY:
PASS / FAIL

DETERMINISM:
PASS / FAIL

VALID_CONTRAST_FRACTION:
Cora ...
PubMed ...

CORA_FCI_VS_RAW:
DeltaCE ...
CE_wins ...
DeltaMRR ...

CORA_FCI_VS_DIRECT:
DeltaCE ...
CE_wins ...

CORA_FCI_VS_SHUFFLE:
DeltaCE ...
CE_wins ...
DeltaMRR ...

PUBMED_FCI_VS_RAW:
DeltaCE ...
CE_wins ...
DeltaMRR ...

PUBMED_FCI_VS_DIRECT:
DeltaCE ...
CE_wins ...

PUBMED_FCI_VS_SHUFFLE:
DeltaCE ...
CE_wins ...
DeltaMRR ...

FCI_U:
...

FCI_V:
...

DIRECT_CELL_PREDICTABILITY:
R2 ...
cosine ...
MSE ...

RANKING_STATUS:
IMPROVED / NEUTRAL / DEGRADED

TEST_OPENED:
NO

INNOVATION_1_MODIFIED:
NO

HISTORICAL_CHRI_MODIFIED:
NO

FINAL_STATUS:
FCI_IMPLEMENTATION_ERROR
/
DETERMINISTIC_PROTOCOL_FAILURE
/
FCI_REJECTED_NO_GAIN
/
FCI_REJECTED_CAPACITY_EXPLANATION
/
FCI_REJECTED_FACTOR_IDENTITY
/
FCI_PROMISING_STRUCTURAL_SIGNAL
/
FCI_PROMISING_WITH_RANKING_GAIN
/
TEST_SEAL_VIOLATION

PRIMARY_ARTIFACT:
result/innovation2/FCI_V19/FINAL_REPORT.md

NEXT_EXPECTED_STEP:

If FCI_PROMISING_STRUCTURAL_SIGNAL
or FCI_PROMISING_WITH_RANKING_GAIN:

    STOP.
    Do not open test.
    Do not extend architecture.
    Hand results back for targeted novelty audit of:

        "leave-one-out endpoint-factor contrast
         over candidate-specific cross-incident-hyperedge
         relation fields for link prediction"

If any FCI_REJECTED_*:

    STOP.
    Do not rescue-tune FCI.
    Return the negative result and diagnostics
    so a different structural hypothesis can be generated.

Stop after handoff.