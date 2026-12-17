"""Deterministic CN / AA / RA scoring on the canonical test candidates."""
import csv
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = ROOT / 'PAPER_THREE_INNOVATIONS_FINAL_20261017'
OUT = HERE / 'results'
REPORTS = HERE / 'reports'
DATASETS = ('cora', 'pubmed', 'citeseer')
METHODS = ('CN', 'AA', 'RA')


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


f = _load('frozen_formal_common_classical', BASE / 'common.py')
_original_inputs = f.inputs


def authorized_inputs(phase, ds):
    if phase == 'TEST':
        assert (HERE / 'TEST_OPEN_STARTED_CLASSICAL_20261018.json').is_file(), 'CLASSICAL_TEST_AUTHORIZATION_MISSING'
    return _original_inputs(phase, ds)


f.inputs = authorized_inputs


def verify_sources():
    lock = f.read(HERE / 'SOURCE_FREEZE.json')
    for rel, digest in lock['files'].items():
        assert f.sha(HERE / rel) == digest, 'CLASSICAL_SOURCE_CHANGED ' + rel
    f.verify_lock()
    marker = f.read(HERE / 'TEST_OPEN_STARTED_CLASSICAL_20261018.json')
    assert marker['state'] == 'OPEN' and marker['one_pass'] is True
    assert marker['methods'] == list(METHODS)
    return lock


def score_all():
    verify_sources()
    import scipy.sparse as sp
    from sklearn.metrics import roc_auc_score, average_precision_score
    sys.path.insert(0, str(ROOT / 'src'))
    from dcdlp.evaluation.ranking import ranking_metrics

    records = []
    summary = {}
    for ds in DATASETS:
        started = time.time()
        a = f.inputs('TEST', ds)
        formal = f.read(BASE / 'test' / ds / 'seed_0' / 'B0' / 'result.json')
        assert f.ah(a['valid_pos']) == formal['test_positive_hash'], 'TEST_POSITIVE_HASH_CHANGED ' + ds
        assert f.ah(a['valid_neg']) == formal['test_negative_hash'], 'TEST_NEGATIVE_HASH_CHANGED ' + ds
        n = len(a['x'])
        edge = a['train']
        r = np.asarray(edge[:, 0], dtype=np.int64)
        c = np.asarray(edge[:, 1], dtype=np.int64)
        A = sp.csr_matrix((np.ones(len(r), dtype=np.float64), (r, c)), shape=(n, n))
        A = A + A.T
        A.data[:] = 1.0
        deg = np.asarray(A.sum(1)).ravel()
        matrices = {
            'CN': (A @ A).tocsr(),
            'AA': (A @ sp.diags(np.where(deg > 1, 1 / np.log(np.maximum(deg, 2)), 0)) @ A).tocsr(),
            'RA': (A @ sp.diags(np.where(deg > 0, 1 / np.maximum(deg, 1), 0)) @ A).tocsr(),
        }
        pos = a['valid_pos']
        neg = a['valid_neg']
        summary[ds] = {}
        for method in METHODS:
            matrix = matrices[method]
            ps = np.asarray(matrix[pos[:, 0], pos[:, 1]]).ravel()
            ns = np.asarray(matrix[neg[:, :, 0].reshape(-1), neg[:, :, 1].reshape(-1)]).ravel().reshape(neg.shape[:2])
            assert np.isfinite(ps).all() and np.isfinite(ns).all()
            ranking = ranking_metrics(ps, ns)
            flat = np.r_[ps, ns.ravel()]
            labels = np.r_[np.ones(len(ps)), np.zeros(ns.size)]
            metrics = dict(
                mrr=float(ranking['mrr']),
                ce=float((np.logaddexp(0, flat) - labels * flat).mean()),
                hits10=float(ranking['hits10']),
                hits20=float(ranking['hits20']),
                auc=float(roc_auc_score(labels, flat)),
                ap=float(average_precision_score(labels, flat)),
            )
            target = OUT / ds / method
            target.mkdir(parents=True, exist_ok=True)
            np.savez_compressed(target / 'scores.npz', positive=ps, negative=ns)
            row = dict(
                state='COMPLETE', dataset=ds, method=method, split='test',
                metrics=metrics, parameters=0, test_accessed=True, test_scored=True,
                test_positive_hash=formal['test_positive_hash'],
                test_negative_hash=formal['test_negative_hash'],
                test_authorization='TEST_AUTHORIZATION_CLASSICAL_20261018.md',
                score_source='training-only adjacency; test labels used only for metrics',
                ce_note='raw-score logistic CE; not a calibrated probability',
                selection='deterministic; no tuning or result-based selection',
            )
            f.write(target / 'result.json', row)
            summary[ds][method] = metrics
            records.append(dict(dataset=ds, method=method, **metrics))
    reference = {}
    test20 = ROOT / 'TEST20_20261018' / 'reports' / 'RESULTS.json'
    if test20.is_file():
        try:
            reference = {ds: f.read(test20)['means'][ds]['D_CONTEXT']['mrr']['mean'] for ds in DATASETS}
        except Exception:
            reference = {}
    result = dict(state='COMPLETE', task=HERE.name, methods=list(METHODS), datasets=list(DATASETS),
                  records=records, summary=summary, complete_model_20_test_mrr=reference,
                  test_accessed=True, test_reuse=True, parameters=0, no_tuning=True,
                  authorization='TEST_AUTHORIZATION_CLASSICAL_20261018.md',
                  score_source='training-only graph adjacency; canonical test candidates',
                  ce_note='raw-score logistic CE; not calibrated')
    f.write(OUT / 'RESULTS.json', result)
    REPORTS.mkdir(parents=True, exist_ok=True)
    with (REPORTS / 'CLASSICAL_TEST_METRICS.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    lines = ['# CN / AA / RA test results', '',
             'Canonical test candidates; training adjacency only; deterministic; one pass; test reuse disclosed.', '',
             '| Dataset | Method | MRR | CE (raw score) | Hits@10 | Hits@20 | AUC | AP |',
             '|---|---|---:|---:|---:|---:|---:|---:|']
    for row in records:
        lines.append('| {} | {} | {:.6f} | {:.6f} | {:.6f} | {:.6f} | {:.6f} | {:.6f} |'.format(
            row['dataset'], row['method'], row['mrr'], row['ce'], row['hits10'], row['hits20'], row['auc'], row['ap']))
    if reference:
        lines += ['', 'Complete model 20-epoch test MRR (TEST20): ' + ', '.join(
            '{} {:.6f}'.format(ds, reference[ds]) for ds in DATASETS) + '.']
    lines += ['', '## Boundaries', '',
              '- Deterministic heuristics have no optimization seeds; no seed SD.',
              '- CE is computed on raw heuristic scores and is not a calibrated probability.',
              '- Test set is reused; this is not a fresh blind holdout.',
              '- No test labels are used to compute the heuristic scores.',
              '- No tuning, threshold selection, or result-based selection.']
    (REPORTS / 'FINAL_REPORT.md').write_text('\n'.join(lines) + '\n', encoding='utf8')
    (REPORTS / 'C2C_HANDOFF.md').write_text(
        'STATUS: COMPLETE\nTASK: CLASSICAL_TEST_20261018\nMETHODS: CN, AA, RA\nTEST_REUSE: YES (authorized)\n'
        'NO_TUNING: YES\nNEXT: REVIEW_CLASSICAL_TEST_RESULTS\n', encoding='utf8')
    return result
