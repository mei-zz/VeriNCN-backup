"""Fetch task-owned Stage 0 summary/log via the already-approved SSH helper."""
import sys
from pathlib import Path

TASK = Path(__file__).resolve().parent
sys.path.insert(0, r"E:\Z")
from v35a_ssh import connect

REMOTE = "/home/ubuntu/DCDLP-main/AUTONOMOUS_I3_FINAL_SEARCH/03_STAGE0"
FILES = ("CANDIDATE1_ABSORPTION_PARTIAL.json", "remote_stage0.log", "remote_stage0_retry1.log")

client = connect()
try:
    sftp = client.open_sftp()
    try:
        for name in FILES:
            sftp.get(f"{REMOTE}/{name}", str(TASK / name))
    finally:
        sftp.close()
finally:
    client.close()
print("FETCHED_STAGE0_SUMMARY_AND_LOG")
