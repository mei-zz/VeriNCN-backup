#!/usr/bin/env python3
"""Back up verified, narrowly scoped research intermediates before removal."""
import hashlib,json,os,stat,sys
from pathlib import Path

ROOT=Path('/home/zhoulihui')
TASK=ROOT/'cspi_cleanup_20261116'
TUSR=ROOT/'crsi_target_utility_20261114/research/runs'
HOST=ROOT/'cspi_next_20261115/host_ncnc'
MANIFEST=TASK/'cleanup_manifest.json'
NAMES=('representations.npz','representations_last.npz','last.ckpt')
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(8*1024*1024),b''):h.update(chunk)
 return h.hexdigest()
def regular(p):
 s=p.lstat()
 if not stat.S_ISREG(s.st_mode) or p.is_symlink():raise RuntimeError(f'Not a regular non-symlink file: {p}')
 return s
def inventory():
 TASK.mkdir(mode=0o700,exist_ok=True)
 protected=set(json.loads((TASK/'protected.json').read_text()))
 candidates=[]
 for run in sorted(TUSR.iterdir()):
  if not run.is_dir() or run.is_symlink():continue
  # Preserve all summaries, best.ckpt, best representations, predictions and logs.
  if not (run/'summary.json').is_file():continue
  for name in NAMES:
   p=run/name
   if not p.is_file():continue
   link=None
   if name=='representations.npz':
    other=run/'representations_best.npz';regular(other)
    if p.stat().st_size!=other.stat().st_size or digest(p)!=digest(other):
     raise RuntimeError(f'Expected exact duplicate: {p}')
    link=str(other)
   candidates.append((p,link))
 dirs=sorted(HOST.glob('*_e200_*'))
 if len(dirs)!=9:raise RuntimeError(f'Expected nine NCNC200 runs, got {len(dirs)}')
 for run in dirs:
  if run.is_symlink() or not run.is_dir():raise RuntimeError(f'Unsafe host directory: {run}')
  summary=json.loads((run/'summary.json').read_text());selected=run/summary.get('best_checkpoint','best.ckpt')
  regular(selected);protected.add(str(selected))
  for p in sorted(run.glob('best_epoch_*.ckpt')):
   if str(p) not in protected:candidates.append((p,None))
 rows=[]
 for p,link in candidates:
  s=regular(p)
  if str(p) in protected:raise RuntimeError(f'Protected file in delete set: {p}')
  rows.append(dict(path=str(p),size=s.st_size,sha256=digest(p),replacement_hardlink=link))
 out=dict(version=1,protected=sorted(protected),files=rows,total_bytes=sum(r['size'] for r in rows))
 MANIFEST.write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps(dict(files=len(rows),bytes=out['total_bytes'],protected=len(protected))))
def deletion():
 m=json.loads(MANIFEST.read_text());records=m['files'];protected=set(m['protected'])
 for x in records:
  p=Path(x['path']);valid_tusr=p.parent.parent==TUSR and p.name in NAMES
  valid_host=p.parent.parent==HOST and '_e200_' in p.parent.name and p.name.startswith('best_epoch_') and p.name.endswith('.ckpt')
  if not (valid_tusr or valid_host) or str(p) in protected or p.resolve()!=p:
   raise RuntimeError(f'Refuse unexpected deletion target: {p}')
  s=regular(p)
  if s.st_size!=x['size'] or digest(p)!=x['sha256']:raise RuntimeError(f'Changed since backup: {p}')
  if x['replacement_hardlink']:
   other=Path(x['replacement_hardlink']);regular(other)
   if digest(other)!=x['sha256']:raise RuntimeError(f'Duplicate changed: {other}')
 # Complete audit first; only then make the authorized deletions.
 deleted=0;linked=0;released=0
 for x in records:
  p=Path(x['path']);p.unlink();deleted+=1;released+=x['size']
  if x['replacement_hardlink']:
   os.link(x['replacement_hardlink'],p);linked+=1
 result=dict(deleted=deleted,hardlink_paths_restored=linked,bytes_before= released)
 (TASK/'deletion_receipt.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result))
def archive():
 m=json.loads(MANIFEST.read_text())
 names=TASK/'archive_names.bin'
 names.write_bytes(b''.join(x['path'].lstrip('/').encode()+b'\0' for x in m['files']))
 os.execvp('tar',['tar','-C','/','--null','--verbatim-files-from','-T',str(names),'-cf','-'])
if __name__=='__main__':
 {'inventory':inventory,'archive':archive,'delete':deletion}[sys.argv[1]]()
