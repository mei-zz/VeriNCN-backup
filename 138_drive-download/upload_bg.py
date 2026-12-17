import os, sys, time, paramiko

ENV = r"E:/Z/PAPER_INNOVATION_SNAPSHOT_20261021/.env"
cfg = {}
for line in open(ENV, encoding="utf-8"):
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.strip().split("=", 1)
        cfg[k.strip()] = v.strip()

local = r"E:/Z/PAPER_INNOVATION_SNAPSHOT_20261021/experiments/citation_bundle.tar.gz"
remote = "/home/zhoulihui/citation_bundle.tar.gz"

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(cfg["ip"], username=cfg["user"], password=cfg["psw"], timeout=30)
s = c.open_sftp()
size = os.path.getsize(local)
t0 = time.time()
last = 0
def cb(done, total):
    global last
    pct = done * 100 // total
    if pct >= last + 10 or done == total:
        last = pct
        print(f"{pct}% {done/2**20:.0f}/{total/2**20:.0f} MiB "
              f"{done/2**20/max(time.time()-t0,1e-6):.1f} MiB/s", flush=True)
s.put(local, remote, callback=cb)
s.close()
c.close()
print("UPLOAD_OK", size, f"{time.time()-t0:.1f}s")
