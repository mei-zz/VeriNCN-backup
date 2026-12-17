#!/bin/bash
set -u
source /home/zhoulihui/DCDLP_MAIN/env.sh
export PYTHONPATH=/home/zhoulihui/DCDLP_MAIN/stubs:$PYTHONPATH
cd /home/zhoulihui/DCDLP_MAIN/SPW_20261022
mkdir -p logs
exec 9>logs/sched_add.lock
flock -n 9 || { echo "already running"; exit 0; }
echo "START $(date -Is)" >> logs/sched.log

run_seed() {
  seed=$1
  ok=0
  for attempt in 1 2 3; do
    echo "RUN SPW_ADD seed=$seed attempt=$attempt $(date -Is)" >> logs/sched.log
    if python spw_runner.py train --arm SPW_ADD --seed "$seed" >> "logs/add_seed${seed}.log" 2>&1; then
      ok=1
      echo "DONE SPW_ADD seed=$seed $(date -Is)" >> logs/sched.log
      break
    fi
    echo "FAIL SPW_ADD seed=$seed attempt=$attempt $(date -Is)" >> logs/sched.log
    sleep 30
  done
  [ "$ok" = 1 ] || { echo "ABORT SPW_ADD seed=$seed" >> logs/sched.log; return 1; }
  return 0
}

gate() {
  while :; do
    free_mib=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)
    [ "$free_mib" -ge 5000 ] && break
    sleep 30
  done
}

for seed in 0 1 2; do
  gate
  run_seed "$seed" &
  sleep 60
done
wait

if ls results/SPW_ADD/seed0/result.json results/SPW_ADD/seed1/result.json results/SPW_ADD/seed2/result.json >/dev/null 2>&1; then
  python analyze_spw.py SPW_ADD >> logs/analyze_add.log 2>&1
  echo "ALL_DONE_SPW_ADD $(date -Is)" >> logs/sched.log
else
  echo "INCOMPLETE_SPW_ADD $(date -Is)" >> logs/sched.log
fi
