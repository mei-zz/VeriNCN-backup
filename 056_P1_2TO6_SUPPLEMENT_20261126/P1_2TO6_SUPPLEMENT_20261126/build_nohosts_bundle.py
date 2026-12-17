"""Create 17MB colab_bundle_nohosts.tar.gz (code + 8 datasets only) locally for instant L4_B upload."""
import tarfile
from pathlib import Path

src = Path(r"E:\Z\P1_2TO6_SUPPLEMENT_20261126\colab_bundle.tar.gz")
dst = Path(r"E:\Z\P1_2TO6_SUPPLEMENT_20261126\colab_bundle_nohosts.tar.gz")
with tarfile.open(src, "r:gz") as tin, tarfile.open(dst, "w:gz") as tout:
    for m in tin.getmembers():
        if "/hosts/" in m.name or m.name.endswith("/hosts"):
            continue
        f = tin.extractfile(m) if m.isfile() else None
        tout.addfile(m, f)
print(f"BUILT {dst.name} ({dst.stat().st_size / (1024*1024):.2f} MB)")
