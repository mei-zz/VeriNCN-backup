# V34A source and workspace gate

**Corrected state: IDENTITY_PASS_WITH_REMOTE_SNAPSHOT_CAVEAT; execution continuing**

`workspace_info` is unavailable in this session. The local project identity passes the approved Git-root fallback:

- Local repository root: `E:/我的资料库/Documents/Downloads/DCDLP-main`
- Git commit: `5da7af3d282f4378b128a0ef8fb7f2e3503a9c74`
- Git origin: `https://github.com/mei-zz/z.git`
- Python project structure: `src/dcdlp`, `configs`, and the existing experiment code are present.

The previously approved remote project root is `/home/ubuntu/lchr_v2`. SSH authentication to the server specified in `.env` succeeded after the user explicitly authorized credential use for authentication. The credential values were not written to output or logs. The remote directory exists and contains the DCDLP-main project structure. Its `result/PAPER_SPRINT_01/WORKSPACE_AUDIT.json` identifies workspace `DCDLP-main`, names `/home/ubuntu/lchr_v2`, and records matching SHA256 hashes for scoped runtime and experiment sources. The deployment does not contain `.git`, so its commit is unavailable; matching scoped hashes and the manifest are used as the approved identity evidence. No alternate server or checkout was substituted.

The latest read-only recheck found no V34A process, a Tesla V100 with 16131 MiB free and 0% utilization, 28 GiB free disk, and CUDA-enabled PyTorch 2.8.0 in the `mei_env` environment. Workspace identity passes with the remote snapshot caveat above. V34A feature preflight and all model training remain **not started** at the time of this audit.

## Local frozen source hashes

| Source | SHA256 |
|---|---|
| `HYPERGRAPH_RESEARCH/R_HSPE_FROZEN/source_snapshot/stage0.py` | `6d1f93ba8ab5ce0c99f584d1c38f1f44701c6c58ab19fbcc436b382eab0f1081` |
| `HYPERGRAPH_RESEARCH/R_HSPE_FROZEN/source_snapshot/v16_stage1.py` | `f3b19889afa236fd71eeaa6681efc31c845eb32c4a90df87ab8d40092c196982` |
| `HYPERGRAPH_RESEARCH/R_HSPE_FROZEN/source_snapshot/v17.py` | `da20e41442f8e7b0b12d29515ba2a3df71a2a0a7327a51ea2b1170901e2e28bf` |
| `HYPERGRAPH_RESEARCH/R_HSPE_FROZEN/source_snapshot/v171.py` | `b4b477d86ceb55f62cefb02ea1a652085b725ca92793707a29586976016970fc` |
| `HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/scripts/benchmark173.py` | `0a89c2028b6f374936c014cd681be58af5ba82af97db461fd360edf1dad5c770` |
| `HYPERGRAPH_RESEARCH/R_HSPE_STRONG_BACKBONE_V17_4/scripts/strong174.py` | `b0c47242f77ba3156d6267a1503d6adc0ec323000b4c7f69f8e46fcfc9f901f2` |
| `HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py` | `ebc70ac5a954019c5a67822c4e6274fcd8abf27f9936d4aaa5532918f16a21ed` |
The four frozen R-HSPE snapshot hashes match the local `R_HSPE_FROZEN/SOURCE_HASHES.json` record. The DSR V32 runner hash is recorded for an immutability check. The V32 append-only provenance patch audit was reviewed: it records 750 completed jobs preserved and explicitly reports no model/sampler, training-protocol, or validation-split change, and no test arrays read. This warning does not alter the frozen R-HSPE reference source.

## Stage0 import dependencies

The first server preflight exposed that frozen `stage0.py` imports `experiment_v71` from its original `QTHS_V7_1` location. These imported source files are now part of the pre-run hash gate and were verified byte-identical between local and server:

| Dependency | SHA256 |
|---|---|
| `HYPERGRAPH_RESEARCH/QTHS_V7_1/experiment_v71.py` | `d8b1533b6398be98fe5741e5c485008c160434712c8d478268ae817b84b19f67` |
| `HYPERGRAPH_RESEARCH/NEGATIVE_V6_1/run_negative_v6_1.py` | `70b36c2d3b4f56a0b271b30e2bc60b360f99eb264368f22c4d095d1e421a7129` |
| `HYPERGRAPH_RESEARCH/CODNS_V6_2/run_codns_v6_2.py` | `990c447435a0c1583c7df1bdb69d0a2493607eaf682afbf9af81738f4f9d0d67` |
| `HYPERGRAPH_RESEARCH/HARDNESS_V7/train_hardness_v7.py` | `94a30c12a43f836e21369f59262b2016ca3a02cc438f0419dbb9600b9b55e5b4` |

The server deployment is missing `HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py`, which exists locally. This is retained as a documented local/server difference; V34A does not import or train DSR, so the missing file is not added to the remote project.

## Correction record

An earlier initial check mistakenly interpreted “no `.git` metadata” as “remote project path absent”. Authenticated inspection confirmed the path, project structure, workspace manifest and scoped source hash matches. The earlier stop wording in `10_AUDIT/COMPLETENESS_AUDIT.json` is superseded; that file is preserved as the original audit trail. V34A is cleared to begin its preflight, but has not yet started feature construction or training. The remote commit remains unavailable because the server folder is a runtime deployment without Git metadata.
