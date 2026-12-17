# coding: utf-8
from pathlib import Path
import concurrent.futures,hashlib,json,re,requests,time,zipfile
from hetero63_acquire import OUT

def acquire(ds,fid):
    t=time.time();rec=dict(dataset=ds,file_id=fid,upstream='HGB README official public LP folder',test_member_opened=False)
    try:
        url='https://drive.usercontent.google.com/download?id='+fid+'&export=download&confirm=t'
        r=requests.get(url,stream=True,timeout=(15,45));r.raise_for_status()
        rec.update(url=url,content_type=r.headers.get('content-type'),status=r.status_code)
        target=OUT/'upstream_opaque_archives'/(ds+'_google_ini.zip');h=hashlib.sha256();size=0
        with target.open('xb') as f:
            for chunk in r.iter_content(1<<20):
                if not chunk:continue
                size+=len(chunk)
                if size>512*1024**2:raise RuntimeError('Oversized archive')
                f.write(chunk);h.update(chunk)
        rec.update(bytes=size,sha256=h.hexdigest())
        dest=OUT/'train_visible_source'/ds;dest.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(str(target)) as z:
            selected=[m for m in z.infolist() if Path(m.filename).name in ('node.dat','link.dat','info.dat') and not m.is_dir()]
            assert {'node.dat','link.dat'}<=set(Path(m.filename).name for m in selected)
            assert len(selected)==len(set(Path(m.filename).name for m in selected))
            rec['members_read']=[]
            for m in selected:
                output=dest/Path(m.filename).name;digest=hashlib.sha256()
                with z.open(m) as src,output.open('xb') as dst:
                    while True:
                        chunk=src.read(1<<20)
                        if not chunk:break
                        dst.write(chunk);digest.update(chunk)
                rec['members_read'].append(dict(name=m.filename,bytes=m.file_size,sha256=digest.hexdigest()))
            rec['archive_member_names']=[m.filename for m in z.infolist()]
        rec['state']='TRAIN_VISIBLE_SOURCE_ACQUIRED'
    except Exception as e:rec.update(state='ACQUISITION_FAILED',error=type(e).__name__+': '+str(e))
    rec['seconds']=time.time()-t
    with (OUT/('GOOGLE_ACQUISITION_'+ds+'.json')).open('x',encoding='utf8') as f:json.dump(rec,f,indent=2)
    return rec

if __name__=='__main__':
    page=(OUT/'OFFICIAL_LP_FOLDER_LISTING.html').read_text(encoding='utf8');files={}
    pattern=r'\[\[null,"([A-Za-z0-9_-]{20,})"\],null,null,null,"application/zip"'
    for m in re.finditer(pattern,page):
        names=re.findall(r'([A-Za-z_]+\.zip)',page[m.end():m.end()+900])
        if names:files[names[0]]=m.group(1)
    chosen={d:files[d+'_ini.zip'] for d in ['LastFM','PubMed']}
    with (OUT/'OFFICIAL_GOOGLE_FILE_IDS.json').open('x',encoding='utf8') as f:json.dump(chosen,f,indent=2)
    with concurrent.futures.ThreadPoolExecutor(2) as p:
        for r in p.map(lambda kv:acquire(*kv),chosen.items()):print(json.dumps(r))
