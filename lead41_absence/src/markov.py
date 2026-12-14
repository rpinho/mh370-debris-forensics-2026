"""Empirical seasonal Markov chain (1 deg, T = 5 d) from GDP drifters, with coast-region beaching hazards."""
import numpy as np
import pandas as pd
import scipy.sparse as sp
import coasts as C

T = 5
NC = C.NX * C.NY
EXIT = NC            # index of the exit state
REG = C.REGIONS
RIDX = {r: k for k, r in enumerate(REG)}
SEASON_OF_MONTH = np.array([0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 0])  # DJF, MAM, JJA, SON  (index month-1)
MIN_SEASON, MIN_ALL = 10, 3


def month_of_day(d):
    return pd.to_datetime(np.asarray(d), unit="D").month.values


def prepare(fx, dr, grid, drogue=1):
    """Return dict of per-transition, per-day and per-grounding arrays (drogue=1 undrogued, 0 drogued)."""
    region = grid["region"].ravel()
    coastal = grid["coastal"].ravel()
    rcode = np.array([RIDX.get(r, -1) if c else -1 for r, c in zip(region, coastal)])
    fx = fx.sort_values(["did", "t"]).reset_index(drop=True)
    did = fx.did.values; t = fx.t.values; und = fx.und.values
    cell = C.cell_of(fx.lat.values, fx.lon.values)
    dmap = dr.set_index("did")
    edge = dmap.edge.reindex(np.unique(did)).values
    grounded = dmap.grounded.reindex(np.unique(did)).values
    uniq, start = np.unique(did, return_index=True)
    stop = np.r_[start[1:], len(did)]
    dindex = np.searchsorted(uniq, did)
    # transitions k -> k+T (same drifter, exactly T days later; daily unique fixes => contiguous)
    k = np.arange(len(did) - T)
    ok = (did[k + T] == did[k]) & (t[k + T] - t[k] == T) & (und[k] == drogue) & (cell[k] >= 0)
    ti, tj = cell[k[ok]], cell[k[ok] + T]
    tj = np.where(tj < 0, EXIT, tj)
    tk = k[ok]
    # exits: last T days of a track that ends at the data-box edge
    lastk = stop - 1
    ex_i, ex_k = [], []
    for dI in np.where(edge.astype(bool))[0]:
        a, b = start[dI], stop[dI]
        kk = np.arange(max(a, b - T), b)
        kk = kk[(t[b - 1] - t[kk] < T) & (und[kk] == drogue) & (cell[kk] >= 0)]
        ex_k.extend(kk)
    ex_k = np.array(ex_k, int)
    tr_i = np.r_[ti, cell[ex_k]]
    tr_j = np.r_[tj, np.full(len(ex_k), EXIT)]
    tr_k = np.r_[tk, ex_k]
    tr_d = dindex[tr_k]
    tr_s = SEASON_OF_MONTH[month_of_day(t[tr_k]) - 1]
    tr_y = pd.to_datetime(t[tr_k], unit="D").year.values
    # coastal days (for hazard denominator)
    okd = (und == drogue) & (cell >= 0)
    dr_c = np.where(okd, rcode[np.clip(cell, 0, NC - 1)], -1)
    m = dr_c >= 0
    day_d, day_r, day_y = dindex[m], dr_c[m], pd.to_datetime(t[m], unit="D").year.values
    # groundings: end cell -> nearest coastal cell in 3x3 neighbourhood
    g_d, g_r, g_y = [], [], []
    nomatch = 0
    for dI in np.where(grounded.astype(bool))[0]:
        e = stop[dI] - 1
        if und[e] != drogue or cell[e] < 0:
            continue
        j0, i0 = divmod(cell[e], C.NX)
        cand = [(j0 + dj) * C.NX + (i0 + di) for dj in (0, -1, 1) for di in (0, -1, 1)
                if 0 <= j0 + dj < C.NY and 0 <= i0 + di < C.NX]
        cand = [c for c in cand if rcode[c] >= 0]
        if not cand:
            nomatch += 1
            continue
        g_d.append(dI); g_r.append(rcode[cand[0]]); g_y.append(pd.Timestamp(t[e], unit="D").year)
    return dict(tr_i=tr_i, tr_j=tr_j, tr_d=tr_d, tr_s=tr_s, tr_y=tr_y, day_d=day_d, day_r=day_r, day_y=day_y,
                g_d=np.array(g_d, int), g_r=np.array(g_r, int), g_y=np.array(g_y, int), ndrift=len(uniq),
                rcode=rcode, lf=grid["lf"].ravel(), nomatch=nomatch, uniq=uniq)


