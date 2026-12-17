# coding: utf-8
from pathlib import Path
import concurrent.futures,hashlib,json,shutil
from attribution65_prepare import SRC,OUT,REPO,OLD
from attribution65_deploy import PY,INDEX
from converge64_inventory import connect,remote
from fourway_remote import entries
LF=SRC/'lastfm';DRAFT=OLD.parent/'63_RACE_HETEROGENEOUS_PROTOCOL_PREPARATION_20261025/draft_protocol_inputs_v2/LastFM'
def one(i):
    c=connect(i);base='/home/'+INDEX[i]+'/DCDLP-main/CONTEXT_ATTRIBUTION_20261025/lastfm'
    try:
        sf=c.open_sftp()
        try:sf.stat(base)
        except IOError:sf.mkdir(base)
        files=list(LF.glob('*.py'))+[LF/n for n in ['SOURCE_FREEZE.json','MATCHING_REFERENCES.json','PROTOCOL_RELEASE.json']]
        for p in files:sf.put(str(p),base+'/'+p.name)
        sf.put(str(SRC/'controller65.py'),base+'/controller65.py')
        for source,name in [(DRAFT/'VISIBLE_TYPED_DRAFT.npz','VISIBLE_TYPED.npz'),(DRAFT/'FIXED_RANDOM_ID64_DRAFT.npy','FIXED_RANDOM_ID64.npy')]:sf.put(str(source),base+'/'+name)
        seed={1:0,3:1,4:2}[i]
        with sf.open(base+'/LOCAL_QUEUE.json','w') as f:f.write(json.dumps(dict(max_workers=2,jobs=[dict(dataset='lastfm',arm=a,seed=seed) for a in ['M00','M10','M01','M11']])))
        if i==4:
            peers=[]
            for index,seed in [(1,0),(3,1)]:
                e=entries()[index-1].copy();assert e['host'].split('.')[-1] in ['66','78'];e['seed']=seed;peers.append(e)
            with sf.open(base+'/.cache_peers_private.json','w') as f:f.write(json.dumps(peers))
            sf.chmod(base+'/.cache_peers_private.json',0o600)
        sf.close()
    finally:c.close()
    return dict(server=i,lastfm_seed=seed)

def main():
    release=dict(approved=True,authority='User2026-10-25: 缺少的内容就进行补充而不是直接不训练了; complete the sixth network rather than defer it',
        scope='LastFM fixed TARGET_FACT_GROUP_V2 prepared train/validation protocol; all4factorial arms,3pairedseeds20epochs; no test',
        target='r0 user->artist',primary='existing HGB-style first-positive source-relation grouped MRR',negative='fixed legal user/artist negatives; exclude source public train facts only; test never read',
        features='same frozen random-ID64 seed20261063 all4arms/all3seeds; native attributes absent; no native semantic claim',
        draft_sha256=hashlib.sha256((DRAFT/'VISIBLE_TYPED_DRAFT.npz').read_bytes()).hexdigest(),random_x_sha256=hashlib.sha256((DRAFT/'FIXED_RANDOM_ID64_DRAFT.npy').read_bytes()).hexdigest())
    (LF/'PROTOCOL_RELEASE.json').write_text(json.dumps(release,indent=2,ensure_ascii=False),encoding='utf8')
    (LF/'MATCHING_REFERENCES.json').write_text(json.dumps(dict(lastfm={str(s):[] for s in range(3)}),indent=2),encoding='utf8')
    freeze=json.loads((SRC/'SOURCE_FREEZE.json').read_text(encoding='utf8'))
    for p in LF.glob('*.py'):freeze['files'][str(p.relative_to(REPO)).replace('\\','/')]=hashlib.sha256(p.read_bytes()).hexdigest()
    (LF/'SOURCE_FREEZE.json').write_text(json.dumps(freeze,indent=2),encoding='utf8')
    with concurrent.futures.ThreadPoolExecutor(3) as pool:rows=list(pool.map(one,[1,3,4]))
    code=r'''
from pathlib import Path
import subprocess,sys,json
P=Path.home()/'DCDLP-main/CONTEXT_ATTRIBUTION_20261025/lastfm'
assert not (P/'COORDINATOR_STATUS.json').exists()
with (P/'coordinator.log').open('a') as f:q=subprocess.Popen([sys.executable,str(P/'coordinator65.py')],cwd=str(P),stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
print(json.dumps(dict(state='LASTFM_PREPARATION_DETACHED',pid=q.pid,test_opened=False)))
'''
    result=remote(4,code,python=PY[4]);assert result['exit']==0,result
    (OUT/'LASTFM_SUPPLEMENT_LAUNCH.json').write_text(json.dumps(dict(deployment=rows,launch=result,protocol=release),indent=2,ensure_ascii=False),encoding='utf8')
    dest=OUT/'lastfm';dest.mkdir(exist_ok=True)
    for p in LF.iterdir():
        if p.is_file():shutil.copy2(str(p),str(dest/p.name))
    print(json.dumps(dict(datasets=6,expected_cells=72,reused=39,new_fits=33,lastfm_cells=12,result=result)))
if __name__=='__main__':main()
