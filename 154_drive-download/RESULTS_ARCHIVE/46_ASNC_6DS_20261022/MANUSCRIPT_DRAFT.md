# Structural Null Calibration: Making Link-Prediction Scores Comparable Across Structural Strata

> Draft, 2026-10-22.  Validation-only.  The test table is intentionally absent
> (see §7 and `TEST_PROTOCOL.md`); this draft must not be submitted until it is
> run under explicit authorization.

## Abstract

Link-prediction models are usually evaluated against uniformly sampled
non-edges.  Such pools are structurally homogeneous: almost every negative has
zero common neighbours (CN), so a model's score is never forced to compare a
structurally easy negative with a structurally hard positive.  On
mixed-difficulty pools, we find that a large part of the ranking loss is not a
representation failure but a **calibration failure**: scores are not comparable
across CN strata.  We propose Adaptive Structural Null Calibration (ASNC), a
training-free post-processor that maps each candidate to a percentile or offset
relative to structurally matched known non-edges from disjoint calibration
queries, and activates only when a cross-fitted calibration check predicts a
gain.  Across six datasets and up to five hosts (NCN-style and response-token
hosts, ELPH, and a GCN), ASNC raises MRR by 0.14–0.52 on the biased mixed
pools, is exactly the identity on random and CN-matched pools, and never
decreased MRR in 39 M0 cells.  Fixed (ungated) calibration is unsafe and can
lose 0.17 MRR; the gate blocks those cells.  The gains reproduce with an
independently constructed reference bank and with five reference negatives per
query.  We position ASNC as a safe post-processor and as an audit of what
random-negative benchmarks hide, not as a new link predictor.

## 1. Introduction

Link prediction asks a model to rank a true edge above non-edges.  The standard
evaluation samples non-edges uniformly, often twenty per positive.  In citation
and co-purchase graphs, a uniformly sampled pair almost never has a common
neighbour: in CiteSeer, 99.8% of random negatives have CN=0, while 37% of
positives have CN≥1.  The benchmark therefore compares candidates from
different structural populations only rarely.  A model can achieve a high MRR
by learning a CN-dependent score scale, without ever learning to compare a
CN=0 negative against a CN≥2 positive.

We make three observations.  First, random-negative pools saturate: an
NCN-style host reaches MRR 0.78–0.93 on CiteSeer/Cora/PubMed/Amazon, leaving
little room to distinguish methods.  Second, when negatives are sampled to
match the positives' structural strata (mixed pools A–E), MRR falls to
0.18–0.48, and the errors concentrate in one direction: negatives with a
*higher* CN bucket outrank the positive far more often than negatives with a
lower bucket (CiteSeer: 1229 vs 15).  Third, this imbalance is removed by a
simple intervention that does not touch the host: calibrate each candidate
against known non-edges from the *same* CN bucket, estimated on other queries.

The intervention is deliberately conservative.  A pool-level hardness screen
and a query-level diversity screen reject homogeneous candidate sets; an inner
cross-validation compares no-op, a per-bucket CDF, and a per-bucket mean offset,
and applies a transform only when its held-out gain is positive.  The result is
exactly the raw score on random/CN-matched pools and on hosts where calibration
does not validate (Amazon Photo/Computers), while giving large gains where the
bias exists.  We call the method Adaptive Structural Null Calibration (ASNC).

Our contributions are:
1. an evaluation audit showing that random-negative saturation hides a
   structural calibration failure, with mixed pools that expose it;
2. ASNC, a training-free, model-agnostic post-processor with a cross-fitted
   gain gate and a CDF/mean null-statistic choice;
3. a six-dataset, multi-host validation study with per-query CIs, mechanism
   analysis, two independent-reference checks, and an honest account of where
   the method does nothing;
4. a negative result with a constructive role: local LCN, the starting point of
   this work, is dominated by global null calibration and can harm some cells;
   it is retained as a diagnostic, not as the final transform.

## 2. Related work

**Hard-negative evaluation.**  Random-negative protocols are known to
overestimate link-prediction quality.  OGB-style benchmarks use larger negative
banks and Hits@K; hard-negative mining and CN/degree-matched pools are used to
stress-test ranking.  Our audit complements these efforts by separating
*representation* errors from *cross-stratum calibration* errors, and by showing
that the latter can be fixed post hoc.

