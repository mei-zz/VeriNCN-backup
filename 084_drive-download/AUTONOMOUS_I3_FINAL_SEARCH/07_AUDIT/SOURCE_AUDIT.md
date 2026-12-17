# Source and workspace audit

## Identity

- Local project root: `E:\我的资料库\Documents\Downloads\DCDLP-main`
- Local Git origin: `https://github.com/mei-zz/z.git`
- Local branch/commit at audit: `main` / `5da7af3d282f4378b128a0ef8fb7f2e3503a9c74`
- Python project markers: `pyproject.toml` and `src/dcdlp`
- `workspace_info` was unavailable; the previously approved local Git/remote-path procedure was used.

## Remote source verification

- Remote root: `/home/ubuntu/DCDLP-main`
- Project marker: `src/dcdlp` plus `pyproject.toml`, PASS
- Remote `.git` metadata: absent; no remote commit claim is made
- Nine relevant source/config files, including NCNC/model branches, train/sampler/evaluation code, `pyproject.toml`, and frozen DSR runner, matched their local SHA-256 values at preflight. Full manifest: `00_STATE/SOURCE_HASH_MANIFEST.json`.
- The existing SSH bridge read `.env` for authentication under the user’s prior authorization. Credential values were not printed or persisted.

## Repository preservation

The checkout already contained user/history modifications and untracked experiment bundles. No checkout, reset, cleanup, or historical-file edit was performed. All task-created artifacts are under `AUTONOMOUS_I3_FINAL_SEARCH/`. No original I1/I2 implementation, historical experiment output, manuscript, dataset or result was changed.
