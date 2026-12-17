#!/bin/bash
cd /home/zhoulihui/DCDLP_MAIN/L3_COLLAB_HN_20261022
source /home/zhoulihui/DCDLP_MAIN/env.sh
export PYTHONPATH=/home/zhoulihui/DCDLP_MAIN/HYPERGRAPH_RESEARCH/HMC_V15/runtime:/home/zhoulihui/DCDLP_MAIN/stubs
export HN=1
PY=/home/zhoulihui/anaconda3/envs/mei_env/bin/python
setsid nohup $PY -u hn_runner.py train --arm M0 --seed 0 > logs/M0_seed0.log 2>&1 < /dev/null &
sleep 10
setsid nohup $PY -u hn_runner.py train --arm RESP_SET --seed 0 > logs/RESP_SET_seed0.log 2>&1 < /dev/null &
sleep 20
echo LAUNCHED
ps -eo args | grep '[h]n_runner.py train'
