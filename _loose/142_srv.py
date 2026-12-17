"""Minimal SSH helper for the experiment server. Credentials come from ../.env."""
import sys, os, time, paramiko

ENV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
cfg = {}
with open(ENV, encoding="utf-8") as f:
    for line in f:
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.strip().split("=", 1)
            cfg[k.strip()] = v.strip()

HOST, USER, PSW = cfg["ip"], cfg["user"], cfg["psw"]


def client():
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(HOST, username=USER, password=PSW, timeout=30,
              banner_timeout=30, auth_timeout=30)
    return c


def run(cmd, timeout=600, quiet=False):
    c = client()
    try:
        stdin, stdout, stderr = c.exec_command(cmd, timeout=timeout, get_pty=False)
        out = stdout.read().decode("utf-8", "replace")
        err = stderr.read().decode("utf-8", "replace")
        code = stdout.channel.recv_exit_status()
        if not quiet:
            sys.stdout.write(out)
            if err:
                sys.stdout.write("[stderr]\n" + err)
            sys.stdout.write(f"[exit {code}]\n")
        return code, out, err
    finally:
        c.close()


def put(local, remote):
    c = client()
    try:
        s = c.open_sftp()
        s.put(local, remote)
        s.close()
    finally:
        c.close()


def get(remote, local):
    c = client()
    try:
        s = c.open_sftp()
        s.get(remote, local)
        s.close()
    finally:
        c.close()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "run":
        run(sys.argv[2])
    elif len(sys.argv) > 1 and sys.argv[1] == "put":
        put(sys.argv[2], sys.argv[3])
    elif len(sys.argv) > 1 and sys.argv[1] == "get":
        get(sys.argv[2], sys.argv[3])
    else:
        run("hostname; nvidia-smi --query-gpu=name,memory.total,memory.used,utilization.gpu --format=csv; uptime")
