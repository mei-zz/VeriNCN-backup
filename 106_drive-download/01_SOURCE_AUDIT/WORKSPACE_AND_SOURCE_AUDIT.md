# Workspace and Source Audit — DSR Routing Fresh-Split Confirmation

## Local identity

- Logical workspace: DCDLP-main.
- Git root: E:/我的资料库/Documents/Downloads/DCDLP-main.
- HEAD: 5da7af3d282f4378b128a0ef8fb7f2e3503a9c74.
- Git tree was already dirty before this task: .gitignore and result/innovation2/README.md modified; numerous historical research/results trees untracked. No existing file was reverted or overwritten. This task adds only its own result/innovation_strengthening/DSR_ROUTING_FRESH_SPLIT_CONFIRMATION package.

## Remote identity and execution environment

- Verified remote project path: /home/ubuntu/lchr_v2.
- Remote marker: src/dcdlp exists; expected project/data/runtime directories are present.
- Remote has no .git directory or commit metadata. Identity is therefore established using the authorized local Git identity, remote project marker, and scoped source hashes.
- Remote source snapshot result/innovation3/SCLR_V35A/experiment/dependencies/run32.py has SHA-256 ebc70ac5a954019c5a67822c4e6274fcd8abf27f9936d4aaa5532918f16a21ed, identical to local frozen DSR V32. The canonical remote HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py path is absent.
- Remote mei_env: PyTorch 2.8.0+cu128; CUDA available on Tesla V100-PCIE-16GB. A CUDA matrix-multiplication smoke check passed.
- Preflight snapshot: GPU 0% utilization, 14 MiB reported memory use; filesystem had 26 GiB free. Recheck free space before feature construction and training.

## Source-version discrepancy and non-overwrite response

Local frozen PBD_V30B runner SHA-256: 0f2e5f5edcf8a6e20ac8c473e28359e6bae6718d63fdbed2c79a7be0927397f3. Existing remote runner SHA-256: 7c13473b81463398a8e5cc1ad1aa46d15a8fc9e7a5df0f783d34440b7694e476. The audited diff is substantive: the remote copy removes the explicit HMC runtime path and relocated frozen-source audit, changes non-inner input routing, stops passing the custom input function into PBD preparation, and replaces an exact path-count return/audit with an in-kernel assertion. The difference is not silently overwritten.

Other audited source matches include DA_NBR_V30A run30.py, PAPER_SPRINT_01 sprint01.py, PBD_V30B features.py, DA_NBR paths.py, and R-HSPE frozen source manifest. The actual source/data hash table is in SOURCE_HASHES.json and remote comparison output in REMOTE_SOURCE_COMPARISON.txt.

Execution uses an isolated task-local DCDLP-main source tree: exact local frozen run32.py/run30b.py are staged under this task namespace; verified unchanged supporting source directories are linked read-only. The existing remote run30b.py, project sources and historical result packages are not overwritten. Original source archives are read only for x and train arrays; no historical validation labels or final test arrays are used to create current splits.
