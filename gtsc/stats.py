"""Statistics (ANALYSIS_PLAN.md §5, §7, frozen)."""
import math

import numpy as np

Z95 = 1.959963984540054  # scipy.stats.norm.isf(0.025)
BOOT_SEED = 20261130
BOOT_N = 2000


def wilson(x, n, z=Z95):
    """Wilson score interval for x successes of n. Returns (low, high)."""
    if n <= 0:
        raise ValueError("n must be positive")
    p = float(x) / n
    denom = 1.0 + z * z / n
    centre = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def newcombe_diff(x1, n1, x2, n2, z=Z95):
    """Newcombe hybrid score CI (method 10) for p1 - p2. Returns (diff, low, high)."""
    p1, p2 = float(x1) / n1, float(x2) / n2
    l1, u1 = wilson(x1, n1, z)
    l2, u2 = wilson(x2, n2, z)
    d = p1 - p2
    low = d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2)
    high = d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
    return d, low, high


def site_mix(w, se_first, se_follow):
    """S(w) = w * Se_first + (1 - w) * Se_follow-up."""
    return w * se_first + (1.0 - w) * se_follow


def cluster_bootstrap(per_patient, n_boot=BOOT_N, seed=BOOT_SEED):
    """Patient-cluster bootstrap of the group sensitivities.

    per_patient: array (n_patients, 4) of [det_first, pos_first, det_follow,
    pos_follow], rows in ascending patient_id order. Children are resampled
    with replacement with numpy.random.default_rng(seed).integers.
    Returns dict of arrays (length n_boot): overall, first, follow, diff;
    a resample with no positives in a group gives NaN for it.
    """
    arr = np.asarray(per_patient, dtype=float)
    n = arr.shape[0]
    rng = np.random.default_rng(seed)
    out = {"overall": np.empty(n_boot), "first": np.empty(n_boot),
           "follow": np.empty(n_boot), "diff": np.empty(n_boot)}
    for b in range(n_boot):
        s = arr[rng.integers(0, n, n)].sum(axis=0)
        f = s[0] / s[1] if s[1] > 0 else np.nan
        u = s[2] / s[3] if s[3] > 0 else np.nan
        tot = s[1] + s[3]
        out["overall"][b] = (s[0] + s[2]) / tot if tot > 0 else np.nan
        out["first"][b] = f
        out["follow"][b] = u
        out["diff"][b] = f - u
    return out


def percentile_ci(values):
    """Percentile 95% CI (numpy linear interpolation), ignoring NaN."""
    v = np.asarray(values, dtype=float)
    lo, hi = np.nanpercentile(v, [2.5, 97.5])
    return float(lo), float(hi)
