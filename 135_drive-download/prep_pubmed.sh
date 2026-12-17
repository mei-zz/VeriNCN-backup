#!/bin/bash
set -e
source /home/zhoulihui/DCDLP_MAIN/env.sh
export PYTHONPATH=/home/zhoulihui/DCDLP_MAIN/HYPERGRAPH_RESEARCH/HMC_V15/runtime:/home/zhoulihui/DCDLP_MAIN/stubs
cd /home/zhoulihui/DCDLP_MAIN/PAPER_THREE_INNOVATIONS_FINAL_20261017
/home/zhoulihui/anaconda3/envs/mei_env/bin/python -u run.py prepare --dataset pubmed
cd /home/zhoulihui/DCDLP_MAIN/L2_JOINT_OPTIMIZATION_20261019
/home/zhoulihui/anaconda3/envs/mei_env/bin/python -u runner.py prepare --dataset pubmed
echo PUBMED_CACHE_DONE