**Score calibration and normalization.**  Temperature scaling, Platt scaling,
and score normalization are standard in retrieval and classification.  They are
typically global or per-query monotone maps.  ASNC is neither: it applies a
*structural* map, with a different reference distribution per CN bucket, which
can change MRR/AUC.  Global temperature/mean normalization cannot.

**Structural heuristics and NCN.**  CN, AA, and RA are strong baselines,
especially on dense co-purchase graphs.  NCN-style hosts use pair features and
event tokens.  ASNC is orthogonal: it can be applied to any of these scores.
We report RA as a competitive external baseline on Coauthor-CS and Amazon.

**Post-hoc calibration for link prediction.**  Prior work calibrates predicted
probabilities for uncertainty; we calibrate *ranks across structural strata*
for a fixed candidate set.  The two are complementary.

## 3. Method

### 3.1 Setup

For a query with positive $p$ and candidate negatives $N$ ($|N|=20$), a host
produces scores $s_p, s_{n_1},...,s_{n_K}$.  CN is computed on the training
graph (validation/test edges absent).  Each candidate is assigned a bucket
$b\in\{0,1,\ge2\}$.

### 3.2 Screens

- Pool hardness: $p_{\text{hard}} = \frac{1}{1+K}\sum_{c\in\{p\}\cup N} \mathbf{1}[CN(c)\ge1]$.
  If $p_{\text{hard}}<0.25$, return raw scores.
- Query diversity: $d = 1-\max_b |C_b|/|C|$.  If $d<0.20$, return raw scores
  for that query.

The screens are label-free.  The random pool has $p_{\text{hard}}\approx0.02$
and is rejected; the mixed pools have 0.25–0.76 and pass.

### 3.3 Null calibration

For calibration queries $Q_{\text{cal}}$ (other than the query being
transformed), collect the *negative* scores per bucket.  Two transforms:

