# Capacity and compute audit

## Remote resources observed

- Final read-only sample after Stage 0: Tesla V100-PCIE-16GB, 14 MiB used, 0% utilization; two OS-level Python daemons were listed; no task Python/torchrun process was present.
- Preflight: 40 CPU cores, 125 GiB RAM total / 121 GiB available; root filesystem 219 GiB total, 192 GiB used, 16 GiB free (93%).
- Environment: `mei_env`, PyTorch 2.8.0+cu128, CUDA available.
- The final status is a point-in-time sample; no continuous monitoring is claimed. Details and timestamp: `00_STATE/GPU_RESOURCE_STATUS.json`; command output: `03_STAGE0/final_remote_status_20261013.txt`.

## Candidate and task compute

No I3 model was implemented or trained. Stage 0 ran frozen-model inference and small label-free surrogate fits only. New active parameters, FLOPs, training utilization, candidate checkpoint size and candidate training cost are not applicable; they were not measured. No candidate checkpoint/cache was created for training.

The task did use the GPU for frozen DSR inference. The Stage 0 feature output was generated from existing training-visible caches and saved under `03_STAGE0/`. No datasets or historical results were removed. Root-disk headroom remains limited; any future training must budget caches/checkpoints while preserving datasets and prior results.