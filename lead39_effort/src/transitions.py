"""5-day transition matrices from GDP daily fixes (FREEZE: 1-deg cells, seasonal, undrogued primary)."""
import os
import numpy as np
import scipy.sparse as sp
from common import *

PAIRS_F = os.path.join(CACHE, "pairs.npz")
LAG = STEP_DAYS * 86400
MIN_PAIRS = 5
LOST = NCELL  # extra column index for out-of-domain


def season_of_month(m):
    """0 DJF, 1 MAM, 2 JJA, 3 SON for month 1..12."""
    return (np.asarray(m) % 12) // 3


def load_gdp():
    d = np.load(GDP_NPZ)
    return d["drifter_id"], d["time_sec"], d["lat"].astype(float), d["lon"].astype(float), d["undrogued"]


def build_pairs():
    if os.path.exists(PAIRS_F):
        return dict(np.load(PAIRS_F))
    ids, t, lat, lon, und = load_gdp()
    _, didx = np.unique(ids, return_inverse=True)
    key = didx.astype(np.int64) * 10**10 + t
    tgt = key + LAG
    pos = np.searchsorted(key, tgt)
    pos = np.minimum(pos, len(key) - 1)
    ok = key[pos] == tgt
    i = np.where(ok)[0]; j = pos[ok]
    src = cell_of(lat[i], lon[i]); dst = cell_of(lat[j], lon[j])
    keep = src >= 0
    i, j, src, dst = i[keep], j[keep], src[keep], dst[keep]
    dst = np.where(dst < 0, LOST, dst)
    month = (t[i].astype("datetime64[s]").astype("datetime64[M]").astype(int) % 12) + 1
    out = dict(src=src.astype(np.int32), dst=dst.astype(np.int32), season=season_of_month(month).astype(np.int8),
               und=und[i], drifter=didx[i].astype(np.int32))
    np.savez(PAIRS_F, **out)
    return out


def _count(src, dst, w=None):
    return sp.coo_matrix((np.ones(len(src)) if w is None else w.astype(float), (src, dst)), shape=(NCELL, NCELL + 1)).tocsr()


def matrices(pairs, mode="und", exclude_drifter=None, seasonal=True, weights=None):
    """Return list of 4 (or 1) row-stochastic sparse NCELL x NCELL matrices (lost mass = 1 - rowsum).
    mode: 'und' (undrogued primary), 'drog' (drogued only), 'all'.
    weights: optional per-pair multiplicity (drifter-level bootstrap, src/seeds.py); None = every pair counts once."""
    m = np.ones(len(pairs["src"]), bool)
    if weights is not None:
        m &= weights > 0
    w = (lambda mask: None) if weights is None else (lambda mask: weights[mask])
    if exclude_drifter is not None:
        m &= ~np.isin(pairs["drifter"], np.atleast_1d(exclude_drifter))
    und = pairs["und"]
    sel = {"und": und, "drog": ~und, "all": np.ones_like(und)}[mode]
    C_all_any = _count(pairs["src"][m], pairs["dst"][m], w(m))
    C_all_mode = _count(pairs["src"][m & sel], pairs["dst"][m & sel], w(m & sel))
    seasons = range(4) if seasonal else [None]
    out = []
    for s in seasons:
        ms = m & sel & (pairs["season"] == s) if s is not None else m & sel
        C = _count(pairs["src"][ms], pairs["dst"][ms], w(ms))
        n = np.asarray(C.sum(1)).ravel()
        n_mode = np.asarray(C_all_mode.sum(1)).ravel()
        n_any = np.asarray(C_all_any.sum(1)).ravel()
        use_s = n >= MIN_PAIRS
        use_m = ~use_s & (n_mode >= MIN_PAIRS)
        use_a = ~use_s & ~use_m & (n_any >= MIN_PAIRS)
        D = lambda v: sp.diags(v.astype(float))
        M = D(use_s / np.maximum(n, 1)) @ C + D(use_m / np.maximum(n_mode, 1)) @ C_all_mode \
            + D(use_a / np.maximum(n_any, 1)) @ C_all_any
        M = M.tocsr()[:, :NCELL]  # drop LOST column -> leak
        out.append(M.T.tocsr())   # store transpose for m_next = M^T m
    return out


if __name__ == "__main__":
    p = build_pairs()
    print("pairs", len(p["src"]), "undrogued frac", p["und"].mean(), "lost", (p["dst"] == LOST).mean())
    Ms = matrices(p)
    for s, M in enumerate(Ms):
        cs = np.asarray(M.sum(0)).ravel()
        print("season", s, "rows with mass", (cs > 0).sum(), "mean rowsum of active", cs[cs > 0].mean())