def _w(w, idx):
    return np.ones(len(idx)) if w is None else w[idx]


def matrices(pr, w=None, year_ok=None, hazard="empirical", shuffle_rng=None):
    """Seasonal transition matrices (list of 4 CSR, (NC+1)x(NC+1)) and per-cell 5-day beaching prob b."""
    yk = (lambda y: np.ones(len(y), bool)) if year_ok is None else year_ok
    m = yk(pr["tr_y"])
    i, j, s = pr["tr_i"][m], pr["tr_j"][m], pr["tr_s"][m]
    wt = _w(w, pr["tr_d"][m])
    if shuffle_rng is not None:   # null transport: destinations shuffled across all transitions
        j = shuffle_rng.permutation(j)
    allc = sp.csr_matrix((wt, (i, j)), shape=(NC + 1, NC + 1))
    nall = np.asarray(allc.sum(1)).ravel()
    Ps = []
    for q in range(4):
        mq = s == q
        cq = sp.csr_matrix((wt[mq], (i[mq], j[mq])), shape=(NC + 1, NC + 1))
        nq = np.asarray(cq.sum(1)).ravel()
        use_q = nq >= MIN_SEASON
        use_a = (~use_q) & (nall >= MIN_ALL)
        Dq = sp.diags(np.where(use_q, 1 / np.maximum(nq, 1e-12), 0))
        Da = sp.diags(np.where(use_a, 1 / np.maximum(nall, 1e-12), 0))
        P = (Dq @ cq + Da @ allc).tolil()
        nodata = np.where(~use_q & ~use_a)[0]
        for r in nodata:
            P[r, EXIT] = 1.0
        Ps.append(P.tocsr())
    # hazards
    rc = pr["rcode"]
    if hazard == "landfrac":
        b = np.where(rc >= 0, pr["lf"], 0.0)
        b = np.where((rc >= 0) & (b == 0), 0.05, b)   # island cells with lf 0 at 0.1 deg sampling
        return Ps, b, None
    md = yk(pr["day_y"]); mg = yk(pr["g_y"])
    days = np.bincount(pr["day_r"][md], weights=_w(w, pr["day_d"][md]), minlength=len(REG))
    G = np.bincount(pr["g_r"][mg], weights=_w(w, pr["g_d"][mg]), minlength=len(REG))
    S = days / T
    b_all = G.sum() / max(S.sum(), 1e-9)
    rate = (G + 2.0) / (S + 2.0 / b_all)      # per 5-day step (amendment A1)
    bc = 1.0 - np.exp(-rate)
    b = np.where(rc >= 0, bc[np.clip(rc, 0, None)], 0.0)
    return Ps, b, dict(G=G, S=S, b_all=b_all, bc=bc)


class Chain:
    def __init__(self, Ps, b, rcode):
        self.PT = [P.T.tocsr() for P in Ps]
        self.b = np.r_[b, 0.0]
        self.rc = np.r_[rcode, -1]
        self.R = len(REG)
        self.M = sp.csr_matrix((np.ones((self.rc >= 0).sum()), (self.rc[self.rc >= 0], np.where(self.rc >= 0)[0])),
                               shape=(self.R, NC + 1))

    def run(self, X0, start_day, nsteps):
        """X0: (NC, K) initial distributions (K start bins). Returns beached (nsteps, K, R)."""
        K = X0.shape[1]
        X = np.zeros((NC + 1, K)); X[:NC] = X0
        out = np.zeros((nsteps, K, self.R))
        days = start_day + T * np.arange(nsteps)
        seas = SEASON_OF_MONTH[month_of_day(days) - 1]
        bb = self.b[:, None]
        for n in range(nsteps):
            beach = X * bb
            out[n] = (self.M @ beach).T
            X = self.PT[seas[n]] @ (X - beach)
            X[EXIT] = 0.0   # drop exited mass (absorbing, not tracked)
        return out
