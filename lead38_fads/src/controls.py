"""Controls C1-C3 of FREEZE.md: held-out planted-start recovery, mixture (shuffled start latitude) null, class cross-test.
Usage: python src/controls.py N [N ...]   (number of finds per synthetic set)"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M

W = 36          # 180 days in 5-day steps
EPS = 1e-6
NSTEP = 180     # generator horizon: arrivals within 900 d (FREEZE)
NCDF = 260      # CDF horizon 1300 d: must cover arrival + 180 d residence and the latest real find (1164 d, D31 in the "all" set)
RES = os.path.join(M.LEAD, 'results')


def simulate(P, start, n, nsteps, absorb, rng):
    """Particle paths on the chain; returns (step index of first entry into absorb, cell) or (-1, -1)."""
    P = P.tocsr()
    indptr, indices, data = P.indptr, P.indices, P.data
    rows = np.repeat(np.arange(P.shape[0]), np.diff(indptr))
    cum = np.zeros_like(data)
    np.add.at(cum, np.arange(len(data)), data)
    cum = np.cumsum(data) - np.repeat(np.concatenate([[0], np.cumsum(data)])[indptr[:-1]], np.diff(indptr))
    gcum = cum + rows                      # monotone across rows: row r occupies (r, r+1]
    absorb = np.append(absorb, False)
    x = np.full(n, start); alive = np.ones(n, bool)
    hit_k = np.full(n, -1); hit_c = np.full(n, -1)
    for k in range(nsteps):
        idx = np.nonzero(alive)[0]
        if len(idx) == 0:
            break
        r = x[idx]
        u = rng.random(len(idx)) * (1 - 1e-12)
        pos = np.searchsorted(gcum, r + u)
        pos = np.minimum(np.maximum(pos, indptr[r]), indptr[r + 1] - 1)
        nxt = indices[pos]
        x[idx] = nxt
        h = absorb[nxt]
        hit_k[idx[h]] = k; hit_c[idx[h]] = nxt[h]
        alive[idx[h]] = False
        alive[idx[nxt == M.LOST]] = False
    return hit_k, hit_c


def cdf_bank(P, starts, cells, coastal):
    """F[c] = first-arrival CDF (nlat, NSTEP) into the 200-km target set around coastal cell c."""
    bank = {}
    for c in cells:
        la, lo = M.centre(c)
        tg = M.target_near(la, lo, coastal)
        bank[int(c)] = np.cumsum(M.first_passage(P, starts, tg, NCDF), axis=1)
    return bank


def window_prob(F, tday):
    """P(first arrival in (t-180, t]) per start latitude; F is CDF at steps k (day 5(k+1))."""
    k1 = int(np.floor(tday / M.DT_DAYS)) - 1
    k0 = k1 - W
    if k1 >= F.shape[1]:
        raise ValueError(f'find at {tday} d is beyond the CDF horizon {M.DT_DAYS * F.shape[1]} d')
    f1 = F[:, k1] if k1 >= 0 else np.zeros(F.shape[0])
    f0 = F[:, k0] if k0 >= 0 else np.zeros(F.shape[0])
    return f1 - f0


def cum_prob(F, tday):
    k1 = int(np.floor(tday / M.DT_DAYS)) - 1
    if k1 >= F.shape[1]:
        raise ValueError(f'find at {tday} d is beyond the CDF horizon')
    return F[:, k1] if k1 >= 0 else np.zeros(F.shape[0])


def loglik(bank, finds, cumulative=False):
    ll = 0.0
    for c, t in finds:
        p = cum_prob(bank[c], t) if cumulative else window_prob(bank[c], t)
        ll = ll + np.log(np.maximum(EPS, p))
    return ll


def support(ll, lats, d=2.0):
    s = lats[ll >= ll.max() - d]
    return float(s.max()), float(s.min())   # northern, southern edge


def run(Ns, seed=38):
    rng = np.random.default_rng(seed)
    ocean, coastal, _ = M.masks()
    lats, lons, starts = M.arc_starts()
    _, clo = M.centre(np.arange(M.N))
    wio = coastal & (clo < 60)
    specs = [('U', 0, 0.0, None), ('U', 1, 0.0, None), ('D', 0, 0.0, None), ('D', 1, 0.0, None)]
    Ps = M.get_matrices(specs)
    npart = 4000
    import pickle
    cf = os.path.join(M.CACHE, f'controls_gen_banks_{seed}_ncdf{NCDF}.pkl')
    if os.path.exists(cf):
        gen, banks = pickle.load(open(cf, 'rb'))
    else:
        gen, banks = make_gen_banks(Ps, starts, wio, coastal, npart, rng)
        pickle.dump((gen, banks), open(cf, 'wb'))
    print('half-B fraction reaching WIO coast <=900 d by planted lat:',
          {cls: [round(len(a[0]) / npart, 3) for a in gen[cls]] for cls in 'UD'}, flush=True)
    out = {'npart_per_lat': npart, 'reach_wio_frac_halfB': {cls: [len(a[0]) / npart for a in gen[cls]] for cls in 'UD'},
           'lats': lats.tolist(), 'results': {}}
    return _run(Ns, rng, lats, gen, banks, out)


def make_gen_banks(Ps, starts, wio, coastal, npart, rng):
    gen = {}
    for cls in 'UD':
        PB = Ps[(cls, 1, 0.0, None)]
        arr = []
        for s in starts:
            hk, hc = simulate(PB, s, npart, NSTEP, wio, rng)
            ok = hk >= 0
            arr.append((hk[ok], hc[ok]))
        gen[cls] = arr
    cells = sorted({int(c) for cls in gen for _, hc in gen[cls] for c in hc})
    banks = {cls: cdf_bank(Ps[(cls, 0, 0.0, None)], starts, cells, coastal) for cls in 'UD'}
    return gen, banks


def _run(Ns, rng, lats, gen, banks, out):

    def draw(cls, li, n):
        hk, hc = gen[cls][li]
        if len(hk) == 0:
            return None
        q = rng.integers(0, len(hk), n)
        return [(int(hc[j]), M.DT_DAYS * (hk[j] + 1) + rng.uniform(0, 180)) for j in q]

    nrep = 1000
    for n in Ns:
        R = {}
        for gcls, icls in (('U', 'U'), ('D', 'D'), ('U', 'D'), ('D', 'U')):
            err = np.full((len(lats), nrep), np.nan); cov = np.zeros((len(lats), nrep), bool)
            width = np.full((len(lats), nrep), np.nan)
            for li in range(len(lats)):
                for r in range(nrep):
                    f = draw(gcls, li, n)
                    if f is None:
                        continue
                    ll = loglik(banks[icls], f)
                    best = lats[np.argmax(ll)]
                    err[li, r] = best - lats[li]
                    nn, ss = support(ll, lats)
                    cov[li, r] = ss <= lats[li] <= nn
                    width[li, r] = nn - ss
            R[f'gen{gcls}_inf{icls}'] = {
                'median_abs_err_by_lat': np.nanmedian(np.abs(err), 1).tolist(),
                'bias_by_lat': np.nanmean(err, 1).tolist(),
                'coverage_by_lat': cov.mean(1).tolist(),
                'median_support_width_by_lat': np.nanmedian(width, 1).tolist(),
                'median_abs_err_all': float(np.nanmedian(np.abs(err))),
                'coverage_all': float(cov.mean()),
            }
        # C2 mixture null (each find from a random start latitude), per inference class = generator class
        for cls in 'UD':
            Rs, bests = [], []
            for r in range(nrep):
                f = []
                for _ in range(n):
                    li = rng.integers(0, len(lats))
                    d = draw(cls, li, 1)
                    if d: f += d
                ll = loglik(banks[cls], f)
                Rs.append(float(ll.max() - ll.min())); bests.append(float(lats[np.argmax(ll)]))
            # same statistic for planted single-latitude sets, for power
            Rp = []
            for r in range(nrep):
                li = rng.integers(0, len(lats)); f = draw(cls, li, n)
                if f is None:          # planted latitude whose half-B chain never reaches the WIO coast
                    continue
                ll = loglik(banks[cls], f); Rp.append(float(ll.max() - ll.min()))
            R[f'null_mixture_{cls}'] = {'R_p50': float(np.median(Rs)), 'R_p95': float(np.percentile(Rs, 95)),
                                        'best_lat_hist': {str(l): bests.count(float(l)) for l in lats},
                                        'planted_R_p50': float(np.median(Rp)),
                                        'planted_R_frac_above_null_p95': float(np.mean(np.array(Rp) > np.percentile(Rs, 95)))}
        out['results'][str(n)] = R
        print(n, json.dumps({k: (v.get('median_abs_err_all'), v.get('coverage_all')) if 'gen' in k else (v['R_p95'], v['planted_R_frac_above_null_p95']) for k, v in R.items()}), flush=True)
    return out


if __name__ == '__main__':
    Ns = [int(x) for x in sys.argv[1:]] or [10, 20]
    out = run(Ns)
    tag = '_'.join(map(str, Ns))
    json.dump(out, open(os.path.join(RES, f'controls_N{tag}.json'), 'w'), indent=1)
