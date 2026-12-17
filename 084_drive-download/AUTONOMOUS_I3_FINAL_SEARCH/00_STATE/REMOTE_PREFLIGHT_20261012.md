# Remote preflight audit — 2026-10-12

Read-only SSH audit via the existing approved connection. Credential values were not printed, written to artifacts, or included in commands.

- Remote root: `/home/ubuntu/DCDLP-main`
- Project marker: PASS (`src/dcdlp` and `pyproject.toml`)
- Remote `.git`: absent; remote commit/branch cannot be verified
- Relevant source SHA-256s: all nine files match the local manifest exactly
- Runtime: `conda activate mei_env`; PyTorch 2.8.0+cu128; CUDA available
- GPU at audit time: Tesla V100 16 GB, 14 MiB used, 0% utilization
- CPU/RAM: 40 cores; 125 GiB total / 121 GiB available
- Filesystem: 219 GiB total / 192 GiB used / 16 GiB free (93% used)
- Python/torchrun process scan: no training process observed
- Task-launched training: none

This is a point-in-time observation, not a continuing server monitor. No data or historical result was deleted or modified.
