#!/bin/bash
# Resource-only watchdog. Uses ps (pgrep is absent on this host). Never duplicates a live run.
source /home/zhoulihui/DCDLP_MAIN/env.sh
export PYTHONPATH=/home/zhoulihui/DCDLP_MAIN/HYPERGRAPH_RESEARCH/HMC_V15/runtime:/home/zhoulihui/DCDLP_MAIN/stubs
A=/home/zhoulihui/DCDLP_MAIN/L3_ANCHOR_SET100_20261021
C=/home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021
PY=/home/zhoulihui/anaconda3/envs/mei_env/bin/python
LOCK=/tmp/dcdlp_watchdog.lock
exec 9>$LOCK
flock -n 9 || exit 0
alive () { ps -eo args | grep -q "$1"; }
state () { $PY -c "import json;print(json.load(open('$1/STATUS.json'))['state'])" 2>/dev/null || echo NONE; }
for i in $(seq 1 120); do
  sleep 300
  if ! alive "[c]ontroller.py" && ! alive "[r]unner.py train --arm"; then
    st=$(state $A)
    [ "$st" != "COMPLETE" ] && { echo "$(date) RESTART anchor $st" >> $A/logs/watchdog.log; (cd $A && setsid nohup $PY -u controller.py >> logs/controller.log 2>&1 < /dev/null &); }
  fi
  if ! alive "[s]cheduler.py" && ! alive "[r]unner.py train --arm"; then
    st=$(state $C)
    [ "$st" != "COMPLETE" ] && { echo "$(date) RESTART collab $st" >> $C/logs/watchdog.log; (cd $C && setsid nohup $PY -u scheduler.py >> logs/scheduler.log 2>&1 < /dev/null &); }
  fi
done
