#!/bin/bash
cd /home/zhoulihui/DCDLP_MAIN/HARD_EVAL3/L3_HARD_EVAL
source /home/zhoulihui/DCDLP_MAIN/env.sh
export PYTHONPATH=/home/zhoulihui/DCDLP_MAIN/HYPERGRAPH_RESEARCH/HMC_V15/runtime:/home/zhoulihui/DCDLP_MAIN/stubs
PY=/home/zhoulihui/anaconda3/envs/mei_env/bin/python
cp /home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021/cache/norms.json cache/norms.json
R=/home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021/results
SEED=${1:-0}
for arm in M0 RESP_SET RAW_SET; do
  CKPT=$R/$arm/seed$SEED/epoch100.pt.gz $PY -u hard_runner.py score --arm $arm --seed $SEED || exit 1
done
echo HARD3_SCORE_DONE
