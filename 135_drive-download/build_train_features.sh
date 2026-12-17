#!/bin/bash
cd /home/zhoulihui/DCDLP_MAIN/HARD_TRAIN/PAPER_OGBL_COLLAB_20261019
source /home/zhoulihui/DCDLP_MAIN/env.sh
export PYTHONPATH=/home/zhoulihui/DCDLP_MAIN/HYPERGRAPH_RESEARCH/HMC_V15/runtime:/home/zhoulihui/DCDLP_MAIN/stubs
export NUMBA_NUM_THREADS=32
exec /home/zhoulihui/anaconda3/envs/mei_env/bin/python -u runner.py features
