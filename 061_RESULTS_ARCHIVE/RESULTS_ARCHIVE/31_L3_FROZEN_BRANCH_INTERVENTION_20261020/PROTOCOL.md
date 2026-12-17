# Frozen branch intervention — one bounded diagnosis, zero training

TaskL3_FROZEN_BRANCH_INTERVENTION_20261020. User requested multi-agent analysis and continued progress toward paper convergence. Two agents proposed a fixedPubMed transfer; the mechanism reviewer proposed frozen-checkpoint interventions. Main agent selects interventions first because the current unresolved question is branch reliance versus changedhost training, and this can be answered without anotherfit. No newarchitecture, trainingstep, temperature, split, test, figure or manuscript change.

## Checkpoints and finite matrix

Use exactly the existing100epoch WITNESS andFOUR_LME checkpoints from experiment30. Cora/CiteSeer, seeds0/1/2:12frozenmodelloads. All4scenarios evaluated on the same existing validationpopulation percheckpoint,48scoresets. No checkpoint selection, early stopping, newseeds or datasettransfer. HistoricalNO_SOC100 ofexperiment29 is a read-only reference.

1. FULL: normal frozen model, replay cached full scores and record numerical errors.
2. BRANCH_OFF: same trainedhost, new33parameter branch contribution set to0.
3. TRAIN_MEAN: same trainedhost, replace branch by a scalar mean of its outputs over trainingcandidates, using the original first-five training occurrence frequencies also used for feature normalization. This is a train-fitted score-bias control, not claimed actual100epoch occurrence weighting. No validationlabels used. Constant addition preserves ordering by construction; CE may differ.
4. CONDITIONAL_SHUFFLE: same trainedhost, permute branch outputs among unique validationcandidatekeys within unordered target-deleted degree bins and fixed rawcosine bins. Degreebinsfloor(log2(1+d)),cap6; cosinecuts[-.5,0,.125,.25,.5,.75]. RandomState20261020+seed, donor mapping shared acrossmodeltypes. Do not use labels or label-based buckets; duplicates map through canonicalkeys. Singleton buckets remain unchanged. Report movedfraction and actual outputchangerate rather than assume powerfulshuffle.

## Implementation and exactness

Freeze all parameters andBN; restore the original100epoch state, then one nativevalidationforward with capturedhostlogits and newbranchdelta. FULL uses native addition and cachedscore replay. Other scenarios are arithmetic interventions on those same capturedlogits, not separately retrained models. Compute all metrics from savedcandidatepopulations; preserve original input hashes and20negatives-per-positive semantics. Use float64 additions for constant/shuffled arithmetic so uniform shifts do not manufacture float32rankingchanges. Record numerical limitations; require nativeFULLmaxscoreerror<1e-4, report metricdifferences.

Check frozenstate hash before/afterinference; no optimizerstep. Original model constructors create unusedAdaminstances as part of the existingfactory, but no training occurs. Source identity verified bylocalGit andremote projectlayout/path/sourcehashes, remote runtime no.git disclosed.

## Reported contrasts

FULL−BRANCH_OFF: direct inference dependence on this branch in this trainedmodel.
BRANCH_OFF−historicalNO_SOC: trainedhost difference associated with addingthebranch duringtraining, including trajectory/stochastic effects. Do not call it pure causalcoadaptation.
Their metric differences add exactly toFULL−historicalNO_SOC. Also reportFULL−TRAIN_MEAN andFULL−CONDITIONAL_SHUFFLE.

For each, retain all3seeds,MRRprimary,Hits10/20,CE,AUC,AP,perqueryRR,positive/negativeCE,degree<4/ge4groups,branchoutputanddonorvalues. No selective dropping of adversecontrols.

A useful pairedranking benefit against off/constant/shuffle supports frozen-model reliance in that scope, not trainingnecessity or novelty. If onlyCEbias improves, orhostshift explains thefullresult, narrowthecomponent claim while preserving external fullsystem gains. Ifshufflerarelychangesoutputs, treat mechanism unresolved. No all-dataset/significance gate. Finish12loads regardless of results andstop; no automaticPubMed/collabtraining or newformula.

## Resources and boundary

10.16.126.245,mei_env; up to4memory-admittedprocesses,3secondlaunchstagger. Existingdatasets/features/checkpointsreused. Newoutputsestimated<50MB; initialfree3.6GiBwith2GiBreserve,no deletionneeded. Do not restart stoppedexperiment29. Stopforegroundmonitoring after stable execution; this short12model diagnostic may finish duringhandoff. Collectreport once complete; no long monitoring.
