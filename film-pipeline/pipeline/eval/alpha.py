"""Krippendorff's alpha for nominal, ordinal and interval data.

Pure Python, following Krippendorff (2011), "Computing Krippendorff's
Alpha-Reliability". Data is a reliability matrix: a list of units, each a
list of the values the coders gave it (None for a missing value). Units with
fewer than two values are not pairable and are dropped.
"""
from collections import Counter
from itertools import permutations

METRICS = ("nominal", "ordinal", "interval")


def _pairable(units):
    out = []
    for u in units:
        vals = [v for v in u if v is not None]
        if len(vals) >= 2:
            out.append(vals)
    return out


def _coincidences(units):
    o = Counter()
    for vals in units:
        m = len(vals)
        for i, j in permutations(range(m), 2):
            o[(vals[i], vals[j])] += 1.0 / (m - 1)
    return o


def _delta_fn(metric, n_c, values):
    if metric == "nominal":
        return lambda c, k: 0.0 if c == k else 1.0
    if metric == "interval":
        return lambda c, k: float(c - k) ** 2
    if metric == "ordinal":
        order = sorted(values)
        rank = {v: i for i, v in enumerate(order)}

        def delta(c, k):
            if c == k:
                return 0.0
            lo, hi = sorted((rank[c], rank[k]))
            s = sum(n_c[order[g]] for g in range(lo, hi + 1))
            return (s - (n_c[c] + n_c[k]) / 2.0) ** 2

        return delta
    raise ValueError(f"unknown metric {metric!r}; use one of {METRICS}")


def alpha(units, metric="ordinal"):
    """Return Krippendorff's alpha, or None when it is undefined.

    Undefined means fewer than two pairable values, or no variation at all
    (every value identical), where expected disagreement is zero.
    """
    units = _pairable(units)
    o = _coincidences(units)
    n_c = Counter()
    for (c, _k), w in o.items():
        n_c[c] += w
    n = sum(n_c.values())
    if n < 2:
        return None
    values = list(n_c)
    delta = _delta_fn(metric, n_c, values)
    d_o = sum(w * delta(c, k) for (c, k), w in o.items())
    d_e = sum(n_c[c] * n_c[k] * delta(c, k) for c in values for k in values) / (n - 1)
    if d_e == 0:
        return None
    return 1.0 - d_o / d_e


def pairable_count(units):
    return len(_pairable(units))
