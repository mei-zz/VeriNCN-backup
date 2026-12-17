#!/bin/bash
cd /home/zhoulihui/DCDLP_MAIN/L3_ANCHOR_PUBMED_20261022
source /home/zhoulihui/DCDLP_MAIN/env.sh
export PYTHONPATH=/home/zhoulihui/DCDLP_MAIN/HYPERGRAPH_RESEARCH/HMC_V15/runtime:/home/zhoulihui/DCDLP_MAIN/stubs
export ANCHOR_DS=pubmed
exec /home/zhoulihui/anaconda3/envs/mei_env/bin/python -u runner.py prepare
