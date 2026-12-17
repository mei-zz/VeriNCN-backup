# Response-Graph CiteSeer fixed100 first-stage execution

User authorized implementation2026-10-21 after three-agent discussion. Implements archive39 NEXT_EXPERIMENT_PROPOSAL, not another candidate search. Four arms M0/RG/RAW_G/RESP_SET, seeds0/1/2,100epochs from paired initialization,12fits. Only CiteSeer first stage; no automatic collab even after positive results. No new split, test, figures or manuscript.

## Host and architecture

Reuse historical c.make('citeseer',seed,'NO_SOC') host, verify original reference initial hashes and input hashes, then remove outer Context33parameter additiveL3 by retaining Context.base=DSR. I1/I2 remain structurally unchanged; gate still has originalr. Rebuild same2groupAdam at existing rates and keep optimizerbatch/negative schedule. M0 is stripped host,1748parameters overNCNC. New arms add1169,2917total overNCNC. All shared host weights train jointly as before.

Tokens six: analytic candidate-masked single-neighbor Δq/Δb,log1p masked endpointdegree,log1p witnessdegree,commonflag,endpoint coherence(norm masked normalized-attribute sum / degree). RAW replaces firsttwo with witness cross/own attribute cosines. Δr is theirdifference, not independent extra information. All units/masking and empty-zero rules mirror legacy LOO. Norms weighted by training event occurrences and frozen candidate frequencies, never validation labels. Each common witness is two events. Same-side true neighbor-ego edges and cross-side shared-witness identity edges define two message types; no numericnodeIDfeature, no truncation/cap.

6→16 ReLU=112parameters; three bias-free16×16 maps+selfsharedbias16=784; symmetric readoutconcat(endpointmean sum,absdiff),32→8→1=273; total1169. Last layerzero, headseed20261061+trainingseed inside fork_rng, all three newheads exact initializationmatch. Endpointside onlygroups/pools, notnumeric input. ReLU single message layer, no dropout, no novelGNNlayerclaim.

RG: mean ego messages, identity counterpart messages. RAW_G: same topology/head, raw cosines. RESP_SET: same tokens/head, ego messages replaced by own-endpoint all-event mean; identity messages replaced forcommon events by allcommon-event mean within candidate,exclusive0. Same metadata/mask/readout, no real topology or pairIDinformation. M0 smaller normal removalablation, not equal capacity. OriginalL3 is reference, not hardpromotiongate.

## Data/cache and arithmetic

Existing FINAL training/validation candidate keys only,377857train/4766validation unique candidates. CPU computes exact untruncated ragged eventCSR and8featurecols(6response and2raw). Cache tensors/pointers nonpersistent, not serialized withweights. GPU dynamic gathers selected candidate events/ego neighbors; node means use index_add, no densecandidate×globalgraph adjacency. Decoderchunks256 preserve originalhostoptimizerbatch/step count and masking. Save shapes,graphs,hashes and finitechecks. Floatingpointscatter kernels may differ in lastbits; do not claimbitwise identicaltraining from differentfunctions.

Independent randomtoy dense enumeration checks Δq/Δb,maskeddegree/coherence,all egoedges andidentity counterpart. Real all-candidate newΔr extrema mustagree with legacyLOO to2e−5. Four2-step real gradient smokes each include completevalidation; encodergrad expectedzero atfirststepzerohead butnonzero bysecond. Exact1169count,pre-strip/post-stripinitialhashandshareddatasourcesrecorded. Resourceprofile ofallarms occursbeforetrainingqueue.

## Budget, metrics and storage

100fixed epochs; unchanged old100negative trace asserted each epoch. Same originalNCNC optimizers/LRs/batch. Save5/10/20/…/100 validation sixmetrics(MRR/AP/AUC/CE/Hits10/Hits20),rawscores,branchprobes,per-epoch loss/gradients/negative andRNGhashes;finalmodel-only100weights. Noearlycheckpointselectionorrescuetuning. Fixed50–100tail computed perseedduringanalysis,not treated as independent replicates.

Reuse existingNCNC/BUDDY100 and originalL3 references,do not retrain. GO can be scoped usefulmetricgainvsM0/externalwitha specificRAW/SETcomparison,notallmetrics/datasets mandatory. IfonlyexternalpassedbutM0stronger,retaincompetitivesystemwithoutnewcomponentclaim. IfRAWorSETmatch,scopeproposedresponse/relationshipmechanismaccordingly. Allnegativeoutcomesreported. Reusedvalidationselectionbiasdisclosed.

Server10.16.126.245,mei_env,V10016GB,3CPUthreads/trainingworker,20NUMBApreprocessingthreads. Admittedworkers=min(6,floor(12000/(largest_smoke_peak_MiB+512))),atleast1,largestmust<2800;remainingGPU>4000MiBbeforelaunch,7secondstagger. This profiles graph model instead of inheriting scalarheadparallelism. OOMonce: drainactiveworkers, preservefailedattempt,restartfailedfromsameinitatmax2concurrency; no layer/batch/LR/chunkchange. Othererrorsstopqueue.2GiBdiskreserve enforced. Foregroundendsafterstablebackgroundtraining,no longmonitor.

## Prior art and scope

SEAL/localGNN,LPFormer,candidate-neighborimportanceIGLP,NORAdeletioninfluence,PREM-SEALmulti-viewperturbationareknownpriorart. Three-agent targetedIGLPsearchfoundreadableofficialabstract/introductionbutfulltext403andnoverifiedofficialpreprint/code;analyticΔq/Δb eventgraphnotfoundinthesectionsavailable,notexcludedinthefullmethod. NoveltyUNRESOLVED,no worldfirst/causal/nativehypergraphclaim. PREM-SEALusesmultipledeletedviews+frozenSEALembeddings,hereanalyticresponses+oneeventgraphisoperationaldifferenceonly. Exploratorytrainingauthorized,publicationpriorityunproven.

Space:beforedeploymentarchivedtask37final243weightduplicateswereSHA256verifiedagainstlocalarchive37andonlythenremovedserver-side,freeing877246935bytes. Datasets,source,featuredependenciesandalllocalweightsretained; STORAGE_RELEASE.json andbackupmanifestavailable. Oldsource/historicalresultfilesnotchanged.
