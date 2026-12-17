#!/bin/bash
cd /home/zhoulihui/DCDLP_MAIN/L3_COLLAB_ANCHOR_20261022
source /home/zhoulihui/DCDLP_MAIN/env.sh
export PYTHONPATH=/home/zhoulihui/DCDLP_MAIN/HYPERGRAPH_RESEARCH/HMC_V15/runtime:/home/zhoulihui/DCDLP_MAIN/stubs
for s in 0 1 2; do
  /home/zhoulihui/anaconda3/envs/mei_env/bin/python -u anchor_runner.py train --arm ANCHOR_ONLY --seed $s || exit 1
done
echo ANCHOR_COLLAB_DONE
