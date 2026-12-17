#!/bin/bash
for p in $(ps -eo pid,args | grep '[r]unner.py train' | awk '{print $1}'); do
  echo "PID $p CWD $(readlink /proc/$p/cwd)"
  tr '\0' ' ' < /proc/$p/cmdline
  echo
  grep VmRSS /proc/$p/status
done
echo '--- controller/scheduler ---'
ps -eo pid,args | grep -E '[c]ontroller.py|[s]cheduler.py|[w]atchdog.sh'
