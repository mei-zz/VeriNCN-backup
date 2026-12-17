# V18.1C — DETERMINISTIC CANONICAL REBASELINE
# CHRI Innovation 2
#
# PURPOSE:
# Establish a new reproducible canonical Phase-A baseline after
# V18.1R identified CUDA scatter_mean atomic reduction nondeterminism.
#
# THIS IS NOT A METHOD-OPTIMIZATION RUN.
# DO NOT RUN RESIDUALIZATION / GATING YET.

STATUS: READY_TO_EXECUTE

==================================================
0. WORKSPACE GUARD
==================================================

Confirm workspace:

    DCDLP-main

If not:

    STOP.

Read:

    result/innovation2/CHRI_V18/
    result/innovation2/CHRI_V18_1/
    result/innovation2/CHRI_V18_1R/

Confirm historical states:

    V18:
        CHRI_KILL / CHRI_TRANSFER_WEAK

    V18.1:
        V18_1_REPRODUCTION_MISMATCH

    V18.1R:
        HISTORICAL_ROOT_CAUSE_IDENTIFIED

Do not modify any historical artifact.

Innovation 1 R-HSPE remains FINAL_FROZEN.

==================================================
1. CANONICAL DETERMINISTIC IMPLEMENTATION
==================================================

Use the V18.1R-only deterministic aggregation fix:

    replace nondeterministic grouped atomic
    torch_scatter.scatter_mean

with the verified deterministic:

    torch.segment_reduce

Use the exact V18.1R implementation that produced:

    identical 90 training steps
    identical checkpoints
    identical validation score hashes

for independent repeat executions.

Before running experiments:

record:

    source hash
    relevant function hash
    PyTorch/CUDA versions
    deterministic flags
    checkpoint hashes
    feature-cache hashes

This deterministic implementation becomes:

    CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1

prospectively.

DO NOT claim it reproduces historical V18 numerically.

==================================================
2. OBJECTIVE
==================================================

Re-establish the CHRI Phase-A evidence from scratch under a
reproducible deterministic numerical path.

Question:

    Under the corrected deterministic protocol,
    does raw incident-hyperedge relation information
    still show predictive signal?

No residualization.
No gating.
No CRIB.
No architecture changes.

==================================================
3. FROZEN COMPONENTS
==================================================

Freeze from V18:

    NCNC backbone
    dataset splits
    candidate sets
    negative sampling
    target masking
    B
    P_u
    P_v
    C handling
    Z definition
    R_CAT definition
    shuffle construction
    optimizer
    learning rate
    batch size
    training epochs
    evaluator

Only numerical reduction implementation changes.

No feature engineering.

==================================================
4. DATASETS / SEEDS
==================================================

Datasets:

    Cora
    PubMed

Seeds:

    0,1,2

Epochs:

    5

Validation only.

Test remains sealed.

==================================================
5. ARMS
==================================================

Run:

A0:
    Z

A1:
    Z + RAW R_CAT

A2:
    Z + matched SHUFFLE R_CAT

A3:
    Z + parameter-matched NULL

Use identical:

    seed
    candidates
    negatives
    training permutation
    initialization policy

across paired arms.

==================================================
6. REPRODUCIBILITY DUPLICATE
==================================================

For every dataset/seed/arm:

run TWO independent executions.

For each duplicate pair require:

    identical checkpoint hash
    identical final score-vector hash

or exact equality within the already verified deterministic
floating representation.

If any duplicate disagrees:

    DETERMINISTIC_PROTOCOL_FAILURE
    STOP.

Do not continue to efficacy interpretation.

==================================================
7. METRICS
==================================================

Report:

    CE
    MRR
    Hits@10
    Hits@20
    AUC

Primary paired contrasts:

RAW vs Z:

    DeltaCE = CE(Z) - CE(RAW)
    DeltaMRR = MRR(RAW) - MRR(Z)

RAW vs SHUFFLE:

    DeltaCE
    DeltaMRR

RAW vs NULL:

    DeltaCE
    DeltaMRR

Positive DeltaCE means RAW is better.

==================================================
8. INTERPRETATION POLICY
==================================================

This run does NOT use the original strict V18 kill gate.

The purpose is to characterize the corrected signal.

Classify each dataset as:

STRONG_SIGNAL:
    RAW beats Z in >=2/3 seeds on CE
    AND mean DeltaCE > 0
    AND RAW beats SHUFFLE in >=2/3 seeds

WEAK_SIGNAL:
    at least one seed RAW > Z on CE
    AND mean RAW-vs-SHUFFLE DeltaCE > 0

NO_SIGNAL:
    no seed RAW > Z on CE
    OR mean RAW-vs-SHUFFLE DeltaCE <= 0

Important:

WEAK_SIGNAL is enough to justify V18.1 optimization,
but NOT enough to claim CHRI validated.

