# coding: utf-8
"""Acquire opaque upstream bundles; open only node.dat and link.dat members."""
from pathlib import Path
import concurrent.futures,hashlib,json,requests,time,zipfile

OUT=Path('E:/Z/后续实验结果_20261018/63_RACE_HETEROGENEOUS_PROTOCOL_PREPARATION_20261025')
OUT.mkdir(parents=True,exist_ok=True)
URL='https://cloud.tsinghua.edu.cn/d/10974f42a5ab46b99b88/files/?p=%2F{}_ini.zip&dl=1'

def acquire(ds):
    t=time.time();dst=OUT/'upstream_opaque_archives'/(ds+'_ini.zip');dst.parent.mkdir(exist_ok=True)
    record=dict(dataset=ds,url=URL.format(ds),test_member_opened=False,allowed_members=['node.dat','link.dat'])
    try:
        if dst.exists():raise RuntimeError('Existing archive must be reviewed, not overwritten')
        r=requests.get(record['url'],stream=True,timeout=(15,45));r.raise_for_status()
        record['status_code']=r.status_code;record['content_type']=r.headers.get('content-type');record['final_url']=r.url
        size=0;digest=hashlib.sha256()
        with dst.open('xb') as f:
            for chunk in r.iter_content(1<<20):
                if not chunk:continue
                size+=len(chunk)
                if size>512*1024**2:raise RuntimeError('Archive exceeds expected bounded download size')
                f.write(chunk);digest.update(chunk)
        record.update(bytes=size,archive_sha256=digest.hexdigest())
        dest=OUT/'train_visible_source'/ds;dest.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(str(dst)) as z:
            members=z.infolist();record['archive_member_count']=len(members)
            permitted=[m for m in members if Path(m.filename).name in ('node.dat','link.dat') and not m.is_dir()]
            assert sorted(Path(m.filename).name for m in permitted)==['link.dat','node.dat']
            record['members_read']=[]
            for m in permitted:
                assert m.file_size<1024**3
                target=dest/Path(m.filename).name;h=hashlib.sha256()
                with z.open(m) as src,target.open('xb') as out:
                    while True:
                        chunk=src.read(1<<20)
                        if not chunk:break
                        out.write(chunk);h.update(chunk)
                record['members_read'].append(dict(name=m.filename,bytes=m.file_size,sha256=h.hexdigest()))
        record['state']='TRAIN_VISIBLE_SOURCE_ACQUIRED'
    except Exception as e:
        record.update(state='ACQUISITION_FAILED',error=type(e).__name__+': '+str(e))
    record['seconds']=time.time()-t
    with (OUT/('ACQUISITION_'+ds+'.json')).open('x',encoding='utf8') as f:json.dump(record,f,indent=2)
    return record
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(2) as p:
        for r in p.map(acquire,['LastFM','PubMed']):print(json.dumps(r))
