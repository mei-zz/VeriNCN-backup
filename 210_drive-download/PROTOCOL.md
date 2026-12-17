# Ten differentiated L3 hypotheses — frozen exploratory screen

Date2026-10-20. Workspace DCDLP-main. User explicitly requests ten objectively motivated enhancements, cross-agent discussion and implementation, with severe prior-art overlap excluded. This protocol is fixed before training outcomes. Ten hypotheses are not ten confirmed innovations or publication guarantees.

## Historical evidence and exclusions

OriginalL3 is retained in every model. Adaptive-lambda underperformed; SCESC failed reference coverage before training; SOC/WITNESS often matched generic controls; ROLE suffered normalization confounding and unstable long-budget MRR; learned-phi20 had real gradients but CiteSeer positiveCE worsened .161185→.489002. These facts do not prove a unique cause. Compression/interference remain hypotheses.

Remove four initial designs before training: bareMMD, plain covariance kernel, ordinarynonbacktracking2hop, and self-affinity/inverse-degree weighting. They have insufficient distinction from mature methods under the user's latest hard constraint. Also reject kernel-only L3 and ordinary attributed-modularity trace. No candidate trains those discarded designs under a new name.

## Data, host and training

Cora/PubMed/CiteSeer, existing designated split, optimizer seeds0/1/2, fixed20epochs. No new partition, test, manuscript or figures. Existing retained NCNC+R/G/P semantic fusion+originalL3 host definitions and their initialization are unchanged. All new heads zero-initialized. Same Adam groupLRs, minibatch target masking, candidate-local cache masking and fixed negative schedule as29; check all20negative hashes. Feature norms fit original training occurrence frequencies, never validation labels.

Ten candidates×9cohorts=90fits; one candidate-correspondence shuffle per candidate adds90; fourgenericcontrols×9=36. **216 new20epoch fits**, plus18reused NO_SOC/CAPACITY reference trajectories from29. All216finish before unified analysis; no mid-result candidate tuning or automatic long extension.

All fixed-feature heads2→8→1 have33parameters. COMMON_FOUR uses4→4→2→1 with33parameters and endpoint-swap output averaging; declared capacity matches but layer tensors/function classes differ. Identity metric and its shuffle/generic have8additional direction parameters (41total); use their own matched generic for attribution. Do not claim added preprocessing costs are equal.

## Exact candidate definitions

Use unit raw attributes x and training graph G. Delete candidate(u,v) first. Let Nu,Nv be remaining neighbors, m_i=unit(sum x_neighbor). Empty vectors map0. Originalr=−.5(xu−xv)·(mu−mv). Fixed sketchZ=xW16, Rademacher seed20261041, no width/seed search; originalfull-dimensionalL3 is retained.

1. **SIGNED_COORD:** e_k=−.5(xu_k−xv_k)(mu_k−mv_k); inputs[sum[e]+,sum[−e]+]. Tests whether opposite evidence cancels in the old scalar. Positive/negative splitting itself is not new.
2. **NEIGHBOR_DOMINANCE:** fu=mean_Nu sign((xv−xu)·xw),fv=mean_Nv sign((xu−xv)·xw); inputs[mean(fu,fv),abs(fu−fv)]. Ties0; empty side0. Tests support prevalence rather than magnitude/LME extremes.
3. **DIRECTION_ENERGY_RANK:** d=unit(xu−xv),Tu={d·xw:w∈Nu},Tv likewise. inputs[A=E sign(Tu−Tv), E=2E|Tu−Tv|−E|Tu−Tu'|−E|Tv−Tv'|]. EmpiricalV-statistic includes self draws; sort/prefix exact; zero if either side empty or d0. Classical rank/energy tools, but candidate-direction pair evidence differs oldLME.
4. **IDENTITY_RESIDUAL_METRIC:** fixed8coordinates use first8sketch columns×sqrt2. Shared learned unit direction a (8parameters, nonzero paired init) augments all rawcross/own innerproducts with(a·Zu)(a·projected_mv), etc. The originalraw four terms are retained, not replaced by a learned8dim encoder. Inputs are centered directional mean and absolute imbalance of augmented terms. Not a claim to originate Mahalanobis/low-rank metrics.
5. **SEMANTIC_P3:** enumerate legal simple pathsu-a-b-v, four vertices distinct. s=mean_path(xa·xb), bg=.5(mean_adjcos(u)+mean_adjcos(v)); inputs[log1p(P3)(s−bg),log1p(P3)s],0if no path. Conditional path weight versus own-edge semantic background distinguishes genericmeanpathweight; attributes/path ideas themselves mature.
6. **ENDPOINT_COV_EXCESS:** masked neighbor sketchcovariancesCu,Cv, d=unit(Zu−Zv),P=I−ddT;K=trCuCv,Korth=tr(PCuP PCvP);inputs[K−Korth,(K−Korth)/(||Cu||F||Cv||F+1e−8)]. Efficientexcess=2(Cu d)·(Cv d)−(dTCu d)(dTCv d). Emptycontext or zeroendpointdifference→0. Unlike plain covkernel, conditions the matched covariance on currentendpointdirection. Generic[K,Korth,FrobeniusScale,normalizedExcess]33parameter4-inputMLP contains the same information; no covariance-kernel priority claim. Before training, unlabeled Cora feature checks revealed the provisional absK ratio was ill-conditioned for nearly orthogonal covariance matrices(std2764). It was replaced by bounded Frobenius scaling before any neural outcomes; oldcache/source preserved.
7. **CROSS_BRANCH_EXCESS:** legalP3crossedges withta=unit(xu−xv)·xa,tb=...xb. J=E_edge[ta tb]−E_edge[ta]E_edge[tb]; inputs[J,J/sqrt(Var_edge ta Var_edge tb)],second0if degenerate. Distinct fromSEMANTIC_P3'sxa·xb by endpointdirection and actualbranchpairing. Pearson/configuration statistics mature. Generic[uncenteredproduct,marginalproduct]control; degree-preserving rewiring still required before mechanistic publication claims.
8. **LOCAL_SPAN_RIDGE16:** Pu=(I+sum_Nu ZwZwT)^−1,E_u(y)=yTPuy. inputs[mean(E_u(Zv)−E_u(Zu),E_v(Zu)−E_v(Zv)),absdifference]. Ridge1fixed; candidateedge removed via exact Sherman–Morrison. Tests cross-versus-own local reconstructability, not a claim to invent ridge/subspaces. Emptyspan=I.
9. **LOO_INFLUENCE:** for each remaining endpoint-neighbor edge, analytically recompute actual rawL3 after removing just that edge; include baseline asno-deletion option. inputs[r−min r_without,max r_without−r]. Preservesdirection of vulnerability, not a variance/LME approximation. No retraining/causal certificate. Zeroonly when no change/noneighbors; degree1removal maps emptycontext0 exactly.
10. **EGO_SUPPORT_ORGANIZATION:** for each maskedNu,center t_w=unit(xu−xv)·xw withinNu. S_u=sum_oriented_egoedges(t_a−mean)(t_b−mean)/sum_oriented_egoedges(t_a−mean)^2,0if no usableedges/variance. Inputs[mean(Su,Sv),absdifference]. Uses candidate support arrangement along internal egoedges, not just neighbor multiset; Moranstatistics mature. Coverage required; no invented topology information if constant.

