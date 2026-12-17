# V24 fixed mechanism-dissection protocol

CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1. Decoder source audit and symbolic derivation completed BEFORE implementing variants. CLASS_A_LINEAR_COLLAPSIBLE. No novel Innovation2 claim.

Cora/PubMed seeds0/1/2, fixed-final5, validation only. Canonical full hyperedge encoder/relation/RAW pooling and trainer unchanged. Adam canonical dataset LR, weight_decay0, same candidate/negative/feature schedule and microbatch256. Encoder/relation remain trainable exactly as canonical. No token redesign, new normalization, attention, ranking loss or rescue.

Z/RAW canonical. SHARED exact historical V22 DUP. SUM: separately trainable WZ,Wa,Wb and bias sliced from SHARED first layer, one [Z,R] input, effective first matrix [WZ,Wa+Wb]; same64/32 tail. COLLAPSED ordinary353->64->32->1 initialized with WZ and Wa+Wb, same tail. Sum has30,529 parameters; Collapsed28,481. Same initial effective function, fewer redundant variables.

DEC-WIDE:353->69->34->1,30,553 total. TWO: two independent32->4 ReLU paths, concatenate4+4, decoder329->74->28->1,30,525 total. TIED: same path module called twice, same downstream dimensions,30,393 total (0.445% below SHARED; sharing intrinsically removes132 parameters, no dummy padding). DEPTH:353->67 ReLU; concat(h1,R32) ->Linear99->31 ReLU ->Linear31->1,30,562 total. NOREUSE: same weights/dimensions/nonlinearities/count, replaces second R injection with fixed selector h1[:,:32]. This supplies a parameter-matched learned second transform of h1 without reusing R. Fixed selector adds no trainable capacity. All matched totals within0.5% of30,529. TWO does not exceed the generic capacity control. Widths selected by arithmetic before training, not validation sweeps.

Generic/structural decoder seed24002+seed; independent path1/2 seeds24003/24004+seed; tied path1 same seed. Final score head always zero-initialized as canonical. SUM/COLLAPSED initialize by literal SHARED parameter mapping. Canonical encoder and relation initialization unchanged.

SUM equivalence preflight: identical frozen actual candidate Z/R batches; direct parameter mapping; compare preactivations, logits, BCE, corresponding gradients, effective sums, Adam moments and updates over10 matched steps. Evaluate both float64 tight tolerance(1e-9 relative/absolute) and float32(tolerance1e-4 absolute/relative to accommodate reordered GEMM/Adam summation); save actual errors, no tolerance adaptation. Final zero head makes initial logits identical even for different decoders; initialization audit therefore records preactivation and relation contribution too. Separate nondegenerate-head diagnostic tests are used only for equivalence, never alter training initialization.

Independent duplicates must be BITWISE exact checkpoint/score/trajectory within each method. PubMedseed0 SHARED/SUM/TWO/DEPTH each twice. Require SHARED historical identity, and all6 Phase-A SHARED reproductions exact. SUM-v-SHARED separately reports algebraic equivalence, mapped state/score bit identity, tolerance agreement and divergence; NEVER infer hash identity from the formula. Diagnostics record optimizer treatment and weight decay0 explicitly.

All10arms ds2seed3. Successful precheck first replicates reused. Per-optimizer-step parameter/gradient/update/effective-R norms recorded and aggregated per epoch without changing gradients or optimizer steps. Train CE is canonical predictive training loss/2; validation CE remains canonical unbalanced candidate CE.

TWO survival: both datasets meanCE gain overSHARED>0,>=2/3wins; gain overDEC-WIDE andRAW>0; reportTIED necessity and MRR. DEPTH survival: sameSHAREDmean/win gate, gain overDEC-WIDE/RAW/NOREUSE>0. No promotion solely for beatingRAW. Path probes train-only, evaluated validation; injection magnitudes/hidden shifts and positive-negative comparisons descriptive only. No causal claims.

If no structural survivor: report generic capacity if DEC-WIDE matches/beatsSHARED both. Otherwise SHARED_DUP_PURE_REPARAMETERIZATION requires bit-identical mapped full-run weights, trajectories, scores and metrics. User clarification: retain the original status list; if algebraic equivalence passes but trajectories differ and no structural/capacity explanation survives, return evidence only with final_status=null and await user classification. Do not invent a scientific status or assert strict identity. Raw parameter-order hashes across SUM/SHARED are descriptive only; mapped canonical state trajectory hashes decide cross-formulation identity. No new Innovation2 claim.

If TWO and DEPTH both survive, select one by minimum dataset mean CE improvement versus SHARED, then across-dataset mean CE improvement, then mean MRR improvement, then fewer parameters. Never combine mechanisms.

Six GPU workers,2threads each;3diagnosticworkers. Historical files/caches immutable; test sealed. Stop chat after stable launch; supervisor completes all authorized reports.
