# MEMBER_K: role-conditioned member add-back

Authorized2026-10-22 after multi-agent discussion47. Fixed implementation of the proposed four-arm experiment, no new variants or test access.

## Arms and semantic scope

Use the frozen46 four response-sign roles and existing candidate-masked unit-attribute graph. For endpoint i and other endpoint j:

F(z)=(0.5 x_j·z/||z||,0.5 x_i·z/||z||), F(0)=0.
S=sum of masked neighbors; C=role of w; R=S−sum(C); d_w=F(S)−F(S−x_w).
K_w=F(R+x_w)−F(R)−d_w.

- MEMBER_K: proper groups of at least3 use signed two-channel K.
- MEMBER_PERM: jointly permute the Kq/Kb pair among members of the same endpoint and role, using fixed candidate/endpoint/role seed20261091; retain original six columns, role membership and K multiset.
- SAME_ROLE_SIZE: eligible groups use log1p(|C|), |C|/masked_degree.
- REMAINDER_COS: eligible groups use cos(x_j,R),cos(x_i,R).

All arms: singleton/full groups remain raw zero; proper groups of size2 retain exactly the same original J fallback. A nearzero remainder follows F(0)=0 and is reported separately. SIZE is therefore a role-size substitution with old-J fallback, not a pure size model. Ordinary remainder cosine is not all sufficient geometric information for exact K reconstruction; no claim of excluding every geometry-based explanation.

## Exact reuse and capacity

Reuse stage45 event order, target masking and original six channels. Reuse stage46 Head class directly:8→16 plus the same set update and symmetric output,1201 parameters. The first6 input weights and all other weights retain exact old initialization; last2 columns zero at formal initialization. All new arms share host and head hashes per seed, same optimizer/LR/batch/negative schedule and budget. I1/I2 frozen definitions and historical results unchanged.

Two extra channels are normalized by training-event occurrence frequency for the corresponding seed, over the same complete training population as46. Validation never fits normalization. MEMBER_PERM uses MEMBER_K's identical moments; verify within1e−9. All arms use the same raw masks and fallback semantics; record standardized raw-zero constants since zero before normalization is not necessarily zero afterward. No new piecewise normalization introduced.

## Budget and reporting

Cora/PubMed ×4 arms×seeds0,1,2×100 epochs =24 fits. Primary fixed final epoch100; observe5,10,20,...100 without selecting best checkpoint. Reuse existing46 COALITION/FULL_EVENT/ROLE_MEAN and45 RESP/RAW/M0 and matched external100-epoch references. New candidate results do not inherit unrun datasets from older versions.

AP/AUC are the predeclared focus. Report MRR,Hits10,Hits20,CE, meanTPR overFPR[0,.01], empirical recall atFPR<=.01 and fixeddegree<4 query groups, all seeds and adverse comparisons. Useful scoped gain can be retained; no universal metric/dataset or new significance gate. If within-role permutation is equally effective, retain any distributional benefit without claiming member correspondence necessary. If size/cosine reproduces benefit, narrow explanation; no automatic rescue sweep.

Raw scores, final weights, loss/negative/RNG traces, intermediate metrics, diagnostics, gradients, time and peak memory saved. No test, no new partition, no figures or manuscript changes.

## Required startup checks

Independent direct-vector toy enumeration, target-edge removal invariance, endpoint swap, size2 K=J, singleton/full zero, control values and K multiset preservation. Real training-only power sample checks a nonzero auxiliary/output head can distinguish corresponding versus permuted K; diagnostic head edits are in a forked RNG and discarded. All eight dataset-arm smokes use two steps plus a full validation pass, gradients and nonzero-head swap. Formal models start from original initialization.

## Runtime and recovery

10.16.126.245; /home/ubuntu/DCDLP-main; mei_env. New folder L3_MEMBER_CONDITIONAL100_20261022. CPU-parallel preprocessing. Initial observed root free17GiB, RAM available~112GiB, GPU idleV10016GiB. No cleanup required. Controller reserves6GiB before preparation,4GiB while fitting, measured-smoke GPU budget+context overhead,1600MiB GPU reserve and at most4 workers.

First recognized OOM: preserve failed attempt, drain workers, restart that fit from the same scientific initialization with one worker, unchanged model/batch/LR/sampler. Other failures recorded rather than silently omitted. Foreground ends once actual training progress and healthy resources are verified, no long monitoring.
