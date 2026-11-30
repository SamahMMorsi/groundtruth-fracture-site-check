import os
import sys

import numpy as np
import pytest
from statsmodels.stats.proportion import confint_proportions_2indep, proportion_confint

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gtsc.stats import cluster_bootstrap, newcombe_diff, site_mix, wilson  # noqa: E402


@pytest.mark.parametrize("x,n", [(0, 10), (5, 10), (10, 10), (219, 257)])
def test_wilson_matches_statsmodels(x, n):
    lo, hi = wilson(x, n)
    slo, shi = proportion_confint(x, n, alpha=0.05, method="wilson")
    assert lo == pytest.approx(slo, abs=1e-12)
    assert hi == pytest.approx(shi, abs=1e-12)


@pytest.mark.parametrize("x1,n1,x2,n2", [(56, 70, 48, 80), (200, 257, 400, 450), (4, 4, 0, 3), (2, 4, 2, 2)])
def test_newcombe_matches_statsmodels(x1, n1, x2, n2):
    d, lo, hi = newcombe_diff(x1, n1, x2, n2)
    slo, shi = confint_proportions_2indep(x1, n1, x2, n2, method="newcomb", compare="diff")
    assert lo == pytest.approx(slo, abs=1e-12)
    assert hi == pytest.approx(shi, abs=1e-12)


def test_newcombe_1998_example():
    d, lo, hi = newcombe_diff(56, 70, 48, 80)
    assert lo == pytest.approx(0.0524, abs=5e-5)
    assert hi == pytest.approx(0.3339, abs=5e-5)


def test_site_mix_endpoints():
    assert site_mix(0.0, 0.5, 1.0) == 1.0
    assert site_mix(1.0, 0.5, 1.0) == 0.5


def test_bootstrap_deterministic():
    pp = [[1, 1, 0, 1], [0, 1, 1, 1], [1, 1, 1, 1], [0, 0, 1, 1]]
    a = cluster_bootstrap(pp, n_boot=50)
    b = cluster_bootstrap(pp, n_boot=50)
    for k in a:
        assert np.array_equal(a[k], b[k], equal_nan=True)
