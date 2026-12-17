"""Label-free exact-information check on the already materialized 70% history."""
import hashlib
import itertools
import json
from pathlib import Path
import time
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SOURCE = Path(__file__).resolve().parent / 'runtime/verified_history70/history.npz'
OUT = ROOT / 'result/innovation_strengthening/PAPER_REPRODUCIBILITY_REPLAY_20261017'


def main():
    started = time.monotonic()
    manifest_path = SOURCE.with_name('history_manifest.json')
    manifest = json.loads(manifest_path.read_text(encoding='utf8'))
    actual_hash = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert actual_hash == manifest['sha256']
    with np.load(str(SOURCE), allow_pickle=False) as z:
        ids, offsets, times = z['flat_ids'], z['offsets'], z['times']
    assert int(times.max()) <= manifest['cutoff']
    nodes = sorted(set(ids.tolist()))
    row = {v: i for i, v in enumerate(nodes)}
    max_k = int(np.diff(offsets).max())
    native = np.zeros((len(nodes), max_k + 1), dtype=np.float64)
    projected = np.zeros_like(native)
    tau = max(float(int(times.max()) - int(times.min())), 1.)
    singleton = 0
    projected_occurrences = 0
    for i, t in enumerate(times):
        event = ids[offsets[i]:offsets[i+1]].tolist()
        k = len(event)
        if k < 2:
            singleton += 1
            continue
        weight = float(np.exp(-(int(times.max()) - int(t)) / tau))
        for u in event:
            native[row[u], k] += weight
        for u, v in itertools.combinations(event, 2):
            projected[row[u], k] += weight / (k - 1)
            projected[row[v], k] += weight / (k - 1)
            projected_occurrences += 1
    sn, sp = native @ native.T, projected @ projected.T
    assert np.allclose(native, projected, rtol=1e-12, atol=1e-9)
    assert np.allclose(sn, sp, rtol=1e-12, atol=1e-8)
    result = dict(state='COMPLETE', decision='REJECT_AS_INDEPENDENT_NATIVE_INFORMATION',
                  history_sha256=actual_hash, events=len(times), nodes=len(nodes),
                  singleton_events_excluded=singleton,
                  weighted_size_tagged_pair_occurrences=projected_occurrences,
                  max_activity_absolute_error=float(np.abs(native-projected).max()),
                  max_pair_feature_absolute_error=float(np.abs(sn-sp).max()),
                  endpoint_swap_invariant=bool(np.array_equal(sn, sn.T)),
                  time_scale_rule='one full visible-history duration; no tuning',
                  observation_operator='exact time-stamped weighted dyadic projection WITH native size tags, k>=2',
                  claim_limit='Size tags are side information. No reconstruction claim for plain pairs, static graphs or singleton events.',
                  new_training=False, historical_test_accessed=False, sealed_accessed=False,
                  validation_labels_accessed=False, seconds=time.monotonic()-started)
    old_source = ROOT / 'NATIVE_INFORMATION_AUDIT_20261017/runtime/history.npz'
    if old_source.is_file():
        old_hash = hashlib.sha256(old_source.read_bytes()).hexdigest()
        with np.load(str(old_source), allow_pickle=False) as old:
            arrays_equal = all(np.array_equal(old[k], value) for k, value in
                               (('flat_ids', ids), ('offsets', offsets), ('times', times)))
        result['previous_local_copy_audit'] = dict(file_sha256=old_hash,
            serialized_file_matches_manifest=old_hash == actual_hash,
            all_history_arrays_equal=arrays_equal,
            historical_files_modified=False)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'TEMPORAL_ACTIVITY_PREFLIGHT.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
