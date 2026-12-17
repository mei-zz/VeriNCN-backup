# V34A source and workspace gate

**State: PASS_WITH_REMOTE_RUNTIME_SNAPSHOT_CAVEAT.**

- Local Git root: `E:/我的资料库/Documents/Downloads/DCDLP-main`.
- Local commit: `5da7af3d282f4378b128a0ef8fb7f2e3503a9c74`.
- Authorized remote root: `/home/ubuntu/lchr_v2`; workspace manifest identifies `DCDLP-main` and scoped local/remote SHA256 matches.
- Remote Git metadata is absent, so remote commit cannot be asserted. The approved deployment path, manifest, project structure and scoped source hashes verify runtime identity.
- Server runtime: `conda activate mei_env`, CUDA available; GPU type and memory are recorded in run manifests.

## Frozen sources

| Source | SHA256 |
|---|---|
| `stage0` | `6d1f93ba8ab5ce0c99f584d1c38f1f44701c6c58ab19fbcc436b382eab0f1081` |
| `v16_stage1` | `f3b19889afa236fd71eeaa6681efc31c845eb32c4a90df87ab8d40092c196982` |
| `v17` | `da20e41442f8e7b0b12d29515ba2a3df71a2a0a7327a51ea2b1170901e2e28bf` |
| `v171` | `b4b477d86ceb55f62cefb02ea1a652085b725ca92793707a29586976016970fc` |
| `official_benchmark` | `0a89c2028b6f374936c014cd681be58af5ba82af97db461fd360edf1dad5c770` |
| `strong_backbone` | `b0c47242f77ba3156d6267a1503d6adc0ec323000b4c7f69f8e46fcfc9f901f2` |
| `vendor_model` | `5b6cfe26074c83d57900f589b37a4ef57fc7b8eb6dff3179fc52e3f6943aa5e3` |
| `vendor_utils` | `29df3b9cf82ae5885ece0fac010b81383f1fb5391068649c88b7d2bc98ad86be` |
| `vendor_train` | `a86dd0e702574ae778c142321c9e1b483e3b53fd07e7be32ea7cad552119afaf` |
| `dcdlp_train` | `1a51d4fecab93b75010def119946a91d4ed8ce44d3df852f167ca5400ac95f7d` |
| `frozen_method` | `44da4f7306fa587e88cb406bab2571490b49b79614bac193e47d8aac5802c316` |
| `frozen_source_hashes` | `8ddef3169103bd6e10b9a46d89f053aca775ae072f5cbf378bd19ea08530d449` |
| `stage0_base` | `d8b1533b6398be98fe5741e5c485008c160434712c8d478268ae817b84b19f67` |
| `stage0_base_negative` | `70b36c2d3b4f56a0b271b30e2bc60b360f99eb264368f22c4d095d1e421a7129` |
| `stage0_base_codns` | `990c447435a0c1583c7df1bdb69d0a2493607eaf682afb9faf81738f4f9d0d67` |
| `stage0_base_hardness` | `94a30c12a43f836e21369f59262b2016ca3a02cc438f0419dbb9600b9b55e5b4` |

The prior 36-row provenance discrepancy is limited to the V3.1 DSR ablation table: its append-only ledger keeps an earlier campaign hash while run JSON and the protocol-preserving patch audit identify the later runner. The D7 constant-context control was removed from V3.1 claims. V34A reuses neither those 36 DSR records nor their table values; V34A uses frozen R-HSPE source, official NCNC source and new inner splits. Therefore the discrepancy does not affect V34A code, controls, or reference artifacts. Frozen Innovation 1 files and DSR V32 source were SHA256-checked and remain unchanged.

An earlier initial note incorrectly equated missing remote `.git` metadata with a missing remote project path; the follow-up manifest and scoped-source comparison confirmed `/home/ubuntu/lchr_v2`. The initial stop text remains only as audit history and is superseded by this PASS.
