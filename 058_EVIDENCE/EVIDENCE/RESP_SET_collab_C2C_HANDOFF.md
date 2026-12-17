# C2C handoff — RESP_SET collab transfer

**STATUS: RUNNING_STABLE**  
**TASK: L3_RESP_SET_COLLAB100_20261021**  
**WORKSPACE: DCDLP-main**  
**SERVER: 10.16.126.245 / `mei_env`**

## Frozen experiment

- `ogbl-collab`, existing official train/validation split, no new split.
- 9 new fits: M0, RESP_SET and RAW_SET; seeds 0–2; 100 epochs. Fixed epoch 100 is primary; validation checkpoints at 20/50/100.
- Reuses the existing candidate population, target masking, paired fixed train-negative pools and existing NCNC/BUDDY/SOC 100-epoch validation results where protocol hashes match.
- Official validation Hits@50 is primary. Hits@10/20/100, global-pool MRR, AP, AUC and CE are retained as secondary metrics.
- Test is not opened. Historical result files and model definitions are not overwritten.

## Stability gate passed

- Local Git root and remote path/source hashes identify `DCDLP-main`; relevant existing server sources match local hashes.
- Exact feature precheck passed on toy graphs, including a present target edge and an empty endpoint; max dense-reference error 0.
- 117,547,022 exact candidate-neighbor event records were prepared in shared memory (3.76 GB); train-only per-seed normalization completed.
- One-batch gradient smoke passed for all three arms. RESP_SET and RAW_SET each have 1,169 added parameters, identical initialization hashes and matching host initialization. Maximum smoke allocation: 6,180 MiB on the 16GB V100.
- The detached controller is continuing its queue. After checking the real runtime, one parallel RESP_SET seed 0 fit was added under a per-arm/seed file lock; the lock makes the controller wait and skip this fit if it reaches the same slot later. This keeps at most two training processes active.
- At this handoff, M0 seed 0 was at epoch 16/100 (loss 0.01128) and RESP_SET seed 0 at epoch 1/100 (loss 0.08784); both progress files and processes were live. V100 utilization was 86%, with 9,990 MiB of 16GB used; the two processes accounted for about 3,122 and 6,854 MiB. Both used about one CPU core on a 40-core host. Disk free about 3.05GB; shared memory free about 57.5GB. No OOM occurred.
- An initial smoke caught an endpoint-index transpose error before any formal fit. That failed startup and logs are preserved under `startup_revision_01/`; the corrected source passed all smokes before training began. `startup_revision_02/` records the per-fit lock and measured concurrency change.

## Retrieval paths

- Server task: `/home/ubuntu/DCDLP-main/L3_RESP_SET_COLLAB100_20261021`
- Local experiment code: `E:/我的资料库/Documents/Downloads/DCDLP-main/L3_RESP_SET_COLLAB100_20261021/`
- Local archive: `E:/Z/后续实验结果_20261018/43_L3_RESP_SET_COLLAB100_20261021/`
- Check `STATUS.json`, each arm/seed `progress.json`, `controller.log`, and the matching per-fit logs when retrieving results. The run is intentionally left detached; this handoff does not claim completion or report final metrics.

**TEST_OPENED: NO**  
**NEXT_EXPECTED_STEP: WAIT_FOR_COMPLETION_THEN_COLLECT_AND_ANALYZE**
