"""Three focused, dependency-light checks; run directly with Python."""
import numpy as np
from metrics import compute_metrics, fit_clean_threshold


def test_ties():
    p = np.zeros(2)
    n = np.zeros((2, 20))
    m = compute_metrics(p, n, clean_reference=(p, n))
    assert m['meanrank'] == 11.
    assert abs(m['mrr'] - 1. / 11) < 1e-12
    assert abs(m['precision_at_k_positive_count'] - 1. / 21) < 1e-12
    assert abs(m['ap'] - 1. / 21) < 1e-12
    assert m['fixed_clean_threshold_fpr'] == 0.
    assert m['query_rank_flip_fraction'] == 0.


def test_fixed_threshold_transfer():
    n = np.arange(100, dtype=float).reshape(5, 20)
    p = np.full(5, 110.)
    threshold = fit_clean_threshold(p, n)
    assert threshold['threshold'] == 98.
    clean = compute_metrics(p, n, threshold)
    corrupt = compute_metrics(p, n + 100., threshold, (p, n))
    assert clean['fixed_clean_threshold_fpr'] == .01
    assert corrupt['fixed_clean_threshold_fpr'] == 1.
    assert corrupt['threshold']['threshold'] == 98.  # Never re-fit on corruption.
    assert corrupt['query_rank_worsened_fraction'] == 1.
    assert corrupt['brier'] >= 0 and np.isfinite(corrupt['ce'])


def test_shape_rejection():
    for n in [np.zeros(40), np.zeros((2, 19)), np.zeros((1, 40))]:
        try:
            compute_metrics(np.ones(2), n, fixed_threshold=0.)
        except ValueError:
            pass
        else:
            raise AssertionError('malformed negative shape accepted')


def test_roc_exploratory_consistency():
    n = np.zeros((2, 20))
    p = np.ones(2)
    perfect = compute_metrics(p, n, clean_reference=(p, n))
    for key in ('recall_at_fpr001_exploratory',
                'recall_at_fpr005_exploratory', 'mean_tpr_fpr_le_001'):
        assert perfect[key] == 1.
    # Every score ties: achievable ROC threshold points have recall 0 or 1;
    # envelope at either low FPR is zero, while trapezoidal ROC interpolates.
    tied = compute_metrics(n[:, 0], n, fixed_threshold=0.)
    assert tied['recall_at_fpr001_exploratory'] == 0.
    assert tied['recall_at_fpr005_exploratory'] == 0.
    assert abs(tied['mean_tpr_fpr_le_001'] - .005) < 1e-12


if __name__ == '__main__':
    test_ties()
    test_fixed_threshold_transfer()
    test_shape_rejection()
    test_roc_exploratory_consistency()
    print('PASS: ties, frozen clean threshold transfer, invalid shape rejection, ROC consistency')
