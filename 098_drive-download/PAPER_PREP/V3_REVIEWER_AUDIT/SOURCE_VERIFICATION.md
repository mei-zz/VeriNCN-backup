# Source and workspace verification

## Identity

- workspace: DCDLP-main
- verification route: local Git root, project layout, and configured remote. The workspace_info tool is not available in this session; no connector was changed.
- project root: E:\我的资料库\Documents\Downloads\DCDLP-main
- Git root: E:/我的资料库/Documents/Downloads/DCDLP-main
- HEAD at audit: 5da7af3d282f4378b128a0ef8fb7f2e3503a9c74
- origin: https://github.com/mei-zz/z.git
- project evidence: Python research code, frozen R-HSPE/DSR modules, experiment ledgers, final result bundle, manuscript V3, and its figure/table provenance are present at this root.

The identity gate passes. The checked-out tree already contained unrelated modifications and untracked experiment artifacts before this audit. This audit's writes are confined to PAPER_PREP/V3_REVIEWER_AUDIT/. No existing result, model, or manuscript file was changed.

## Frozen implementation and protocol fingerprints

| Item | SHA-256 | Check |
|---|---|---|
| Frozen DSR V32 source, HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py | ebc70ac5a954019c5a67822c4e6274fcd8abf27f9936d4aaa5532918f16a21ed | Matches the SHA recorded in the final validation artifacts |
| Final campaign wrapper, HYPERGRAPH_RESEARCH/PAPER_FINAL_EXPERIMENTS/scripts/campaign.py | e1cc3a9d576e1e357cbdd220f050084a6698d8134fc485ccd21d3e06fe4dcfe6 | Matches campaign_source_sha256 in all inspected D2/D7 result records |
| Final protocol lock, result/PAPER_FINAL_EXPERIMENTS/00_FREEZE/FINAL_PROTOCOL_LOCK.md | 79e47cc34d7f3b94e7ff8d1d092639f2aef0cd70dc7db894fd642a4476219f70 | Source of the test and ablation protocol |

The DSR V32 fingerprint is also present in the D7 artifact audit: ebc70ac5a954019c5a67822c4e6274fcd8abf27f9936d4aaa5532918f16a21ed. The wrapper fingerprint is e1cc3a9d576e1e357cbdd220f050084a6698d8134fc485ccd21d3e06fe4dcfe6; both are cross-checked against result metadata.

## Main manuscript table provenance

All eight CSV hashes listed in SUBMISSION_DRAFT_V3/tables/PROVENANCE.md match their frozen source files, and each V3 CSV is byte-identical to its declared frozen source. The main-table recomputation also matches every frozen mean, sample SD, and V3-reported main-table value exactly at stored precision. See STATISTICAL_REVIEW.json for per-field checks.

## Scope and access record

- New training: NO.
- Test reevaluation/model forward pass: NO.
- The statistical recomputation reads only the already stored per-seed metrics CSV and paired contrast CSV required by this audit. It does not load or score raw test candidates.
- The D7 audit reads only FINAL-phase validation result JSON, validation score arrays, router arrays, and checkpoints for B6/B10. It never reads test_scores/*.npz.
- Model definitions, frozen experiment artifacts, V1/V2/V3 manuscripts, and prior result bundles were not modified.

## Reproducible audit scripts

- scripts/recompute_statistics.py: recomputes the locked main-test statistics from frozen CSV records.
- scripts/audit_d7_records.py: compares all 30 stored final-validation B6/B10 pairs and source dispatch.
- scripts/build_reports.py: assembles this report package from the audit outputs and frozen tables.
