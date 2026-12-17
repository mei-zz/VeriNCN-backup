# SOC_ATTRIBUTION100_20261020 — finite paper-convergence experiment

## Decision and scope

Three delegated reviewers agree that the next highest-value investment is fixed100-epoch SOC attribution, not another L2 gate variant, another algorithm search, or more external models before understanding the current gains. External competitiveness of the full system is already supported in the three citation networks. L2 already has ten-seed and branch-removal evidence. The unresolved question is how much the new33parameter SOC supplement contributes and whether its signed second-order construction is preferable to known strong alternatives.

New arms: NO_SOC, CAPACITY, SHUFFLED_AXES, FOUR_MOMENT_MLP, VARIANCE_MAG. Four existing datasets: Cora/PubMed/CiteSeer/ogbl-collab. Paired seeds0,1,2. Fixed100epochs. **60 new fits plus12 immutable SOC reference fits reused from SOC_EXTERNAL_LONG100_20261020;72 total records.** No reference retraining, no adaptive extra variants, no new split, no test, no figures, no manuscript changes.

## Frozen scientific comparisons

- NO_SOC: retained NCNC+R-HSPE+semantic-guided R/G/P fusion+original[c,r]L3. Remove only the new SOC33parameter residual. It has33 fewer parameters, with no dummy compensation.
- CAPACITY: same33parameter 2→8→1 zero-output-initialized residual head as SOC, fed the original training-normalized[c,r]. Citation data use the active Context store's base.values (already2columns); collab uses the original Proposed.values[:,27:29]. Do not confuse these layouts.
- SHUFFLED_AXES: the exact previously defined fixed covariance-coordinate permutation with original endpoint queries. Preserve the raw covariance spectrum but alter semantic axis alignment. This is **not candidate-correspondence shuffling** and must not be described as such. Each arm uses its own training normalization, unchanged from experiment27's definition.
- FOUR_MOMENT_MLP: raw[a,b,c,d], the four endpoint/covariance projection variances underlying SOC. A4→4→2→1 head has33parameters. Average predictions of[a,b,c,d] and[b,a,d,c]. Fit training-weighted means and second moments; tie both within(0,1) and(2,3) before computing SD. Different layer shapes prevent tensorwise head initialization matching with the2dimensional heads; the exact host initialization and total trainable capacity remain matched.
- VARIANCE_MAG: [log1p(raw4+raw5),log1p(abs(raw4−raw5))], where raw4/raw5 are projection variances of(xu−xv) in the two target-deleted neighborhoods. Same33parameter2→8→1head. Distinguishes generic dispersion information from the signed cross/self construction.

FOUR and VAR are included because they previously exhibited positive signals in experiment27; omitting them would leave known strong explanations untested. These are fixed controls, not new algorithm candidates to tune.

All supplemental heads use fork_rng, manual_seed(20261023+seed), and a zero-initialized final Linear. Same-shaped2dimensional heads must match the SOC initial head hash. Actual nonzero-head endpoint-swap checks are performed so that zero initial predictions do not conceal symmetry errors. NO_SOC does not call its original L3 delta a SOC probe.

## Protocol reuse and comparability

Reuse SOC_EXTERNAL_LONG100_20261020/runner.py schedule, evaluate, save_checkpoint, the existing exact moment caches, and original author host factories. Do not change that source or historical results. Every arm starts from the full retained host; none silently falls back to bare NCNC. Check parameter totals against the reused SOC reference: same total for four33parameter controls, minus33 for NO_SOC. Check citation full-host initial hash and collab NCNC initial hash against the reference. Input hashes and every training-negative hash must equal the corresponding reference.

Citation negatives epochs1–20 equal the frozen BUDGET20 schedule;21–100 draw uniformly with replacement from the same canonical training-negative pool and same deterministic RNG as experiment28. Collab uses the same seed-specific fixed training-nonedge arrays all100epochs. This is a frozen-candidate-population budget study, not native fresh graph-wide resampling. No validation negatives serve as training inputs, and no held-out labels are consulted to design or filter structural features. Potential latent false negatives remain a limitation.

Use the same existing splits, train-only graph, NCNC batch-positive masking, and candidate-local target deletion in auxiliary features. No year filtering or validation-edge-as-input change. Optimization/lr/batch/masking/precision and checkpoint grid match the reference. These common-protocol adaptations are distinct from a full author leaderboard reproduction.

## Outcomes and interpretation fixed before training

Primary: fixed100epoch MRR on Cora/PubMed/CiteSeer; strict OGB Hits@50 on collab. Secondary: CE,AUC,AP,Hits@10/20 and collab shared-poolMRR/Hits@100. Save all per-seed values and paired differences. Report best-validation over the identical5/10/20/30/40/50/60/70/80/90/100grid separately; never substitute it for the fixed100 primary result.

- Useful scoped component signal: positive mean SOC−NO_SOC on a predeclared relevant metric with at least2/3 paired wins. This can retain a specific dataset/metric contribution; universal wins or significance are not required.
- Capacity/coordinate/signed-design explanations are assessed separately against CAPACITY/SHUFFLED_AXES/FOUR/VAR, on the same dataset and metric. Do not combine successes on unrelated metrics into a single established mechanism claim.
- If FOUR is competitive, preserve evidence for second-order information but do not claim the specific hand-designed contrast is necessary. If VAR is competitive, preserve generic dispersion as an explanation.
- If NO_SOC matches, preserve the full-system external results and original L3 evidence, but treat SOC as an optional/exploratory supplement. No rescue tuning or new candidate follows automatically.
- A failed mechanism control narrows interpretation; it does not erase useful observed performance. An external-system win alone does not establish independent SOC causality or novelty.

## Saved evidence

All11validation score snapshots,20/50/100recovery checkpoints, best-validation weights, per-epoch loss/steps/lr/timing, last-batch gradient L2 (not epoch-average), RNG and training-negative hashes. Save control-normalization metadata; cache raw moments are reused read-only. New-head probes save normalized input, output, parameter norm, a fixed positive prefix and fixed negative prefix. Preserve low-degree groups using unmasked train-graph minimum endpoint degree<4. Save seen-training-pair/not-seen validation groups on collab; these are descriptive diagnostics for temporal repeated collaborations, not new splits or selection criteria. Reference scores can be grouped by identical rules during final analysis without new inference.

## Resources and stop boundary

Run10.16.126.245,mei_env. Local Git identity plus remote path/layout/source hashes, with remote no.git disclosed. Up to4workers, at most2collab, free-VRAM admission and15second startup staggering. Exact controls reuse existing features; no dimensional approximation. Based on actual experiment28 SOC file sizes, five arms project about1.73GB outputs, plus small metadata/probes; initial free6.3GiB is sufficient with2GiBreserve. No deletion is needed.

After ten real gradient smokes and observed advancing detached training, stop foreground monitoring per user request. The finite controller writes numeric summaries of all72records and stops after60newfits. No test, new algorithm, manuscript edit or figure is automatically authorized by completion.

Budget references are inherited unchanged from experiment28: NCNC official README100epoch commands https://github.com/GraphPKU/NeuralCommonNeighbor/blob/main/README.md ; BUDDY official runner100epoch default https://github.com/melifluos/subgraph-sketching/blob/main/src/runners/run.py . This task uses three paired optimization seeds, not a ten-repeat leaderboard claim.