## Controls, scope and feature checks

Per-candidateSHUFFLE cyclically permutes new candidate features among pairs in training-degree and rawendpointcosine bins; originalhost andL3 remain real. Train andvalidation permutations are separate and label-free. This tests candidate correspondence, not arbitrary graphrewiring or every mechanism. RawgenericCOMMON_FOUR uses originalfour terms; METRIC_GENERIC samelearneddirection and augmentedfour; COV_GENERIC[K,Korth,scale,normalizedExcess]33parameter4-inputMLP(allinputsendpointinvariant);BRIDGE_GENERIC[product,marginalproduct,varianceA,varianceB]33parameter4-inputMLP averaged over swappingvarianceA/B, with tiednormalization for thatpair. Allgenericinputscontain the candidate-specific contrast information. Rankstatistic numericaltieswithin1e−12count0; this fixes equivalentdot-product accumulation order in independenttoy calculations before training.

Check allfeaturefinite, endpointswap, exacttargetdeletion on toygraphs with triangles, zeroattributes and edgepresent/absent. Independently brute signed/rank/energy/LOO/ego/bridge values. Check positive training gradients, headinitialzero and metricgradientafter2steps. Record train/validstd, nonzero coverage andactualshufflechange. A constant/zero feature is feasibilityfailure, not a valid neuralinnovation; preserve diagnostics and mark unsupported. Do not impose an arbitrary globalcoverage threshold that confuses positive support with manynegatives.

Save5/10/20validationrawscores, sixmetrics, positive/negativeCE andheadprobes; final20model-onlycheckpoint tocontainstorage. No optimizerresume promise for these216checkpoints. Futurelong training,if authorized, starts fromfrozenrecipe initialization. Fixed20primary;bestepoch is not substituted.

## Unified decision

Report allten candidates,datasets,seeds, mean/SD, pairedwins anddifferences versus original/CAP/commonFOUR/correspondingshuffle and applicablematchedgeneric. Partialdataset/metric gains may be retained. Hits20/nearceilingHits10 and negative-dominatedCE do not alone establish a strongcontribution; show positiveCE andquerycounts. No all-dataset or significancegate.

The program records performanceleads where same metric m∈MRR/H10/AUC/AP has positivemean and≥2/3wins versus originalandCAP. A strictermatched-controllead additionally passesavailablecontrols; neither flag means noveltyproved or paperready. Candidate-specific missing controls(rewiring,egoattributeplacement,degree/coherence,unconditionedreconstruction,etc.) must still be stated. Ten-candidate selection on reusedvalidation introduces selectionbias. No freshsplitrequired or newtestauthorized. No automatic50/100/200; waitfor jointreview.

## Resources and preservation

V10016GB,40CPU;CPUfeatureprep20NUMBAthreads;max5VRAM-admittedGPUworkers,3BLASthreads each. Keep2GiB diskreserve. Split-feature compressedcaches avoid loading all30columns for eachhead. Store onlyfinal20modelcheckpoint,allscore/probesandlogs. Previous34's108checkpoints fullyhash-verified locally before deletingduplicate servercopies; datasets untouched. Originalbaseline/checkpointdependencies remain.

## Prior art and audit

Threeagents cross-reviewed and independentauditor rejectedsevereoverlaps beforeapproval. Approval means a differentiated, falsifiable experimentalhypothesis, not worldwidepriorityverified. Primary sources:LPFormer https://arxiv.org/abs/2310.11009 ; GraphSAGE https://arxiv.org/abs/1706.02216 ; LowFER https://proceedings.mlr.press/v119/amin20a.html ; attributeheuristics https://github.com/simondelarue/link-prediction-without-learning ; CRIAGE https://aclanthology.org/N19-1337/ ; ordinaryassortativityLP https://link.springer.com/article/10.1007/s13278-021-00787-3 . Tools such asReLUsplitting,rank,energy,covariance,modularity,ridge andMoran correlation are not claimednew.
