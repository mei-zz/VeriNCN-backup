# V23 GSIR amended preregistration

Canonical protocol: CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1.

Validation only: Cora/PubMed seeds0/1/2, fixed-final5 epochs. Arms: Z, RAW, SHARED-DUP, INDEP-DUP, WIDE, EVEN, GSIR, COORDSWAP. Target masking, full hyperedge encoder, RAW features/MLP, canonical pooling, Z, optimizer, BCE, LR, batch/microbatch, negative schedules and cached candidate ordering are unchanged. No endpoint removal except literal historical V22 code reproduction in SHARED-DUP; no new context method.

Ordered inputs [x,y,x-y,x*y], one shared psi for both orientations. even=(gxy+gyx)/2, odd=abs(gxy-gyx)/2. GSIR pools [mean_even,max_even,mean_odd,max_odd], added32d. EVEN pools16d even mean/max, added32d. INDEP-DUP added32d and WIDE added28d. Extended decoder preserves canonical first353 weights/bias and remaining layers; initialization21002+seed. Extra encoder stream23002+seed. Canonical encoder/relation seed streams stay fixed.

COORDSWAP uses a SHA256(dataset,seed,sorted candidate endpoints) derived RandomState to generate a fixed per-candidate (interaction count,16) bit mask; token index determines its row. First coordinate always unswapped, last swapped; middle14 random. Only new ordered branch receives swapped x/y; RAW uses original tokens. Cached masks assert candidate interaction count remains constant. No label or epoch enters the mask.

Mandatory precheck PubMedseed0 SHARED-DUP/INDEP-DUP/GSIR/COORDSWAP each twice independently. Six GPU workers (two threads each), eight queued runs. Require exact weights/checkpoint, prediction vector, every-step training trajectory and cached source schedules. Require SHARED-DUP historical reproduction before Phase A. Successful first replicates reused. Full Phase A all8arms on ds2/seeds3, no test or tuning.

Full GSIR structural gates: both datasets positive meanDeltaCEvsRAW and>=2/3CEwins; meanDeltaCEvsINDEP-DUP,WIDE,COORDSWAP>0. SHARED-DUP comparison is reported and used for amended explanation. If FULL beats EVEN meanCE on both, odd channel supported. Otherwise EVEN may survive only if its own RAW/win/capacity gates pass BOTH datasets; only then run EVEN-COORDSWAP ds2seeds3,5epochs to decide global pairing. No unnecessary expansion.

Diagnostics: INDEP token/pooled cosine, cross covariance/correlation, train-only linear probe R2 predicting branch2 from1; GSIR even/odd cosine and norm ratio. Label-free deterministic samples (<=512 tokens per split/seed) compare concatenated pairs, symmetric RAW inputs and GSIR token distances, nearest-neighbor exact/near collision rate, Spearman pairwise distance rank correlations. Near collision defined relative to each representation's median nonzero pair distance (1e-3). No primary gate depends on diagnostics, no claim of information-theoretic loss or real exact collisions from synthetic proof.

No historical changes. Test sealed. Supervisor writes all decisions/reports and stops. Chat stops when server training is healthy.
