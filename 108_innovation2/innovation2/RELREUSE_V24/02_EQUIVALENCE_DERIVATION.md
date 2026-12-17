# Exact source-specific equivalence

Let tail(t)=Linear32to1(ReLU(Linear64to32(ReLU(t)))) and B0 be the frozen baseline logit. Historical shared duplicate is:

score = B0 + tail(W_Z Z + W_1 R + W_2 R + b).

SUM-PARAM is:

score = B0 + tail(W_Z Z + (W_a+W_b)R + b), with W_a=W_1 and W_b=W_2.

COLLAPSED replaces the two blocks with W=W_1+W_2, giving the same initial function and effective function family with2,048 fewer parameters. No nonlinearity/stateful operation intervenes before merging; first non-collapsible operation is the single ReLU after the combined preactivation, applied identically in all mapped models.

With the same Adam hyperparameters, zero weight decay and mapped per-element moment states, SUM-PARAM and SHARED-DUP have the same real-arithmetic gradients and optimizer dynamics. Each redundant block receives the SAME gradient. COLLAPSED's ONE parameter receives that gradient once; its Adam step is not the sum of two independent Adam steps. It therefore need not follow the same optimization dynamics even though its function family and initial function match.

Implementation must form W_eff=W_a+W_b and consume R once, rather than disguising [R,R] concatenation. Separate matmul/summed-weight GEMM versus concatenated-input GEMM can change floating summation order in float32. The mapped ten-step test will report logit/loss/gradient/effective-weight/moment discrepancies with explicit tolerances. Full-run hash equality is a distinct, stronger observation and will NEVER be inferred merely from algebraic equivalence or close metrics.
