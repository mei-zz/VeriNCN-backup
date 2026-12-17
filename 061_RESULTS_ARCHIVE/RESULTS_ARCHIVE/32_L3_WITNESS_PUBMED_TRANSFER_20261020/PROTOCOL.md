# Fixed PubMed validation transfer — frozen before execution

TaskL3_WITNESS_PUBMED_TRANSFER_20261020. User explicitly approved the next previously proposed step: WITNESS andFOUR_LME, PubMed,seeds0/1/2,fixed100epochs,6newtrainingtrajectories. Reuse experiment29 NO_SOC/CAPACITY100 references6; optionally show existingSOC/NCNC/BUDDY100 records9 as historical common-protocol context. Do not retrain references.

## Frozen method

Exactly reuse experiment30 features/predictor/train/schedule/evaluation implementation. A new wrapper redirects HERE/output/cache paths only and restricts activearms/dataset. It does not change old sources. WITNESS uses [(du+dv)/2,abs(du-dv)] withdu=Fu(v)−Fu(u),dv=Fv(u)−Fv(v),Fi(t)=tau logmeanexp(unit raw attribute neighbor dotproducts/tau). Full target-deleted training neighborhoods; emptyFi=0, single-neighbor equalslinear. Keep originalR-HSPE,semantic-guidedfusionandoriginalL3host. Newheads33parameters,zerooutputinit;FOUR_LMEusesfourabsoluteevidencevalueswith33parameter4→4→2→1symmetricMLP,tiednormalization.

Temperature is the same fixed algorithm:clip(std(unit-attribute cosine ofunique training-visible edges),.02,.2). Compute PubMed's numericalvalue from its own traininggraph once. No copy ofCora/Cite temperature,no validation-based choice,no sweep/learnedlambda/newnegativepolicy.

Input arrays, splits, masking, optimizer/lr/batch, host initialization and100epoch negative arrays match experiment28/29 exactly. Training startsfrominitialization for100epochs, not a20epoch promotion. First20 and later11-pointgrid scores retained, but not a newgate. Citation21–100negative resampling is within the originalfixedcandidateuniverse, not nativegraph-wide fresh sampling. No test.

## Outcomes and interpretation

Primary: fixed100MRR, same20negatives perpositive. Secondary:Hits10/20,CE,AUC,AP. Keep allseeds andpairedcontrasts. Best-validation over the same5/10/20/30/40/50/60/70/80/90/100grid separately. Neverreplacefixed100withfavorableepoch orrenameCEasprimaryranking.

Useful scoped transfer: WITNESS vsbothNO_SOC/CAPACITY favorablemean and>=2/3wins on the same predeclared relevantmetric. No universality/significance requirement. FOUR_LME matching/exceedingWITNESS limits the specialcompressedcontrast explanation, not overallnonlinearevidencevalue. This small matrix does not contain newPubMedLINEAR/shufflecontrols; do not claim to have isolated those transfermechanisms.

CE must be broken into positive/negativeclassloss oncollection, because previousCiteSeer resultsshowed negative-drivenCEimprovement. Also keep frozenbranch31 finding: truecandidatebranchoutputsprovideinferencesortingvaluebutconstant/shufflecanimproveCE. Do not turnhigherclassimbalanceCEintoallclasssemanticimprovement.

PubMed was not used to select theWITNESSformula during30, but its existingvalidation and previousmethods have been examined. This is fixedmethoddatasettransfer, not sealedblindindependentvalidation or a freshgraphsplit. No newtest scoring authorized.

## Saved outputs and boundary

Reuse exact features from30 code; cache raw22columns, effectivewitnesscounts/maxweights, degreecoverage andtrain-onlynorms. Save all11validation score snapshots,sixmetrics,per-seedloss/timing/negative/RNGhashes,lowdegreegroups,branchprobes,20/50/100recoveryweights,bestvalidationweights. Same initialhost hashes andnegative tracechecked against existingreference by reusedfactory.

Finish exactly6newfits regardless ofresult andstop. Do not continue tocollab,changeformula,tau,headshape,normalization oraddotherarms automatically. OriginalL3 and scopedWITNESS evidence retained; outcome determines whetherWITNESS can be a broaderoptionalcomponent. Paperwriting/figures remain deferred.

Run10.16.126.245/mei_env, up to4memory-admittedworkers with12secondstagger, no approximation/precisionchange. Newoutputsestimatedunder600MiBplus existingcache reuse; initialdiskabout3.6GiB,2GiBreserve. No deletion needed. Workspace localGit and remote path/layout/sourcehash verified; remote runtime no.git disclosed. Stopforegroundmonitoringafteractualgradientchecks andadvancingdetachedtraining. This continuation uses no newalgorithm andneedsno repeatedpermission.
