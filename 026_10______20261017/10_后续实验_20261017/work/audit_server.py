import json
import sys
from pathlib import Path

sys.path.insert(0, 'E:/Z')
from v35a_ssh import connect

OUT = Path('E:/Z/论文与实验完整总结_20261017/10_后续实验_20261017/audit')
OUT.mkdir(parents=True, exist_ok=True)
ROOT = '/home/ubuntu/DCDLP-main'

COMMANDS = {
    'host': (
        "hostname; whoami; date; "
        "nvidia-smi --query-gpu=index,name,memory.total,memory.used,utilization.gpu "
        "--format=csv,noheader; "
        "nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader; "
        "df -h /home/ubuntu; free -g; nproc"
    ),
    'workspace': (
        f"ls -la {ROOT}; echo '---GIT---'; "
        f"git -C {ROOT} rev-parse HEAD 2>&1 | head -1; "
        f"git -C {ROOT} status --short 2>&1 | head -20; "
        f"du -sh {ROOT} 2>/dev/null"
    ),
    'result_dirs': (
        f"find {ROOT}/result -maxdepth 2 -type d | sort | tail -120; echo '---SIZES---'; "
        f"du -sh {ROOT}/result/* 2>/dev/null | sort -h | tail -40"
    ),
    'formal_tree': (
        f"find {ROOT}/result/PAPER_THREE_INNOVATIONS_FINAL_20261017 -maxdepth 2 -type d | sort; "
        f"echo '---COUNTS---'; "
        f"find {ROOT}/result/PAPER_THREE_INNOVATIONS_FINAL_20261017/training -name final.pt | wc -l; "
        f"find {ROOT}/result/PAPER_THREE_INNOVATIONS_FINAL_20261017/test -name result.json | wc -l; "
        f"du -sh {ROOT}/result/PAPER_THREE_INNOVATIONS_FINAL_20261017"
    ),
    'mechanism_tree': (
        f"find {ROOT}/result/innovation3/MECHANISM_120_20261017 -maxdepth 3 -type d | sort; "
        f"echo '---COUNTS---'; "
        f"find {ROOT}/result/innovation3/MECHANISM_120_20261017/training -name final.pt | wc -l; "
        f"find {ROOT}/result/innovation3/MECHANISM_120_20261017/training -name result.json | wc -l; "
        f"du -sh {ROOT}/result/innovation3/MECHANISM_120_20261017"
    ),
    'twenty_epoch': (
        f"find {ROOT}/result -maxdepth 7 -name result.json -print0 2>/dev/null "
        f"| xargs -0 -r grep -l '\"epochs\": 20' 2>/dev/null | head -120; "
        f"echo '---DIRS---'; "
        f"find {ROOT} -maxdepth 5 -type d 2>/dev/null "
        f"| grep -Ei '20.?epoch|epoch.?20|ep20' | head -60"
    ),
    'external': (
        f"find {ROOT}/result -maxdepth 4 -type d 2>/dev/null "
        f"| grep -Ei '/(seal|gae|gcn|graphsage|buddy|elph|ncn|lpformer|heuristic)' | head -120; "
        f"echo '---LPFORMER---'; "
        f"find {ROOT}/result/PAPER_THREE_INNOVATIONS_FINAL_20261017/lpformer -maxdepth 3 -type d 2>/dev/null | sort | head -60; "
        f"find {ROOT}/result/PAPER_THREE_INNOVATIONS_FINAL_20261017/lpformer -name result.json | wc -l"
    ),
    'inputs': (
        f"find {ROOT}/result/PAPER_THREE_INNOVATIONS_FINAL_20261017/common_inputs -maxdepth 1 -type f -printf '%f %s\\n' 2>/dev/null; "
        f"echo '---CACHE---'; "
        f"find {ROOT}/result/PAPER_THREE_INNOVATIONS_FINAL_20261017/context_cache -maxdepth 2 -type f -printf '%p %s\\n' 2>/dev/null | head -60; "
        f"echo '---TRAIN SAMPLE---'; "
        f"find {ROOT}/result/PAPER_THREE_INNOVATIONS_FINAL_20261017/training/NCNC/cora/seed_0 -maxdepth 2 -type f -printf '%p %s\\n' 2>/dev/null | head -60"
    ),
    'old_runtime': (
        f"find {ROOT}/result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/data -maxdepth 2 -type d 2>/dev/null | sort | head -80; "
        f"echo '---FILES---'; "
        f"find {ROOT}/result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/data/FINAL -maxdepth 2 -type f -printf '%p %s\\n' 2>/dev/null | head -60; "
        f"echo '---SIZE---'; du -sh {ROOT}/result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32 2>/dev/null"
    ),
    'test_cache': (
        f"find {ROOT}/result/PAPER_THREE_INNOVATIONS_FINAL_20261017/context_cache -maxdepth 2 -type f -name 'TEST_READY.json' -o -name 'test.npz' 2>/dev/null; "
        f"echo '---TEST SCORES---'; "
        f"find {ROOT}/result/PAPER_THREE_INNOVATIONS_FINAL_20261017/test -name scores.npz | wc -l; "
        f"find {ROOT}/result/PAPER_THREE_INNOVATIONS_FINAL_20261017/test -name result.json | head -3"
    ),
}

client = connect()
report = {}
try:
    for name, cmd in COMMANDS.items():
        stdin, stdout, stderr = client.exec_command(cmd, timeout=180)
        out = stdout.read().decode('utf8', 'replace')
        err = stderr.read().decode('utf8', 'replace')
        code = stdout.channel.recv_exit_status()
        report[name] = {
            'exit': code,
            'stdout': out[-60000:],
            'stderr': err[-6000:],
        }
finally:
    client.close()

(OUT / 'server_audit.json').write_text(
    json.dumps(report, indent=2, ensure_ascii=False), encoding='utf8'
)
for name, row in report.items():
    print(f'===== {name} (exit {row["exit"]}) =====')
    print(row['stdout'])
    if row['stderr'].strip():
        print('--- stderr ---')
        print(row['stderr'])
