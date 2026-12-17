# Ten audited L3 candidates: fixed100-epoch all-candidate evaluation

Date2026-10-21. User explicitly overrides the previous20-only stopping rule: all10candidatedefinitions must be compared at100epochs. This is a fixed user-selected budget, not a claim that every paper requires100epochs.

## Immutable methods and scope

Parent L3_TEN_CANDIDATES_20261020 completed216/21620epochfits. Preserve those complete records. No candidate is pruned or selected for this100epoch matrix on its20epoch result. Severe-overlap designs rejected in parent remain excluded; no new methods or hyperparameters introduced.

Feature_ops is byte-identical to the parent. Same10definitions,3datasets(Cora/PubMed/CiteSeer),3pairedseeds0/1/2,10correspondence-shuffle arms,4genericcontrols.216new100epochtrajectories=90candidate+90shuffle+36generic;18NO_SOC/CAPACITY100references reused from29. Fixed100primary,20intermediate and allprespecifiedgrid scores reported separately. No test, freshsplit, figures or manuscript changes.

## Initialization, schedule and model fairness

All216train from the exact paired initialization for100epochs. Parent20weights are model-only(noAdam/RNG), so they are not resumed and no exact20→100continuation is claimed. Sameoptimizergroups/LRs,batchsize,targetmasking,caches,normalization,hostarchitecture andnegative schedule. Verify each100negativehash against existing100reference. No rank/LR/depth/temperature sweep and no earlycandidatepruning.

OriginalL1/L2/L3definitions remain unchanged in their original files. They train jointly in these copied hosts. Allfixedfeatureheadshave33parameters;identitymetric andmatchedgeneric/shuffle have8extra directionparams,41total. Same information-generic controls remain asparent; equalparametercount does not imply identical headshape orfunctionclass.

## Evaluation and reporting

Prespecifiedepochs5,10,20,30,40,50,60,70,80,90,100. Saveallvalidation scores,6metrics,pairedvalues,positive/negativeCE,branchprobes,trainingloss/gradient andnegative/RNGhashes. Save final100model-onlycheckpoint; no optimizerresume guarantee. Fixed100final MRRprimary; secondaryH10/H20/AUC/AP/CE andscopedpositives retained. No silentbestepoch/seedselection. All216finish, thenunifiedreview generates CSV/JSON/Markdown numericresults. Selectionamong10candidates onreusedvalidation is exploratory, not blindconfirmation ornoveltyproof.

Subsequent newtest scoring requires explicit bounded authorization. No automaticnewcandidate or furtherbudgetafter100.

## Cache, identity and resources

Reuseparent feature caches through per-dataset symlinks; record source/cachefilehashes. Do not refit featuretransforms or validationstatistics. Parent17gradient/84toychecks already establish allmethodinterfaces; repeat7representative realgradientchecks ofnew100runner andallheadfamilies beforequeue.

Use10.16.126.245/mei_env,V10016GB,40CPU. Atmost10workers, atmost6PubMedworkers, adaptivefreeVRAMadmission(>2800MiBforPubMed,>1500forcitation smalljobs),3BLASthreadsperworker,staggeredstartup. Concurrency follows observed resources, not a requirement to run10highmemoryprocesses simultaneously.2GiBfilesystemreserve. Nootherworkspace orconnector.

Beforelaunch, parent216final20weights andallresultlogs/scores are locally archived; SHA256 ofeachcheckpoint verifiedagainstremote beforedeletingonlyserverduplicateweights. Parentcache/datasets/source/metrics kept. New216final100weights andscores estimatedabout1GiB;reservecheckedperadmission. Do not delete activeparentcachedependencies.

LocalGitroot DCDLP-main+remoteprojectlayout/path/sourcehash verification is the previously authorized workspace procedure; remote runtimehasno.git. Authentication read only forSSH, no credentialoutput.

Mainforeground stops once detached training has passedpreflight andactualepochsadvance. Backgroundcontroller finishesall10methods/controlmatrix andunifiedanalysis automatically; userrequestsretrievallater.
