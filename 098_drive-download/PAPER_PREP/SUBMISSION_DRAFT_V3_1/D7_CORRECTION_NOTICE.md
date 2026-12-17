# D7 correction notice

**Status: resolved by exclusion from scientific interpretation.** No replacement D7 training was run.

## Intended and executed interventions

The locked protocol described D7/B10/A10 as a constant-router-context control: the six candidate-state coordinates were to be replaced by zeros before the learned router. The final campaign wrapper mapped the requested D7 label to arm A10/B10, but the patched `DSR.alpha` branch checked `CURRENT_VARIANT == 'D7'`. The worker actually set `CURRENT_VARIANT` to the executed variant label `B10`. That condition therefore did not fire. The control used the same candidate-specific context as full DSR.

## Why the arm is invalid

The result is a dispatch defect, not evidence that constant context is equivalent to candidate context. In the stored 30 validation pairs (three datasets, seeds 0–9), D2/full DSR and the intended constant-context arm have identical metric records, validation score arrays, router arrays, loss vectors, RNG/sampler/permutation traces, and checkpoint tensors. This exact equality is consistent with the source-level finding that both arms ran the same candidate-dependent computation. It cannot establish the effect of the intended intervention.

## Withdrawn interpretations

- Do not treat the affected arm as a constant-context control.
- Withdraw any D2-versus-constant-context comparison or claim about the necessity or irrelevance of candidate conditioning.
- Do not cite the equality of these runs as mechanism evidence.
- Keep DSR routing mechanism status unresolved. The other audited controls remain available within their stated scope.

## Record preservation

All historical run manifests, checkpoints, score arrays, ledger rows, and original V3 files remain unchanged. V3.1 excludes the invalid arm from the DSR ablation table and Figure 5 source/rendering. The source-level findings and exact pairwise artifact evidence are retained in `PAPER_PREP/V3_REVIEWER_AUDIT/DSR_D7_ROOT_CAUSE_AUDIT.md` and its immutable artifact audit. No model evaluation, training, or test access was performed for this correction.

