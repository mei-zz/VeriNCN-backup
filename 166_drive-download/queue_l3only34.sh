#!/bin/bash
cd /home/ubuntu2/DCDLP_RESP/CITATION_SCREEN_20261021
export OMP_NUM_THREADS=3 MKL_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 NUMBA_NUM_THREADS=6 PYTHONUNBUFFERED=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
for ds in citeseer cora pubmed; do
  for s in 3 4; do
    /home/ubuntu2/anaconda3/bin/python -u runner.py prepare --dataset $ds --seed $s --train-negs 20
    /home/ubuntu2/anaconda3/bin/python -u runner.py train --dataset $ds --arm OLD_L3 --seed $s --epochs 100 --train-negs 20
  done
done
