#!/usr/bin/env bash
set -euo pipefail
cd /home/collaborator/jsc_ncn_v3_20261110/formal_r1
python=/home/zhoulihui/anaconda3/envs/mei_env/bin/python
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
pilot=../research/runs/pilot2
test -f "$pilot/Cora_v3_s0/summary.json"
test -f "$pilot/Pubmed_v3_s0/summary.json"
test -f "$pilot/Cora_frozen_s0/summary.json"
test -f "$pilot/Cora_staged_s0/summary.json"
run=../research/runs/lr40/Cora_LR25_s0
if [[ ! -e "$run" ]]; then
 "$python" -u run_v3.py --dataset Cora --seed 0 --run "$run" --variant off --mode lr25 --epochs 40 --aux 0 --retrieval raw --stop-after 5
 echo 'Resume check: stopped cleanly after committing epoch 5'
fi
"$python" -u queue_v3.py lr --out ../research/runs/lr40
test -f "$run/summary.json"
echo 'Resume check: completed 40 epochs from committed epoch 5'
"$python" -u ../diagnose_v2.py --out ../research/runs/v2_calibration_formal_s0.json
"$python" -u queue_v3.py formal --out ../research/runs/formal4_r1
