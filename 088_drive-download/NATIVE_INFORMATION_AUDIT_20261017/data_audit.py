"""CPU-only original-event information audit. Never opens historical datasets."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='8'
from pathlib import Path
import argparse, gzip, hashlib, itertools, json, time, urllib.request
from collections import Counter
import numpy as np
HERE=Path(__file__).resolve().parent
START=time.monotonic()
LAST_DISK_CHECK=0.
BASE='https://raw.githubusercontent.com/arbenson/ScHoLP-Data/master/email-Enron/'
PINS={
 'email-Enron-nverts.txt.gz':'1990254c76b2a6c0d19b9037ea6a311baf10ce7343e46a9be6f242762119f889',
 'email-Enron-simplices.txt.gz':'caa6044fab648c83b8b8ecb6f5051423d321f3f2a7b1f3dc6b6c8e4ace4566ef',
 'email-Enron-times.txt.gz':'8d69352d94655487f029ed0ac3049207fb1c8604786d35a1f2885a3eeee25bcb',
 'README.txt':'d196c8ea5cf61e2b04575a328ddaf213ab17dbfdc8e13f603bbc3c263f6b29fe',
 'DATA-DESCRIPTION.txt':'d441fff6bd1dfe323a7f7a3ee855d2dac7023dab99cf8a837b36f79c729b729c'}

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,value):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp')
    tmp.write_text(json.dumps(value,indent=2)+'\n',encoding='utf8');os.replace(tmp,p)
def gate():
    global LAST_DISK_CHECK
    if time.monotonic()-START>1800:raise RuntimeError('30-minute CPU audit budget exceeded')
    now=time.monotonic()
    if now-LAST_DISK_CHECK>=1:
        if sum(p.stat().st_size for p in HERE.rglob('*') if p.is_file())>1024**3:raise RuntimeError('1 GiB campaign disk cap exceeded')
        LAST_DISK_CHECK=now
def status(state,**extra):write(HERE/'runtime'/'STATUS.json',dict(state=state,seconds=time.monotonic()-START,new_training=False,historical_test_opened=False,**extra))
def packed(events,times):
    lengths=np.asarray([len(e) for e in events],np.int64);offsets=np.r_[0,np.cumsum(lengths)]
    flat=np.concatenate([np.asarray(e,np.int64) for e in events]) if len(events) else np.empty(0,np.int64)
    return dict(flat_ids=flat,offsets=offsets,times=np.asarray(times,np.int64))
def save_npz(path,arrays):
    tmp=Path(str(path)+'.tmp')
    with open(tmp,'wb') as f:np.savez_compressed(f,**arrays)
    os.replace(tmp,path)
def quantile_higher(times,q):
    return int(np.sort(times)[int(np.ceil(q*(len(times)-1)))])

def prepare():
    status('PREPARING');raw=HERE/'raw';raw.mkdir(exist_ok=True);sources=[]
    for name,pin in PINS.items():
        gate();p=raw/name
        if not p.exists():
            tmp=p.with_suffix(p.suffix+'.partial')
            with urllib.request.urlopen(BASE+name,timeout=60) as r:tmp.write_bytes(r.read())
            os.replace(tmp,p)
        actual=sha(p)
        if actual!=pin:raise RuntimeError('Source hash mismatch: '+name)
        sources.append(dict(name=name,url=BASE+name,sha256=actual,bytes=p.stat().st_size))
    def ints(name):return np.fromstring(gzip.decompress((raw/name).read_bytes()).decode('ascii'),sep='\n',dtype=np.int64)
    counts=ints('email-Enron-nverts.txt.gz');ids=ints('email-Enron-simplices.txt.gz');times=ints('email-Enron-times.txt.gz')
    assert len(counts)==len(times) and int(counts.sum())==len(ids) and np.all(counts>0)
    offsets=np.r_[0,np.cumsum(counts)];events=[tuple(sorted(set(ids[offsets[i]:offsets[i+1]].tolist()))) for i in range(len(times))]
    runtime=HERE/'runtime';runtime.mkdir(exist_ok=True)
    save_npz(runtime/'events.npz',packed(events,times))
    cutoffs={str(q):quantile_higher(times,q) for q in (.5,.7,.85)}
    history_indices=np.flatnonzero(times<=cutoffs['0.7'])
    save_npz(runtime/'history.npz',packed([events[i] for i in history_indices],times[history_indices]))
    save_npz(runtime/'history70.npz',packed([events[i] for i in history_indices],times[history_indices]))
    history_manifest=dict(cutoff=cutoffs['0.7'],rule='timestamp <= higher 70-percentile; all same-time events retained together',events=len(history_indices),
       event_file='history.npz',sha256=sha(runtime/'history.npz'),layout=['flat_ids','offsets','times'],content_scope='strict prefix only; no discovery or sealed event members')
    write(runtime/'history_manifest.json',history_manifest)
    inspected_indices=np.flatnonzero(times<=cutoffs['0.85'])
    save_npz(runtime/'history85.npz',packed([events[i] for i in inspected_indices],times[inspected_indices]))
    write(runtime/'history85_manifest.json',dict(cutoff=cutoffs['0.85'],
       rule='timestamp <= higher 85-percentile; all same-time events retained together',events=len(inspected_indices),
       event_file='history85.npz',sha256=sha(runtime/'history85.npz'),layout=['flat_ids','offsets','times'],
       content_scope='inspected prefix only; no post-85% sealed event members'))
    # Post-85% event content is stored without expansion into dyadic labels or scoring.
    sealed_indices=np.flatnonzero(times>cutoffs['0.85'])
    seal=runtime/'sealed';seal.mkdir(exist_ok=True)
    save_npz(seal/'events.npz',packed([events[i] for i in sealed_indices],times[sealed_indices]))
    manifest=dict(dataset='email-Enron',sources=sources,event_count=len(events),unique_native_sets=len(set(events)),
       unique_original_ordered_sequences=len(set(tuple(ids[offsets[i]:offsets[i+1]].tolist()) for i in range(len(times)))),
       provider_unique_simplex_count=1542,unique_count_note='Provider 1542 matches ordered member sequences; unordered mathematical event sets yield 1512. No event is deleted.',nodes=len(set(ids.tolist())),
       event_size_min=min(map(len,events)),event_size_max=max(map(len,events)),duplicate_members_removed=int(len(ids)-sum(map(len,events))),
       raw_time_units='milliseconds per provider; epoch unspecified, no Unix conversion',min_raw_time=int(times.min()),max_raw_time=int(times.max()),
       cutoffs=cutoffs,quantile_method='higher order statistic index ceil(q*(M-1)); groups never split',events_sha256=sha(runtime/'events.npz'),
       node_labels_loaded=False,sender_roles_available=False,raw_event_order_preserved=True,duplicate_events_preserved=True,
       historical_data_loaded=False,historical_test_opened=False,sealed_event_pair_labels_constructed=False,sealed_scores_computed=False,
       layout=['flat_ids','offsets','times'])
    write(runtime/'SOURCE_MANIFEST.json',manifest);status('PREPARED',event_count=len(events));return manifest

def audit():
    if not (HERE/'runtime'/'events.npz').exists():prepare()
    status('AUDITING');runtime=HERE/'runtime';manifest=json.loads((runtime/'SOURCE_MANIFEST.json').read_text())
    with np.load(runtime/'events.npz',allow_pickle=False) as z:flat=z['flat_ids'];offsets=z['offsets'];times=z['times']
    # Only pre-85% members are materialized in the audit; future event content stays untouched.
    c50=manifest['cutoffs']['0.5'];c70=manifest['cutoffs']['0.7'];c85=manifest['cutoffs']['0.85']
    visible_indices=np.flatnonzero(times<=c85)
    events={int(i):tuple(flat[offsets[i]:offsets[i+1]].tolist()) for i in visible_indices}
    unique_t,mult=np.unique(times,return_counts=True);time_mult=dict(zip(unique_t.tolist(),mult.tolist()))
    eligible=[i for i in visible_indices if len(events[int(i)])>=2]
    reconstructable=[int(i) for i in eligible if time_mult[int(times[i])]==1]
    for i in reconstructable:
        gate();projection=tuple(itertools.combinations(events[i],2));recovered=set(v for e in projection for v in e)
        assert recovered==set(events[i])
    def edge_set(indices):
        result=set()
        for i in indices:
            gate();result.update(itertools.combinations(events[int(i)],2))
        return result
    def segment(prefix_cut,end_cut):
        h=[int(i) for i in visible_indices if times[i]<=prefix_cut];w=[int(i) for i in visible_indices if prefix_cut<times[i]<=end_cut]
        past=edge_set(h);future=edge_set(w);warm=set(v for i in h for v in events[i]);novel=future-past
        warm_novel={p for p in novel if p[0] in warm and p[1] in warm}
        return dict(history_events=len(h),window_events=len(w),history_nodes=len(warm),history_unique_pairs=len(past),
          window_unique_pairs=len(future),first_appearance_pairs=len(novel),warm_start_first_appearance_pairs=len(warm_novel),
          cutoff_history=prefix_cut,cutoff_end=end_cut,features_scope='events at or before history cutoff only',
          labels_scope='new pairs in this window absent from all history; duplicates collapsed',future_after_85_processed=False)
    train=segment(c50,c70);discovery=segment(c70,c85)
    all_single=sum(time_mult[int(t)]==1 for t in times)
    timestamp_audit=dict(event_count=len(times),unique_timestamps=len(unique_t),collision_timestamp_groups=int(np.sum(mult>1)),
       maximum_event_multiplicity_at_timestamp=int(mult.max()),singleton_timestamp_event_count=int(all_single),singleton_timestamp_event_fraction=float(all_single/len(times)),
       timestamp_stats_scope='timestamps only across source, including reserved suffix; no reserved members/pair labels inspected',
       inspected_event_scope='timestamp <= 85th-percentile cutoff',inspected_events=len(visible_indices),inspected_size_ge2_events=len(eligible),
       inspected_singleton_timestamp_size_ge2_reconstructed=len(reconstructable),
       reconstruction_condition='Source native event count is known; singleton grouping assumption. Endpoint-union equality does not prove injectivity of timestamped pairs without event-count/size metadata.',
       fraction_of_inspected_size_ge2_proved_reconstructed=float(len(reconstructable)/len(eligible)) if eligible else None,
       inspected_singleton_node_events=sum(len(events[int(i)])<2 for i in visible_indices),
       collision_uniqueness_status='NOT_PROVED; no NP clique cover or unsupported noninvertibility claim')
    boundaries={
      'binary_aggregate':'Only union of pairs is retained; grouping, multiplicity and temporal order can be lost. Exact loss on real data requires separate collision/trade proof.',
      'weighted_aggregate':'Pair co-occurrence counts retained, event partition and timing can still be ambiguous. Counts alone do not establish the mechanism.',
      'time_binned':'Retains pair records per bin; grouping may be ambiguous within bin. No new coarse-bin width is tuned or evaluated here.',
      'full_timestamp':'CONDITIONAL reconstruction only: if it is externally known that exactly one native event of size >=2 occurred at a timestamp, its clique-edge endpoint union recovers that node set. Native event-count metadata is side information. Plain timestamped pairs alone do not establish this singleton grouping: one triple and three dyadic events can have the same pair projection. Singleton-node events are invisible. Collision uniqueness is unresolved here.'}
    feasibility=dict(train_minimum=100,discovery_minimum=80,train_observed=train['warm_start_first_appearance_pairs'],discovery_observed=discovery['warm_start_first_appearance_pairs'],
       pass_gate=train['warm_start_first_appearance_pairs']>=100 and discovery['warm_start_first_appearance_pairs']>=80,
       meaning='predeclared resource/trainability screen, not a statistical significance or efficacy criterion',neural_training_authorized_by_gate=False)
    report=dict(timestamp_audit=timestamp_audit,operators=boundaries,supervision_50_to_70=train,discovery_70_to_85=discovery,trainability=feasibility,
       new_training=False,old_test_opened=False,sealed_suffix_scored=False,seconds=time.monotonic()-START)
    write(runtime/'INFORMATION_AUDIT.json',report)
    text='# Enron native-information CPU audit\n\nNo model training, historical data or historical test access. The post-85% event members are stored but never expanded to pair labels or scored in this audit.\n\n'
    text+='## Timestamp reconstruction\n\n```json\n'+json.dumps(timestamp_audit,indent=2)+'\n```\n\n'
    text+='## Observation operators\n\n'+''.join('- **'+k+'**: '+v+'\n' for k,v in boundaries.items())
    text+='\n## Prospective sample feasibility\n\n```json\n'+json.dumps(dict(train=train,discovery=discovery,feasibility=feasibility),indent=2)+'\n```\n\n'
    text+='This stage does not establish predictive benefit or novelty. The endpoint-union check is conditional on source event-count side information; it does not establish injectivity of plain timestamped pairs. Any claim about information recoverability must state whether native event counts and event-size multisets are supplied to the observation operator. Group identity is not a new algorithm. Cold-start/new-pair scarcity cannot be repaired by mixing repeated-pair forecasting into this task.\n'
    tmp=runtime/'DATA_AUDIT_REPORT.md.tmp';tmp.write_text(text,encoding='utf8');os.replace(tmp,runtime/'DATA_AUDIT_REPORT.md')
    gate();status('AUDIT_COMPLETE',trainability_pass=feasibility['pass_gate']);return report

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['prepare','audit']);args=p.parse_args()
    try:print(json.dumps(prepare() if args.command=='prepare' else audit()),flush=True)
    except Exception as exc:status('STOP_ERROR',error=str(exc));raise
