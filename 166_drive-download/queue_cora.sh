#!/bin/bash
cd /home/ubuntu2/DCDLP_RESP/CITATION_SCREEN_20261021
export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 NUMBA_NUM_THREADS=4 PYTHONUNBUFFERED=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
while pgrep -f "[r]unner.py (train|prepare) --dataset citeseer" >/dev/null; do sleep 60; done
for s in 0 1 2; do
  /home/ubuntu2/anaconda3/bin/python -u runner.py prepare --dataset cora --seed $s --train-negs 20
done
for s in 0 1 2; do
  for a in RAW_SET MIX_SET MIX_RAND RG_SET; do
    /home/ubuntu2/anaconda3/bin/python -u runner.py train --dataset cora --arm $a --seed $s --epochs 100 --train-negs 20
  done
done
