# Implicit R-HSPE pooling feasibility gate

This isolated implementation leaves frozen R-HSPE and DSR source untouched. It
evaluates an alternative computation of the same mean/max ReLU pooling, rather
than a new predictive feature. No optimizer training or test access occurs.

For fixed endpoint ranks a,b, the active frozen descriptor is
[a+b, |a-b|, ab, 0, 0, 0]. Each of eight hidden neurons has four relevant
parameters (three weights and bias). On b<=a its preactivation is
(w1-w2+w3*a)*b+(w1+w2)*a+bias; on b>a it is
(w1+w2+w3*a)*b+(w1-w2)*a+bias. The active interval in each segment is found by
binary searching the preactivation itself. Prefix weighted counts and sums
produce mean activations and parameter derivatives without Cartesian tokens.
Endpoint values determine the maximum. Its derivative averages feature vectors
over every original maximizing token, retaining rank multiplicity. The zero
ReLU derivative is zero. A candidate pools a union of support-specific products;
global maximum ties are weighted by original token multiplicity across supports.

Input ranks are fixed discrete empirical CDF values, not trainable parameters.
Weight-gradient equivalence is checked against explicit torch ReLU/amax in
float64 and float32, including duplicate ranks, zero preactivations, constant
neurons, absolute-value kinks, ties, and empty products. Forward floating-point
summation order changes; bitwise training trajectory identity is not claimed.

Four methods: full vectorized Cartesian, bounded 64-row chunked Cartesian,
explicit unique-value Cartesian with multiplicities, and prefix range. Each
timing includes forward and parameter backward; range timing includes sort and
unique. CUDA synchronization encloses timed regions. CUDA peak allocated bytes
include resident input tensors; they are not total process memory.

Synthetic sizes: 8,32,128,512 per side, with continuous or 16-bin ranks. Real
fixed sampled populations: train positives, validation positives, validation
negatives, chosen independently of labels/scores. Training target edges are
masked before hyperedge-size ranks; validation has no target edge in the visible
training graph. The input archive must contain exactly x/train/valid_pos/valid_neg.
Ranks are reconstructed from train-star incidence and training empirical CDF.
No Cartesian pair list is constructed during this reconstruction. Construction
time and stored rank bytes are reported. Real timings cover support kernels and
full candidate pooled hidden outputs, not the entire NCNC+DSR training step.

Gate: correctness must pass. An efficiency contribution additionally requires
real-distribution benefit against the fastest of all three explicit baselines,
not merely against the slowest naive method. Small-support overhead or unique
rank compression may defeat range; preserve and report that result. An eventual
whole-pipeline integration is justified only after this gate. No rescue tuning,
algorithm variants, or accuracy-gain claims from this computation experiment.

Run from project root:

    python PAPER_FAST_TRACK_20261016/implicit_pool/run.py --device cuda --input-dir PAPER_FAST_TRACK_20261016/common_inputs --cases 30 --repeats 3 --real-candidates 32 --max-real-supports 16

Output STATUS.json/RESULTS.json are replaced atomically; a failed run records
the complete traceback. Source data construction memory is described by rank
bytes, not asserted to equal Python process peak RAM.
