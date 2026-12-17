"""Resilient SSH helper for Tesla V100 server (/home/zhoulihui) reusing E:/Z/fourway_remote.py."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, "E:/Z")
import fourway_remote


def exec_cmd(cmd: str, timeout: int = 180):
    c = fourway_remote.connect(1)
    try:
        _, o, e = c.exec_command(cmd, timeout=timeout)
        out = o.read().decode("utf-8", "replace")
        err = e.read().decode("utf-8", "replace")
        rc = o.channel.recv_exit_status()
        return rc, out, err
    finally:
        c.close()


def put_files(local_paths, remote_dir):
    c = fourway_remote.connect(1)
    try:
        s = c.open_sftp()
        for lp in local_paths:
            p = Path(lp)
            s.put(str(p), remote_dir.rstrip("/") + "/" + p.name)
            print("UPLOADED", p.name)
        s.close()
    finally:
        c.close()


def get_files(remote_dir, names_and_locals):
    c = fourway_remote.connect(1)
    try:
        s = c.open_sftp()
        for rname, lpath in names_and_locals:
            s.get(remote_dir.rstrip("/") + "/" + rname, str(lpath))
            print("DOWNLOADED", rname, "->", lpath)
        s.close()
    finally:
        c.close()


def wait_status(status_path: str, poll_sec: int = 20):
    t0 = time.time()
    while True:
        try:
            rc, out, err = exec_cmd(f"cat {status_path}", timeout=30)
            if rc == 0 and out.strip():
                st = json.loads(out)
                state = st.get("state")
                print(
                    "[%ds] state=%s %s/%s failed=%s last=%s disk=%sGiB"
                    % (
                        int(time.time() - t0),
                        state,
                        st.get("completed_fits"),
                        st.get("total_fits"),
                        st.get("failed_fits"),
                        st.get("last_completed"),
                        st.get("free_disk_gib"),
                    ),
                    flush=True,
                )
                if state in ("COMPLETED", "FINISHED_WITH_ERRORS"):
                    return st
        except Exception as exc:
            print("[%ds] transient check err: %s" % (int(time.time() - t0), exc), flush=True)
        time.sleep(poll_sec)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "exec":
        rc, out, err = exec_cmd(sys.argv[2], timeout=int(sys.argv[3]) if len(sys.argv) > 3 else 180)
        if out:
            print(out)
        if err:
            print("STDERR:", err)
        sys.exit(rc)
    elif mode == "put":
        rdir = sys.argv[2]
        put_files(sys.argv[3:], rdir)
    elif mode == "get":
        rdir = sys.argv[2]
        ldir = Path(sys.argv[3])
        get_files(rdir, [(n, ldir / n) for n in sys.argv[4:]])
    elif mode == "wait":
        st = wait_status(sys.argv[2], poll_sec=int(sys.argv[3]) if len(sys.argv) > 3 else 20)
        print("FINAL_STATUS:", json.dumps(st, ensure_ascii=False))
        sys.exit(0 if st.get("failed_fits", 1) == 0 and st.get("state") == "COMPLETED" else 1)
