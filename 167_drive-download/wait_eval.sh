#!/bin/bash
cd /home/ubuntu2/DCDLP_RESP/L3_RESP_SET_COLLAB100_20261021
while true; do
  f=results/RESP_SET/seed0/validation_epoch20.npz
  if [ -f "$f" ]; then
    sz=$(stat -c%s "$f")
    if [ "$sz" -lt 5000000 ]; then break; fi
  fi
  sleep 30
done
/home/ubuntu2/anaconda3/bin/python -u inspect_collab_scores.py > reports/INSPECT_EPOCH20.log 2>&1
echo DONE >> reports/INSPECT_EPOCH20.log
