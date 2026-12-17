"""Stream the exact cleanup manifest to C: and verify every archived file."""
import hashlib,json,os,shutil,subprocess,tarfile,time
from pathlib import Path

TASK=Path('E:/Z/CSPI_SPACE_CLEANUP_20261116')
ARCHIVE_DIR=Path('C:/CSPI_SAFE_ARCHIVE_20261116')
ARCHIVE_DIR.mkdir(parents=True,exist_ok=True)
archive=ARCHIVE_DIR/'cspi_intermediate_backup.tar'
partial=ARCHIVE_DIR/'cspi_intermediate_backup.tar.partial'
if archive.exists() or partial.exists():raise RuntimeError('Backup already exists; refuse overwrite')
manifest=json.loads((TASK/'cleanup_manifest.json').read_text(encoding='utf-8'))
if shutil.disk_usage(str(ARCHIVE_DIR)).free<manifest['total_bytes']+2*1024**3:raise RuntimeError('Insufficient local backup space')
command=['ssh','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','ts-v100',
         'python3 /home/zhoulihui/cspi_cleanup_20261116/server_cleanup.py archive']
print('Streaming',len(manifest['files']),'files,',round(manifest['total_bytes']/1024**3,2),'GiB to',archive,flush=True)
started=time.monotonic();written=0;next_report=512*1024**2
with (ARCHIVE_DIR/'ssh_archive_stderr.log').open('wb') as err:
 proc=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=err)
 with partial.open('xb') as out:
  while True:
   block=proc.stdout.read(8*1024*1024)
   if not block:break
   out.write(block);written+=len(block)
   if written>=next_report:
    print('Transferred',round(written/1024**3,2),'GiB in',round(time.monotonic()-started),'seconds',flush=True)
    next_report+=512*1024**2
 code=proc.wait()
if code:raise RuntimeError(f'Archive failed exit {code}; partial preserved')
expected={x['path'].lstrip('/'):x for x in manifest['files']};seen=set();verified=0
print('Verifying each archived file against remote SHA-256 manifest',flush=True)
with tarfile.open(partial,mode='r|') as tar:
 for member in tar:
  name=member.name[2:] if member.name.startswith('./') else member.name
  if not member.isfile() or name not in expected or name in seen:raise RuntimeError(f'Unexpected archive member {name}')
  meta=expected[name]
  if member.size!=meta['size']:raise RuntimeError(f'Size mismatch {name}')
  h=hashlib.sha256();f=tar.extractfile(member)
  for block in iter(lambda:f.read(8*1024*1024),b''):h.update(block)
  if h.hexdigest()!=meta['sha256']:raise RuntimeError(f'Hash mismatch {name}')
  seen.add(name);verified+=1
  if verified%100==0:print('Verified',verified,'of',len(expected),'files',flush=True)
if seen!=expected.keys():raise RuntimeError('Missing archive entries')
os.replace(partial,archive)
receipt=dict(archive=str(archive),verified_files=verified,source_bytes=manifest['total_bytes'],archive_bytes=archive.stat().st_size,elapsed_seconds=round(time.monotonic()-started,2))
(TASK/'backup_verification.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
(ARCHIVE_DIR/'cleanup_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print('BACKUP_VERIFIED',json.dumps(receipt),flush=True)
