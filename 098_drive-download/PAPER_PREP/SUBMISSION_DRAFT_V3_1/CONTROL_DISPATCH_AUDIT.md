# Control dispatch audit — V3.1

## Scope and identity

Workspace identity was checked using the authorized fallback because `workspace_info` is unavailable in this session: local Git root is `E:/我的资料库/Documents/Downloads/DCDLP-main`, project files identify `DCDLP-main`, and `origin` is `https://github.com/mei-zz/z.git`. The audited checkout is commit `5da7af3d282f4378b128a0ef8fb7f2e3503a9c74`.

The audit reads source, frozen validation summaries, ledgers, run manifests, and artifact hashes. It does not perform forward evaluation, load raw test score arrays, or alter historical artifacts. The primary dispatch sources are `HYPERGRAPH_RESEARCH/PAPER_FINAL_EXPERIMENTS/scripts/campaign.py`, `HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py`, and `result/PAPER_FINAL_EXPERIMENTS/00_FREEZE/FINAL_PROTOCOL_LOCK.md`.

## Dispatch map

`B0`–`B10` are aliases for `A0`–`A10`. Each alias reuses the same underlying arm result once; it is not an extra experiment. M/R/D variants set their variant label in the campaign worker and route to the corresponding arm as follows.

| Declared variant | Runtime label / arm | Effective intervention and source | Router input | Audit disposition |
|---|---|---|---|---|
| M0 | M0 / A0 (=B0) | NCNC host only | none | valid primary baseline |
| M1 | M1 / A1 (=B1) | NCNC + frozen R-HSPE residual | none | valid primary arm |
| M2 | M2 / A4 (=B4) | R/G/P residuals with fixed equal weights | no candidate router; equal 1/3 | valid primary arm |
| M3 | M3 / A6 (=B6) | R-HSPE, projected GRAPH, PBD residuals with learned candidate-level router | six-coordinate symmetric target-masked state | valid primary arm |
| R0 | R0 / A1 (=B1) | Full R-HSPE reference | none | valid reference |
| R1 | R1 / A1 | Zero rank-pair descriptors; retain count inputs | none | valid intervention |
| R2 | R2 / A1 | Zero both token and support count channels | none | valid; same transform as R5 |
| R3 | R3 / A1 | Replace max pool with mean pool | none | valid intervention |
| R4 | R4 / A1 | Replace mean pool with max pool | none | valid intervention |
| R5 | R5 / A1 | Same joint count zeroing as R2 | none | duplicate of R2, not an independent replicate |
| R6 | R6 / A1 | Deduplicate identical token descriptors; count unique tokens | none | valid intervention |
| R7 | R7 / A1 | Rank descriptors borrowed by deterministic permutation within exact token-count/support strata; counts retained | none | valid intervention |
| R8 | R8 / A1 | Constant all-ones encoder input and fixed summary count inputs in active R branch | none | valid candidate-independent branch control |
| D0 | D0 / A4 (=B4) | Fixed equal R/G/P weights | no candidate router | valid control |
| D1 | D1 / A5 (=B5) | Globally learned three weights; declared disconnected capacity pad retained | global logits, no candidate state | valid control; declared count is not active-capacity equivalence |
| D2 | D2 / A6 (=B6) | Full R/G/P DSR | six-coordinate candidate state | valid reference |
| D3 | D3 / A6 | R branch output forced to zero; same R/G/P host and router remain | full six-coordinate state | valid contribution mask under the frozen shared router; not a renormalized two-expert router |
| D4 | D4 / A6 | GRAPH branch output forced to zero | full six-coordinate state | same scope as D3 |
| D5 | D5 / A6 | PBD branch output forced to zero | full six-coordinate state | same scope as D3 |
| D6 | D6 / A9 (=B9) | Candidate router context replaced by deterministic donor context permuted within fixed projected-degree/P3/P4 strata | shuffled six-coordinate donor state | valid label-free context-shuffle control |
| D7 | D7 / A10 (=B10) | **Actually retained candidate-dependent context; intended zero context was not applied** | full six-coordinate candidate state | **INVALID_AS_CONSTANT_CONTEXT_CONTROL; excluded from Table 5/Figure 5 and all mechanism claims** |
| D8 | D8 / A7 (=B7) | Three independently parameterized GRAPH expert slots | candidate state | valid repeated-GRAPH control |
| D9 | D9 / A8 (=B8) | Three independently parameterized R-HSPE expert slots | candidate state | valid repeated-R-HSPE control |
| D10 | D10 / A6 | Zero router state coordinates 0–1 (R token/support coverage) | modified six-coordinate state | valid router-state ablation |
| D11 | D11 / A6 | Zero router state coordinates 2–3 (P3/P4 path coverage) | modified six-coordinate state | valid router-state ablation |
| D12 | D12 / A6 | Zero router state coordinates 4–5 (endpoint-degree context) | modified six-coordinate state | valid router-state ablation |

