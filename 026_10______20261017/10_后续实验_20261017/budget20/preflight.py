import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import budget20_common as b

schedules = b.prepare_schedules()
references = b.prepare_references()
arms = {}
for arm in ('D_CONTEXT', 'FIXED_CONTEXT', 'COUNT_CONTEXT'):
    v, model, pred, opt, data, tr, scope, a, stores, audit = b.make('cora', 0, arm)
    ref, path = b._load_reference('cora', 0, arm)
    arms[arm] = dict(
        initial_hash_match=audit['initial_full_model_hash'] == ref['parameter_audit']['initial_full_model_hash'],
        added_parameters=audit['added_parameters'],
        total_parameters=audit['total_parameters'],
        sanity=audit['sanity'],
        reference=str(path),
    )
    del v, model, pred, opt, data, tr, scope, a, stores, audit
    import torch
    torch.cuda.empty_cache()
print(json.dumps(dict(state='OK', schedule_count=len(schedules['schedules']),
                      reference_count=len(references['files']), arms=arms)))
