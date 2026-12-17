"""No test members decompressed; retrospective known-heldout-negative audit."""
import json,hashlib
from pathlib import Path
import numpy as np
TASK=Path(__file__).resolve().parent;ROOT=TASK.parent;RUN=TASK/'runtime'

def audit():
    report={'test_opened':False,'validation_labels_used_to_change_sampler_or_features':False,'datasets':{}}
    for ds in ('cora','pubmed'):
        p=ROOT/'HYPERGRAPH_RESEARCH/PBD_V30B/sealed_inputs'/f'{ds}.npz'
        # Explicit allowlist: never enumerate or decompress old test arrays.
        with np.load(p,allow_pickle=False) as z:a={k:z[k] for k in ('x','train','valid_pos','valid_neg')}
        n=len(a['x'])
        def key(e):e=np.sort(e.reshape(-1,2),1);return e[:,0]*n+e[:,1]
        tk=np.unique(key(a['train']));vk=np.unique(key(a['valid_pos']));assert len(np.intersect1d(tk,vk))==0
        assert np.isfinite(a['x']).all()
        counts={}
        for seed in range(3):
            path=RUN/'cache/data/EXTENDED'/ds/f'negatives_seed{seed}.npy'
            if not path.exists():continue
            schedule=np.load(path,mmap_mode='r');num=len(a['train']);per=[]
            for ep in range(20):
                nk=key(schedule[ep,:num]);assert not np.isin(nk,tk).any(),'KNOWN_TRAIN_POSITIVE_SAMPLED'
                per.append({'epoch':ep+1,'negative_occurrences':len(nk),'known_validation_positive_occurrences':int(np.isin(nk,vk).sum())})
            counts[str(seed)]=per
        report['datasets'][ds]={'train_positive_count':len(a['train']),'valid_positive_count':len(a['valid_pos']),'validation_negative_shape':list(a['valid_neg'].shape),'train_valid_positive_overlap':0,'input_hashes':{k:hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest() for k,v in a.items()},'scheduled_negative_audit':counts,'caveat':'An unchanged train-visible negative sampler can hit held-out positives. Counts are retrospective diagnostics only. True false-negative prevalence cannot be established without forbidden unknown labels. COS uses existing transductive attributes; upstream dataset feature provenance has not been independently reconstructed.'}
    (RUN/'DATA_VISIBILITY_AUDIT.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(json.dumps({d:{'split_disjoint':True,'seeds_audited':len(v['scheduled_negative_audit'])} for d,v in report['datasets'].items()}))

if __name__=='__main__':audit()
