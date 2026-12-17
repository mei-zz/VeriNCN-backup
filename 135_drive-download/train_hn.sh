#!/bin/bash
cd /home/zhoulihui/DCDLP_MAIN/HARD_TRAIN/L3_HN
source /home/zhoulihui/DCDLP_MAIN/env.sh
export PYTHONPATH=/home/zhoulihui/DCDLP_MAIN/HYPERGRAPH_RESEARCH/HMC_V15/runtime:/home/zhoulihui/DCDLP_MAIN/stubs
export HN=1
PY=/home/zhoulihui/anaconda3/envs/mei_env/bin/python
mkdir -p logs results reports smoke cache
cp /home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021/cache/norms.json cache/norms.json
setsid nohup $PY -u hn_runner.py prepare > logs/prepare.log 2>&1 < /dev/null &
wait
echo PREPARE_DONE
