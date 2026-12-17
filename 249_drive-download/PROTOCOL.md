# Requested one-pass final test plan — awaiting explicit authorization

Workspace DCDLP-main,date2026-10-19. This preparation does not authorize test access. Prior named test batches ended. ProjectAGENTS and the user's previous bounded-test rule require new explicit authorization; latest generic continuation is not interpreted as permission to reopen historical final test.

## Exactly48fixed checkpoints

- MAIN: retained CONTRAST_JOINT complete model, fixed20epoch,three datasets×seeds0–9=30.
- ELPH: author-model shared-protocol baseline, fixed20and100epochs,three datasets×seeds0–2×two checkpoints=18.

All file hashes,epochs,job IDs and training-normalization values are fixed inCHECKPOINT_MANIFEST.json. No selecting a dataset-specific best variant,epoch,seed or test outcome. No training,parameter changes,new split or new negatives. Other ablations retain their already completed validation evidence; this request does not silently cover additional test checkpoints.

Canonical reused final test metadata: Cora527queries,PubMed4432,CiteSeer455,each20negatives/query. Positive/negative hashes from existingFROZEN_AUDIT.json must match. Some old internal handoff descriptions mention legacy1000negative generation; that is not the frozen final evaluation population. Do not regenerate candidates. This is reused historical test, not a fresh blind holdout.

## Before approval: allowed preparation only

Freeze source/manifests,copy30existing main weights intoRAM,verifyELPH18existing checkpoints,prepare executable inference and basic compatibility. Two checks useCora seed0validation only,oneMAIN andoneELPH20; they replay saved validation scores to verify correct architecture/loading. No test arrays,derived test caches or test prediction before this task'sAUTHORIZATION.json.

## After approval only

Marker must explicitly bind count48,all jobIDs,manifestSHA256 and no tuning. Reuse the previously tested canonical loader with an added new authorization gate. Prepare unsupervised rich gate features from training-visible graph and existing frozen target-masked testfeature caches; no test labels fit normalization. Main uses exact training-record mean/std. ELPH uses its train-only graph and unchanged author architecture. Endpoint ordering and masking semantics remain those of completed validation/training records.

Report six metrics MRR/CE/Hits10/Hits20/AUC/AP,all per-seed scores,mean/SD. Main n10;ELPH n3. Paired main−ELPH comparisons use only common seeds0–2; no pairedn10claim against3baseline seeds. Show ELPH20primary matched-epoch and100long reference together,not weaker budget only. Same epochs are not equal compute.

No outcome-based model selection,retuning or automatic new experiment. On infrastructure error,resume only missing jobs of this exact immutable48file pass; completed jobs are reused rather than rescored. Stop after the report and proceed to results tables/figures. All adverse results retained under the user's performance-first scope.

## Resources

Server10.16.126.245,mei_env,at most4inferenceworkers,3.2GiB GPU admission,2GiB disk reserve. Main weights and new small gate/candidate caches staged in/dev/shm;canonical training weights are already backed up locally. ELPHweights remain in the completed task and local archive. Test score output total is small because frozen test uses20negatives,not1000. No dataset or old dependency deletion needed. RAMstaging is volatile;restore original byte-identical weights from local manifest if server restarts.
