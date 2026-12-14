"""Shared setup: arc bins, start vectors, arrival arrays a[L, step, region]."""
import os
import numpy as np
import coasts as C, data, markov as M, arc

ROOT = C.ROOT
BINS = [(-40 + 2 * k, -38 + 2 * k) for k in range(10)]
BIN_LABELS = ["%d-%dS" % (-hi, -lo) for lo, hi in BINS]
START_DAY = 16137            # 2014-03-08
END_DAY = 17531              # 2017-12-31
NSTEPS = (END_DAY - START_DAY) // M.T + 1
STEP_DAYS = START_DAY + M.T * np.arange(NSTEPS)
FLAPERON_DAY = 16645         # 2015-07-29


def start_matrix():
    lats, lons = arc.arc_points(-40, -20, 0.05)
    X0 = np.zeros((M.NC, len(BINS)))
    for k, (lo, hi) in enumerate(BINS):
        m = (lats >= lo) & (lats < hi)
        cells = C.cell_of(lats[m], lons[m])
        np.add.at(X0[:, k], cells, 1.0 / m.sum())
    return X0


_cache = {}


def setup(drogue=1):
    key = drogue
    if key not in _cache:
        grid = C.build()
        fx, dr = data.build()
        pr = M.prepare(fx, dr, grid, drogue=drogue)
        _cache[key] = (grid, pr)
    return _cache[key]


def arrivals(pr, w=None, year_ok=None, hazard="empirical", shuffle_rng=None, X0=None):
    Ps, b, info = M.matrices(pr, w=w, year_ok=year_ok, hazard=hazard, shuffle_rng=shuffle_rng)
    ch = M.Chain(Ps, b, pr["rcode"])
    X0 = start_matrix() if X0 is None else X0
    out = ch.run(X0, START_DAY, NSTEPS)      # (nsteps, K, R)
    return np.transpose(out, (1, 0, 2)), info  # (K, nsteps, R)


def arrivals_mixed(pr_transport, pr_hazard):
    """Transport from one drifter class, beaching hazard from another (drogued sensitivity, amendment A4)."""
    Ps, _, _ = M.matrices(pr_transport)
    _, b, _ = M.matrices(pr_hazard)
    ch = M.Chain(Ps, b, pr_hazard["rcode"])
    out = ch.run(start_matrix(), START_DAY, NSTEPS)
    return np.transpose(out, (1, 0, 2))
