#!/bin/bash
M=/home/zhoulihui/DCDLP_MAIN
for W in HARD_EVAL HARD_EVAL2; do
  echo "== $W =="
  echo -n "features proc: "; ps -eo args | grep -c "[${W:0:1}]"
  ls -l $M/$W/PAPER_OGBL_COLLAB_20261019/cache/PROPOSED_READY.json 2>/dev/null | awk '{print "ready", $5}' || echo "ready: no"
  echo -n "shm: "; du -sh /dev/shm/DCDLP_COLLAB_${W#HARD_EVAL}* 2>/dev/null | tr '\n' ' '; echo
  ls $M/$W/L3_HARD_EVAL/results/*/seed*/hard_eval.json 2>/dev/null | wc -l | xargs echo "scored arms:"
done
echo "== log tails =="
tail -1 $M/logs/hard2_features.log 2>/dev/null
df -h /dev/shm | tail -1
nvidia-smi --query-gpu=memory.used,memory.free --format=csv,noheader
