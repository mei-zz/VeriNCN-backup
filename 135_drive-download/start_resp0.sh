#!/bin/bash
cd /home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021
source /home/zhoulihui/DCDLP_MAIN/env.sh
export PYTHONPATH=/home/zhoulihui/DCDLP_MAIN/HYPERGRAPH_RESEARCH/HMC_V15/runtime:/home/zhoulihui/DCDLP_MAIN/stubs
exec /home/zhoulihui/anaconda3/envs/mei_env/bin/python -u runner.py train --arm RESP_SET --seed 0
