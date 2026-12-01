"""Volume-weighted moving average over a list of closes and volumes.

Vectorized with NumPy cumulative sums. The summation order is the same as the earlier
prefix-sum loop, so the results agree with it to floating point."""
from __future__ import annotations

import numpy as np


def vwma(closes: list[float], volumes: list[float], window: int) -> list[float | None]:
    c = np.asarray(closes, dtype=float)
    v = np.asarray(volumes, dtype=float)
    n = c.size
    out: list[float | None] = [None] * n
    if n == 0 or window > n:
        return out
    pcv = np.concatenate(([0.0], np.cumsum(c * v)))   # prefix sums (sequential order == old loop)
    pv = np.concatenate(([0.0], np.cumsum(v)))
    cv = pcv[window:] - pcv[:n - window + 1]
    vv = pv[window:] - pv[:n - window + 1]
    with np.errstate(invalid="ignore", divide="ignore"):
        res = np.where(vv > 0, cv / vv, np.nan)        # vv>0 guard identical to old `if vv > 0`
    full = np.full(n, np.nan)
    full[window - 1:] = res
    return [None if np.isnan(x) else float(x) for x in full]
