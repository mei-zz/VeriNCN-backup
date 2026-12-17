#!/bin/bash
set -u
source /home/zhoulihui/DCDLP_MAIN/env.sh
export PYTHONPATH=/home/zhoulihui/DCDLP_MAIN/stubs:$PYTHONPATH
cd /home/zhoulihui/DCDLP_MAIN/THF_20261023
mkdir -p logs
exec 9>logs/sched.lock
flock -n 9 || { echo "already running"; exit 0; }
echo "START $(date -Is)" >> logs/sched.log

run_job() {
  arm=$1; seed=$2
  ok=0
  for attempt in 1 2 3; do
    echo "RUN $arm seed=$seed attempt=$attempt $(date -Is)" >> logs/sched.log
    if python thf_runner.py train --arm "$arm" --seed "$seed" >> "logs/${arm}_seed${seed}.log" 2>&1; then
      ok=1; echo "DONE $arm seed=$seed $(date -Is)" >> logs/sched.log; break
    fi
    echo "FAIL $arm seed=$seed attempt=$attempt $(date -Is)" >> logs/sched.log
    sleep 30
  done
  [ "$ok" = 1 ] || echo "ABORT $arm seed=$seed" >> logs/sched.log
}

gate() {
  while :; do
    free_mib=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)
    [ "$free_mib" -ge 5000 ] && break
    sleep 30
  done
}

i=0
for arm in THF THF_SHUF; do
  for seed in 0 1 2; do
    gate
    run_job "$arm" "$seed" &
    sleep 45
  done
done
wait

n=0
for arm in THF THF_SHUF; do
  for seed in 0 1 2; do
    [ -f "results/$arm/seed$seed/result.json" ] && n=$((n+1))
  done
done
if [ "$n" = 6 ]; then
  python thf_analyze.py >> logs/analyze.log 2>&1
  echo "ALL_DONE $(date -Is)" >> logs/sched.log
else
  echo "INCOMPLETE $n/6 $(date -Is)" >> logs/sched.log
fi