==================================================
9. CROSS-DATASET DECISION
==================================================

Allowed outcomes:

A.
CANONICAL_SIGNAL_PRESENT

Requirements:

    Cora = STRONG_SIGNAL or WEAK_SIGNAL
    PubMed = STRONG_SIGNAL or WEAK_SIGNAL

and both:

    mean RAW-vs-SHUFFLE DeltaCE > 0

Then:

    continue to V18.1 residualization/stability optimization.

B.
CANONICAL_ONE_DATASET_ONLY

Only one dataset shows signal.

Then:

    CHRI remains exploratory;
    do not run Phase B;
    inspect why signal is dataset-specific.

C.
CANONICAL_NO_SIGNAL

No usable deterministic signal.

Then:

    stop CHRI optimization.

D.
DETERMINISTIC_PROTOCOL_FAILURE

Duplicate executions disagree.

Then:

    stop and return to infrastructure audit.

==================================================
10. HISTORICAL COMPARISON
==================================================

Compare corrected deterministic metrics with historical V18 only
descriptively.

Do NOT require old tolerance match.

Report:

    historical V18
    V18.1 reproduction
    deterministic canonical V18.1C

side by side.

Explicitly state:

    old atomic-reduction trajectories are historical evidence,
    not the canonical basis for future optimization.

Future CHRI experiments must use:

    CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1

==================================================
11. REQUIRED ARTIFACTS
==================================================

Create:

result/innovation2/CHRI_V18_1C/

At minimum:

00_PROTOCOL.md
01_CANONICAL_IMPLEMENTATION.json
02_DUPLICATE_REPRODUCIBILITY.json
03_CORA_RESULTS.json
04_PUBMED_RESULTS.json
05_PAIRED_CONTRASTS.json
06_HISTORICAL_COMPARISON.md
07_CANONICAL_DECISION.md
SOURCE_HASHES.json
RUN_MANIFEST.json
FINAL_REPORT.md

==================================================
12. FINAL REPORT MUST ANSWER
==================================================

1.
Are all duplicate executions deterministic?

2.
Cora RAW vs Z:
    DeltaCE
    DeltaMRR
    wins

3.
PubMed RAW vs Z:
    DeltaCE
    DeltaMRR
    wins

4.
Cora RAW vs SHUFFLE:
    DeltaCE
    wins

5.
PubMed RAW vs SHUFFLE:
    DeltaCE
    wins

6.
RAW vs NULL?

7.
Does CHRI signal survive the deterministic implementation?

8.
Which dataset is STRONG / WEAK / NO_SIGNAL?

9.
Should V18.1 residualization resume?

10.
Was test opened?
    MUST be NO.

==================================================
13. NO METHOD CHANGES
==================================================

Forbidden:

    residualization
    zero-init new residual branch
    gating
    CRIB
    hidden-dimension tuning
    learning-rate sweep
    relation encoder changes
    R-HSPE changes

This is a rebaseline only.

==================================================
14. FINAL C2C HANDOFF
==================================================

STATUS: EXECUTED

TASK:
CHRI_V18_1C_DETERMINISTIC_REBASELINE

WORKSPACE:
DCDLP-main

DETERMINISTIC_DUPLICATES:
PASS / FAIL

CORA:
STRONG_SIGNAL / WEAK_SIGNAL / NO_SIGNAL

CORA_RAW_VS_Z:
DeltaCE / DeltaMRR / CE wins

CORA_RAW_VS_SHUFFLE:
DeltaCE / DeltaMRR / CE wins

PUBMED:
STRONG_SIGNAL / WEAK_SIGNAL / NO_SIGNAL

PUBMED_RAW_VS_Z:
DeltaCE / DeltaMRR / CE wins

PUBMED_RAW_VS_SHUFFLE:
DeltaCE / DeltaMRR / CE wins

RAW_VS_NULL:
...

CANONICAL_PROTOCOL:
CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1

TEST_OPENED:
NO

INNOVATION_1_MODIFIED:
NO

FINAL_STATUS:
CANONICAL_SIGNAL_PRESENT
/
CANONICAL_ONE_DATASET_ONLY
/
CANONICAL_NO_SIGNAL
/
DETERMINISTIC_PROTOCOL_FAILURE

PRIMARY_ARTIFACT:
result/innovation2/CHRI_V18_1C/FINAL_REPORT.md

NEXT_EXPECTED_STEP:

If CANONICAL_SIGNAL_PRESENT:
    resume V18.1 residualization and stability optimization,
    using only the deterministic canonical protocol.

If CANONICAL_ONE_DATASET_ONLY:
    review dataset-specific failure before optimization.

If CANONICAL_NO_SIGNAL:
    stop CHRI optimization.

If DETERMINISTIC_PROTOCOL_FAILURE:
    return to reproducibility debugging.

Stop.
Do not start residualization automatically.
Do not start Innovation 3.