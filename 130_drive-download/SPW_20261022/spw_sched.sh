#!/bin/bash
set -u
source /home/zhoulihui/DCDLP_MAIN/env.sh
export PYTHONPATH=/home/zhoulihui/DCDLP_MAIN/stubs:$PYTHONPATH
cd /home/zhoulihui/DCDLP_MAIN/SPW_20261022
mkdir -p logs
exec 9>logs/sched.lock
flock -n 9 || { echo "already running"; exit 0; }
echo "START $(date -Is)" >> logs/sched.log

run_seed() {
  seed=$1
  ok=0
  for attempt in 1 2 3; do
    echo "RUN seed=$seed attempt=$attempt $(date -Is)" >> logs/sched.log
    if python spw_runner.py train --arm SPW --seed "$seed" >> "logs/seed${seed}.log" 2>&1; then
      ok=1
      echo "DONE seed=$seed $(date -Is)" >> logs/sched.log
      break
    fi
    echo "FAIL seed=$seed attempt=$attempt $(date -Is)" >> logs/sched.log
    sleep 30
  done
  [ "$ok" = 1 ] || { echo "ABORT seed=$seed" >> logs/sched.log; return 1; }
  return 0
}

# Memory gate before each launch: require >= 5 GiB free on the GPU.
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

if ls results/SPW/seed0/result.json results/SPW/seed1/result.json results/SPW/seed2/result.json >/dev/null 2>&1; then
  python analyze_spw.py >> logs/analyze.log 2>&1
  echo "ALL_DONE $(date -Is)" >> logs/sched.log
else
  echo "INCOMPLETE $(date -Is)" >> logs/sched.log
fi
