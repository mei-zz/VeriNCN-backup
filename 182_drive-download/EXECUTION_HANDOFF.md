# Execution handoff,2026-10-25

Stage60 is a finite NEW experiment based on52's positiveaugmentation evidence.58/59 remainNO_GO.24fits(2datasets*3seeds*4arms),20newepochs fromexistingCLEAN_CAP100, sameinputs/model/negative schedule,fixed0.1inheritedLR,Adamresetpaired,cleanMRRprimary,testclosed. Noautomaticmodules/tuning/newtest/plots.

Assignments after loadbalance:66 Cora0/2(completed) plusPubMed2;245PubMed0;78Cora1(completed);250PubMed1. Every4armseedblock samehost;matchedTorch2.5.1cu124. OneGPUworker. Rebalanced onlyunstartedPubMed2, noactivefitinterrupted;old245workeradopted,coordinatorreplaced. Runtime recordcontainsPIDs. DoNOTrestart completed jobs or oldcontrollers.

All first-host preflights passed: source replay <=3.815e-6, originalBCE updateparamerror0,teacherfrozen,symmetry,targetmask,cachecoverage. Seed2 independentlypreflightsbeforeits block. Preflightstartupfailures(api neededfixedreference,unuseddatasketchimport,missingephemeralcachetarget) are retained; noacceptedformalfitrepeated. Server4 copied exacttrain/validcaches into restored originaldangling/dev/shmcachetarget, no historical results changed.

Fourarms:CLEAN_CONTINUE,AUG_CONTINUE,AUG_POINT_KD,AUG_MARGIN_KD. CandidateisMARGINfixedacrossnets, POINTisstronggenericKDcontrol. lambda.25,temp2 fixed. No validation-label rules. Source100's empiricalnegative threshold reused onlyauxiliary diagnostics;not a deployable thresholdclaim. Source scores fromsamevalidationprotocol buthistoricalruntime differ tiny;source100onlyreference,maininferenceagainstsamebudgetnewcontrols.

Evidence files: RESEARCH_DIRECTION_AND_EVIDENCE.md,PROTOCOL.md,LITERATURE_OVERLAP_REVIEW.md. ExistingL3/inputproxy distinction preserved. This experiment uses actualfull-modeltraining,not59'sCPUproxy. OrdinaryKD/DropEdge alreadyknown;performancegain isnotindependentL3noveltyproof.

LocalE:/Z/fetch60.py downloads completed weights/scores/history/preflights tothisarchive, replaysMRR/AP/AUC/Hits, writesALL_COMPLETED_SEEDS,PAIRED_SEED_CONTRASTS,thenpairedqueryCI andGO/LIMITED_GO/NO_GO only24/24complete. Alwaysreadrawresults,notterminalsummaryalone. Bootstrapqueriessharedallmethods/seeds;notn*3. Initial100teacher scores retained. Missingfits notnegativeoutcomes.

User preference: afterstablebackgroundexecution,stopforegroundmonitoring;userrequestsresultswhenready. No longpolling orautomaticnextbranch. Scientificdecision pendingall24;do notclaimsuccessfrompreflight/partialseeds. Processwalltimereports excludefactoryloading beforemake_pair;do notcallthemwholecampaignwall/GPUcompute.