- **Null-CDF:** $u(s,b) = \frac{1}{2}\big(\#\{r<s\} + \#\{r\le s\}\big)/|R_b|$,
  the mid-percentile of $s$ among reference negatives in bucket $b$.
- **Null-mean:** $u(s,b) = s - \mu_b$, with $\mu_b$ the reference mean.

Both are computed per bucket and applied to the positive and all candidates of
the query.  Null-CDF preserves the within-bucket order exactly and is
scale-free; null-mean is a location shift.  The choice matters: CDF is better
on pools A/D and ELPH, mean on pool B and the GCN host.

### 3.4 Cross-fitted selection and gate

Five outer folds over queries; four inner folds inside each outer calibration
set.  For each inner fold and each transform, fit the references on the inner
training queries and compute the MRR gain on the held-out inner queries.  Select
the transform with the largest mean gain; if the best gain is $\le0$, leave the
outer held-out fold untouched.  Otherwise fit on the outer calibration queries
and apply to the held-out queries.

No host parameter is updated.  The transformed query's label is never used;
only calibration queries' positives are used, and they are disjoint from the
query being transformed.  The gate is therefore **calibration-supervised**, not
unsupervised.

### 3.5 Relation to LCN

Local Competition Normalization subtracts the per-query bucket mean with weight
$d$, using the query's own candidates (including the positive).  It is the local
special case of the same idea.  It helps some cells (Coauthor-CS A +0.023) but
harms others (Amazon Photo A 0.814→0.800; Coauthor-CS D 0.572→0.561) and is
estimated from only ~21 candidates.  ASNC uses cross-query null references
instead; LCN is reported as an ablation.

## 4. Experimental setup

**Datasets.**  CiteSeer (3,327 nodes), Cora (2,708), PubMed (19,717), Amazon
Photo (48,362), Coauthor CS (18,333), Amazon Computers (87,229); 85/5/10 edge
splits; features as provided.  Validation positives (5%) with 20 candidate
negatives; the test 5% is sealed.

**Pools.**  Random (20 uniform non-edges), CN/degree-matched hard, and five
mixed pools: A 10/6/4, B 5/5/10, C 15/3/2, D 10 random+10 two-hop, E 7/7/6
(random/CN=1/CN≥2 counts).  Pools are label-blind and identical across hosts.

**Hosts.**  M0 (NCN-style pair-feature host; 5 seeds citation, 3 large),
RAW_SET and RESP_SET (prior response-token hosts; citation), ELPH (released
checkpoints; citation), GCN-IP (2-layer GCN, row-normalised features, cosine
inner-product decoder, 200 epochs, 3 seeds; all datasets), and CN/AA/RA.

**Metrics.**  MRR (per-query AP equals MRR for one positive; ties 0.5), AUC,
Hits@10/20, per-query bootstrap 95% CIs (2,000 resamples), per-seed wins.
Hits@20 is near-saturated (.987–1.000) with 20 negatives, but Hits@10 is
informative and is reported.

## 5. Results

### 5.1 Main result

Random and hard pools are exactly unchanged (Δ=0.0000 in every dataset/host).
On mixed pools, ASNC gives large gains (Table 1).  For M0:

| dataset | A | B | C | D | E |
|---|---:|---:|---:|---:|---:|
| CiteSeer | .266→.572 | .188→.608 | .372→.568 | .323→.569 | .232→.570 |
| Cora | .275→.549 | .182→.568 | .391→.557 | .398→.535 | .227→.544 |
| PubMed | .348→.732 | .231→.752 | .468→.729 | .439→.723 | .287→.743 |
| Coauthor CS | .480→.480 | .362→.439 | .590→.590 | .572→.572 | .426→.441 |
| Amazon Photo | .814→.814 | .709→.709 | .878→.878 | .792→.792 | .776→.776 |
| Amazon Computers | .838→.838 | .743→.743 | .886→.886 | .823→.823 | .799→.799 |

Per-query bootstrap CIs exclude zero wherever the gate applies: e.g. CiteSeer A
seed 0 +0.317 [0.265, 0.375], 155 wins/43 losses; PubMed B seed 1 +0.525
[0.508, 0.543], 1806/265.  ASNC also raises Hits@10 from .673 to .916 (CiteSeer
A), .445 to .931 (B), and .703 to .928 (D); Hits@20 is near-saturated
(.987–1.000), so we rely on MRR/AUC/Hits@10.

### 5.2 Host generality

The same post-processor works on independent hosts (pool A):

| dataset | host | raw | ASNC |
|---|---|---:|---:|
| CiteSeer | ELPH | .298 | .636 |
| CiteSeer | GCN-IP | .192 | .504 |
| CiteSeer | RAW_SET | .324 | .616 |
| CiteSeer | RESP_SET | .277 | .599 |
| Cora | ELPH | .300 | .622 |
| Cora | GCN-IP | .215 | .470 |
| PubMed | ELPH | .442 | .745 |
| PubMed | GCN-IP | .234 | .555 |

Amazon/Coauthor hosts are identity: the gate does not validate.  The method is
therefore model-agnostic where the bias exists and inert where it does not.

### 5.3 Ablations

- **LCN** is weaker than null calibration on A/B/D and can harm (Amazon A
  .814→.800; Coauthor D .572→.561).
- **SGC** (global mean over all candidates) is competitive on some mixed cells
  but catastrophic on random pools (CiteSeer .796→.477; Coauthor .916→.201),
  because it has no gate.
- **SNC-all** (CDF against candidates including positives) is worse than
  **SNC-neg** on most cells; using known non-edges matters.
- **Fixed SNC** (no gain gate) harms exactly where ASNC is identity: Amazon A
  .814→.642, Coauthor A .480→.438.
- **CDF vs mean**: CDF wins A/D and ELPH; mean wins B and the GCN host; the
  selector picks per fold (votes in the appendix).

### 5.4 Mechanism

On CiteSeer A, the raw error counts by relative CN bucket (below/same/above the
positive's bucket) are 15/239/1229.  Fixed SNC changes them to 199/237/179: the
large "higher-bucket" error mass is removed, and the residual errors are
balanced across directions.  On Amazon A, the same fixed transform explodes the
lower-bucket errors (312→7996) because 92% of positives are in CN≥2; the gain
gate prevents this.  The mechanism is a cross-stratum score offset, not a
within-stratum ordering error.

### 5.5 Reference independence and budget

Using a separately constructed CN/degree-matched hard pool as the reference bank
reproduces the gains: CiteSeer A +0.297, B +0.416, D +0.241; Cora A +0.271, B
+0.396, D +0.135; PubMed A +0.388, B +0.517, D +0.292.  Five reference
negatives per calibration query are enough (5 vs 20 changes MRR by ≤0.010 (max 0.0095)).
A disjoint-half split gives the same conclusion.  The method does not require
the evaluated negatives.

### 5.6 External baselines and a negative result

On pool A, RA is a strong rival: Coauthor-CS .515 vs M0+ASNC .480; Amazon Photo
.798 vs .814; Amazon Computers .822 vs .838.  CN/AA are below RA.  ASNC improves
the hosts it is applied to, but it does not make a weak host beat RA on every
dataset; we do not claim SOTA.  This is expected for a post-processor: it
removes a score offset, it does not add evidence.

### 5.7 Matched-training baseline and gate sensitivity

A host trained on mixed negatives (`MIX_HN_M0`) is the strongest non-post-hoc
alternative.  It reaches CiteSeer random/A/B = .647/.538/.508 and Cora =
.603/.533/.489, versus ASNC .796/.572/.608 and .776/.549/.568.  ASNC wins all
three pools, but the A-pool margin over matched training is only +.034/+.025;
the B margin is +.10/+.08, and matched training loses .15–.17 random MRR.  The
honest claim is therefore "no-retraining adaptation without sacrificing the
random pool", not "large gain over every alternative".

The gate is not equally robust everywhere.  A and B are insensitive to the
thresholds, but pool C is borderline: `p_hard=0.30` or `d=0.25` turns C into a
no-op and removes its +0.193 (CiteSeer) / +0.168 (Cora) gain.  The thresholds
are fixed a priori, but C was constructed at the boundary; the sensitivity table
is reported rather than hidden.

## 6. Discussion

The result is best read as a *measurement* result: mixed hard negatives turn a
hidden calibration problem into the dominant error term.  The fix is simple and
training-free, which is both its strength (deployable on any host) and its
limitation (it cannot improve a host that lacks the relevant evidence).  The
gate is what makes it safe; without the gate, calibration is a dataset-level
switch that can lose 0.17 MRR.

The conditional behaviour also explains the Amazon results.  On dense
co-purchase graphs the host already places most positives at the top; the
candidate pool is less structurally skewed, and the calibration CV does not
validate.  Reporting identity there is more informative than forcing a gain.

## 7. Limitations and the missing test table

1. **No test number.**  The test split is sealed in this snapshot; a
   pre-registered single-shot protocol is in `TEST_PROTOCOL.md`.  Until it is
   run, all claims are validation-scoped.
2. **Author-built pools.**  A–E are stress tests, not a standard benchmark.
   The random pool is the uniform-1:20 standard; an OGB-style sampler table is
   future work.
3. **Calibration-supervised gate.**  The gate uses calibration positives; it is
   not unsupervised.  The cost is a small labelled calibration set, disjoint
   from the transformed queries.
4. **Conditional gains.**  Amazon Photo/Computers and Coauthor A/C/D are
   identity; RA wins some cells.  The method is not universal.  Against a host
   trained on matched negatives, the A-pool margin is only +.02–.03 (B: +.08–.10),
   and pool C sits at the gate boundary (raising either threshold removes it).
5. **No-harm is empirical.**  It held in all tested M0/learned-host cells, but it
   is not a theorem.  Heuristic post-processing has four small negative cells
   (max −0.015) and is outside the main claim.

## 8. Conclusion

Random-negative benchmarks hide a structural calibration failure that dominates
mixed-hard-negative ranking.  ASNC removes it with cross-fitted null references
and a gain gate, improving up to five hosts on the citation datasets and the
available hosts on Coauthor-CS, while leaving saturated or already-calibrated
cells exactly unchanged.  The next step is an authorized test table; the
method's value is as a safe, model-agnostic post-processor and as an audit of
what standard link-prediction evaluation conceals.

## Appendix

Full tables: `TABLES.md` (T1 main, T2 hosts, T3 ablations, T4 external, T5
mechanism, T6 CIs).  Reference checks: `HOLDOUT_REFS.json`,
`REFERENCE_TRANSFER.md`.  Audit response: `AUDIT_RESPONSE.md`.
