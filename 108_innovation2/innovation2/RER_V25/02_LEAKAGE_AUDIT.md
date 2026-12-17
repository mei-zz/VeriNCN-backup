# V25 leakage audit

Inputs restricted to canonical x/train/valid_pos/valid_neg; never read test. Training structure/normalization/projection/negative caches are immutable. Memberships first apply exact canonical training-visible target masking; replacement then operates on those local sets. Train-edge membership detection is structural, not target-label branching. Identical computation for all positive/negative candidates. Counterpart identity is already known input; labels are only consumed by unchanged trainer/evaluator and descriptive final validation population diagnostics.

Shuffle donors are other unlabeled candidates from the same dataset, seed and split. Training donor pool comprises the frozen5 training schedules; validation uses validation candidates only. Fixed node incidence degree bins: floor(log2(max(degree,1))) clipped at3; additionally training-node incidence-count quartiles where available. Matching does not use positive/negative labels. Original Z/RAW/contexts/counts remain untouched; only virtual substitution endpoint changes. Virtual descriptors are local auxiliary caches and never registered as global hyperedges.

Node attributes reconstruct with original4 BLAS threads and require bit-exact projected-node hash and all original raw descriptors. Set memberships sorted/unique, actual cardinality used. Test sealed; no validation-based tuning.