## Source, manifest, feature and record checks

- The source-level `variant_arm` map agrees with the locked aliases for M0–M3 and D0–D12. The `B` aliases are direct arm aliases. The R variants all use A1 with the intervention selected by the `CURRENT_VARIANT` dispatch.
- Branch and router interventions were read against the runtime wrapper, not inferred from human-readable labels alone. The sole P0 mismatch found is the D7 predicate described above. No other label fallback, wrong feature source, accidental arm alias, or missing source branch was found.
- M0–M3 and the valid R/D arms point to distinct phase/dataset/seed/arm run records where a training run is required. Locked overlap aliases reuse the same record rather than double-counting it. The final core validation set contains 25 unique underlying arms × 3 datasets × 10 seeds = 750 records, with no duplicate experiment IDs.
- All 750 result records are COMPLETE and use five epochs, the frozen V32 source fingerprint, the expected variant/arm/dataset/seed, and validation-only metrics. Each record's checkpoint hash matches its manifest and the corresponding ledger entry. JSON metrics match the ledger values to <1e-12. Per-dataset config hashes and candidate-input hash sets are internally consistent.
- The 30 B6/B10 paired D7-audit records have different named result/checkpoint paths, but the validation score arrays, router outputs, loss vectors, traces, and state tensors are equal. No result-path alias was found; equality is explained by the wrong runtime intervention.
- Frozen source hashes: `campaign.py` `e1cc3a9d576e1e357cbdd220f050084a6698d8134fc485ccd21d3e06fe4dcfe6`; `run32.py` `ebc70ac5a954019c5a67822c4e6274fcd8abf27f9936d4aaa5532918f16a21ed`; final protocol lock `79e47cc34d7f3b94e7ff8d1d092639f2aef0cd70dc7db894fd642a4476219f70`.

### Append-only hash discrepancy

Thirty-six master-ledger rows preserve the earlier campaign hash `6c22db285912e2447662131b75a9f8e60ae869704379dd6d38fbae8c7afc09b9`; their corresponding run `result.json` records carry the later runner hash `e1cc3a9d576e1e357cbdd220f050084a6698d8134fc485ccd21d3e06fe4dcfe6`. The protocol-preserving execution-patch audit says the change only recomputed CE/AUC/AP from saved epoch-5 validation logits, reused complete checkpoints, and made ledger serialization/config hashing schema-safe; it records `model_or_sampler_changed:false`, `training_protocol_changed:false`, and preserves all 750 completed jobs. The append-only ledger was not rewritten. V3.1 retains this discrepancy as a provenance risk and relies on each run manifest plus the patch audit to identify the runner used.

The requested `result/innovation2/DSR_V32/` path does not exist in this checkout. The frozen implementation was found at `HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py`; the V3 audit bundle contains the corresponding source and D7 artifact audit.

## Result of audit

**Other control dispatch issues: NONE FOUND.** D7 is the only identified P0. Other controls are retained with the precise scope above; their outcomes remain validation diagnostics subject to repeated-use/selection-bias limits. No retraining or test evaluation is warranted for the targeted documentary correction.

