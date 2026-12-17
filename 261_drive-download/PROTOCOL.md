# Link-MoE direct routing comparison — frozen protocol

Date: 2026-10-18. Status: validation-only; no test; no new split.

## Why this experiment

Link-MoE (Ma et al., NeurIPS 2024) is the closest prior art for I2: it uses a
pair-conditioned gate over multiple link predictors. The defensible I2 question
is therefore not "is candidate routing new?" (it is not), but:

> Under the same frozen NCNC host, the same frozen R/G/P experts and the same
> training candidates, does DSR's jointly trained 6-coordinate router beat a
> Link-MoE-style candidate gate? And does DSR's router add anything over a
> post-hoc gate trained on the same frozen experts?

A full Link-MoE reproduction (10 base experts + HeaRT scores + OGB protocol)
would not answer this question cleanly and is not feasible on the current
server. This experiment is a **router swap**, not a full Link-MoE baseline.

## Frozen base model

- Host: NCNC.
- Experts: frozen R-HSPE, GRAPH and PBD residuals (75 parameters each).
- Base checkpoint: BUDGET20 20-epoch `B3` (`NCNC + DSR router`, no context head),
  canonical split, fixed final checkpoint.
- The host and all three experts are frozen. Only the routing weights are
  trained in the new arms.
- DSR_JOINT is the checkpoint's existing joint router score; no retraining.

## Arms

| Arm | Routing | Parameters | Source |
|---|---|---|---|
| HOST | none | 0 | host logit |
| DSR_JOINT | DSR 6-coordinate router, jointly trained | 83 | frozen B3 checkpoint |
| FIXED | equal 1/3 weights | 0 | post-hoc |
| GLOBAL | three global logits | 3 | post-hoc |
| DSR_POSTHOC | same 6→8→3 router as DSR | 83 | post-hoc, frozen experts |
| LM_GATE_S | Link-MoE-style two-encoder gate, hidden 4 | ~180 | post-hoc, frozen experts |
| LM_GATE_W | Link-MoE-style two-encoder gate, hidden 16 | ~1,500 | post-hoc, frozen experts |

Primary contrasts: `LM_GATE_W − DSR_JOINT`, `LM_GATE_S − DSR_POSTHOC`,
`DSR_POSTHOC − FIXED`, `LM_GATE_S − FIXED`, `DSR_JOINT − FIXED`.

## Gate inputs

Link-MoE uses pair features plus structural heuristics. This experiment uses a
compact, capacity-controlled adaptation:

- Pair-feature branch: dot product, cosine, L1, L2, product mean/std/max/min,
  nonzero overlap and Jaccard of the two endpoint feature vectors. The full
  high-dimensional product is not used; this keeps the gate small enough to
  compare against DSR's 83-parameter router.
- Structural branch: actual CN, AA, RA, target-masked endpoint degrees, degree
  sum/difference, P3, P4, R-token count, support, and a shortest-path proxy
  (2 if CN>0, 3 if P3>0, 4 if P4>0, else 5). Katz and PPR are not included;
  this is a deliberate feasibility adaptation, not a full Link-MoE input set.
- `DSR_POSTHOC` uses the exact six normalized DSR context coordinates.
- All gate inputs are standardized on the gate-training split only.

## Gate training

- Positives: unique undirected canonical training edges.
- Negatives: unique undirected candidates from the first frozen 5-epoch negative
  schedule (`negatives_seed0.npy[0]`, 2×train negatives). The same fixed pool is
  used for every seed and every arm.
- Split: 90% gate-train / 10% gate-val, stratified by label, fixed by a
  deterministic permutation; gate-val is used only for early stopping.
- Loss: BCE(pos) + 10·BCE(neg), matching Link-MoE's asymmetric negative weight.
- Balanced positive/negative batches, Adam lr 1e-3, weight decay 0, batch 2048,
  max 300 epochs, early-stopping patience 30.
- The last score layer is zero-initialized, so every gate starts at fixed 1/3
  fusion. Gate initialization seed is fixed per dataset/seed/arm.
- No validation labels are used for gate training or early stopping.

## Evaluation

- Canonical validation candidates (1 positive + 20 fixed negatives).
- MRR primary; Hits@10/20, CE, AUC, AP secondary.
- Ten base seeds; paired seed-level sign-flip tests and Holm correction across
  the predeclared contrasts. Query-level paired bootstrap is descriptive.
- Gate diagnostics: mean max weight, weight std across candidates, entropy.

## Boundaries

- Validation only; `test_accessed=false`; no new split.
- The base model is the 20-epoch fixed-candidate-pool B3 checkpoint, not native
  20-epoch resampling.
- The gate is post-hoc over frozen experts; DSR_JOINT was trained jointly. A
  difference between them is not a pure architecture effect.
- The pair-feature summary and missing Katz/PPR make this a router-swap
  feasibility comparison, not an official Link-MoE reproduction.
- If LM_GATE matches or beats DSR_JOINT, I2 cannot claim a general routing
  advantage over Link-MoE; I2 should be written as a specific residual fusion
  architecture. If DSR_JOINT wins, the advantage is specific to this frozen
  implementation and still not a novelty claim over Link-MoE.
