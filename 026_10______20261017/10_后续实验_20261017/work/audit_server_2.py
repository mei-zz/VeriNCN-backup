import json
import sys
from pathlib import Path

sys.path.insert(0, 'E:/Z')
from v35a_ssh import connect

OUT = Path('E:/Z/论文与实验完整总结_20261017/10_后续实验_20261017/audit')
ROOT = '/home/ubuntu/DCDLP-main'

COMMANDS = {
    'code_formal': (
        f"find {ROOT}/PAPER_THREE_INNOVATIONS_FINAL_20261017 -maxdepth 2 -type d | sort; "
        f"echo '---SIZE---'; du -sh {ROOT}/PAPER_THREE_INNOVATIONS_FINAL_20261017; "
        f"echo '---COUNTS---'; "
        f"find {ROOT}/PAPER_THREE_INNOVATIONS_FINAL_20261017/training -name final.pt 2>/dev/null | wc -l; "
        f"find {ROOT}/PAPER_THREE_INNOVATIONS_FINAL_20261017/training -name result.json 2>/dev/null | wc -l; "
        f"find {ROOT}/PAPER_THREE_INNOVATIONS_FINAL_20261017/test -name result.json 2>/dev/null | wc -l; "
        f"find {ROOT}/PAPER_THREE_INNOVATIONS_FINAL_20261017/test -name scores.npz 2>/dev/null | wc -l"
    ),
    'code_mechanism': (
        f"find {ROOT}/PAPER_MECHANISM_120_20261017 -maxdepth 2 -type d | sort; "
        f"echo '---SIZE---'; du -sh {ROOT}/PAPER_MECHANISM_120_20261017; "
        f"echo '---COUNTS---'; "
        f"find {ROOT}/PAPER_MECHANISM_120_20261017/training -name final.pt 2>/dev/null | wc -l; "
        f"find {ROOT}/PAPER_MECHANISM_120_20261017/training -name result.json 2>/dev/null | wc -l; "
        f"find {ROOT}/PAPER_MECHANISM_120_20261017/training -name '*.npz' 2>/dev/null | wc -l"
    ),
    'disk_home': (
        f"df -h; echo '---HOME---'; du -sh /home/ubuntu/* 2>/dev/null | sort -h | tail -30; "
        f"echo '---DATA---'; du -sh {ROOT}/data/* 2>/dev/null | sort -h; "
        f"echo '---DCDLP---'; du -sh {ROOT}/* 2>/dev/null | sort -h | tail -25"
    ),
    'ckpt_sizes': (
        f"find {ROOT}/PAPER_THREE_INNOVATIONS_FINAL_20261017/training -name final.pt -printf '%s %p\\n' 2>/dev/null | head -8; "
        f"find {ROOT}/PAPER_MECHANISM_120_20261017/training -name final.pt -printf '%s %p\\n' 2>/dev/null | head -8; "
        f"echo '---TESTDIRS---'; "
        f"find {ROOT}/PAPER_THREE_INNOVATIONS_FINAL_20261017/test -maxdepth 4 -type d 2>/dev/null | head -20"
    ),
    'i3_discovery': (
        f"find {ROOT}/PAPER_CONTEXT_CONTRAST_20261017 -maxdepth 3 -type d | sort | head -80; "
        f"echo '---SIZE---'; du -sh {ROOT}/PAPER_CONTEXT_CONTRAST_20261017 2>/dev/null; "
        f"echo '---RESULT20---'; "
        f"find {ROOT}/PAPER_CONTEXT_CONTRAST_20261017 -name result.json -print0 2>/dev/null "
        f"| xargs -0 -r grep -l '\"epochs\": 20' 2>/dev/null | head -40; "
        f"find {ROOT}/PAPER_CONTEXT_CONTRAST_20261017 -name '*.json' -print0 2>/dev/null "
        f"| xargs -0 -r grep -l '20' 2>/dev/null | head -20"
    ),
    'twenty_broad': (
        f"find {ROOT} -maxdepth 6 -name result.json -print0 2>/dev/null "
        f"| xargs -0 -r grep -l '\"epochs\": 20' 2>/dev/null | head -100; "
        f"echo '---SCHEDULES---'; "
        f"find {ROOT} -maxdepth 6 -type f -name 'negatives_seed*.npy' -printf '%s %p\\n' 2>/dev/null | head -30"
    ),
    'baselines': (
        f"find {ROOT}/PAPER_FINAL_EXPERIMENTS -maxdepth 3 -type d 2>/dev/null | sort | head -100; "
        f"echo '---BASELINE FILES---'; "
        f"find {ROOT}/PAPER_FINAL_EXPERIMENTS/02_BASELINES -maxdepth 3 -type f -printf '%p %s\\n' 2>/dev/null | head -60; "
        f"echo '---FASTTRACK---'; "
        f"find {ROOT}/PAPER_FAST_TRACK_20261016 -maxdepth 3 -type d 2>/dev/null | sort | head -60"
    ),
    'crossdata': (
        f"ls -la {ROOT}/data 2>/dev/null; echo '---DATASETS---'; "
        f"find {ROOT}/data -maxdepth 3 -type f -printf '%p %s\\n' 2>/dev/null | head -60; "
        f"echo '---HYPERGRAPH DATA---'; "
        f"find {ROOT}/HYPERGRAPH_RESEARCH -maxdepth 4 -type d -iname '*data*' 2>/dev/null | head -30"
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
        report[name] = {'exit': code, 'stdout': out[-60000:], 'stderr': err[-6000:]}
finally:
    client.close()

(OUT / 'server_audit_2.json').write_text(
    json.dumps(report, indent=2, ensure_ascii=False), encoding='utf8'
)
for name, row in report.items():
    print(f'===== {name} (exit {row["exit"]}) =====')
    print(row['stdout'])
    if row['stderr'].strip():
        print('--- stderr ---')
        print(row['stderr'])
