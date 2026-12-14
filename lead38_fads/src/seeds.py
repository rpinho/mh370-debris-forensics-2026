"""Seed / resampling spread for S1, S2 and controls C1/C2 (task added 2026-12-14; reporting only, no new decision rule).

For each seed s: resample drifters by drifter_id with replacement (rng = default_rng(s)), rebuild the 5-day pair
matrices of classes D, U, U+1%, U+2% (pairs weighted by drifter multiplicity == duplicating drifters), then
  S1: P(first reach Reunion/Mauritius <= 508 d), P(first reach Mozambique/Tanzania <= 730 d) per start latitude;
  S2: strict-set logL (window W=180 d) and logL_cum: best latitude, support (max - 2), R = max - min;
  C1/C2 at the real strict N, per class, with the class's own half-A (inference) / half-B (generator) matrices
      built from the same resample (controls rng = default_rng(1000 + s)): median |error|, coverage, null R p95.
Frozen verdict per class (FREEZE.md decision rule): latitude claim only if C1 for class U passes at the real N
(median |err| <= 3 deg and coverage >= 0.80) AND the class's R exceeds its null p95; otherwise inconclusive.
The frozen C2 null exists for U and D; the U+1%/U+2% nulls here are the same construction, labelled as an extension.
seed 'base' = no resampling (all weights 1), controls rng = default_rng(2000).

Usage: python src/seeds.py base 0 1 ... 9   (resumable: results/seeds/seed_<s>.json)
       python src/seeds.py --summary        -> results/seed_spread.json
"""
import os, sys, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M
import controls as C
import score as S
import timetable as T

OUT = os.environ.get("SEEDS_OUT", os.path.join(M.LEAD, "results", "seeds"))
CLASSES = {'D': ('D', 0.0), 'U': ('U', 0.0), 'U+1%': ('U', 0.01), 'U+2%': ('U', 0.02)}
NREP = int(os.environ.get("SEEDS_NREP", 1000))
NPART = int(os.environ.get("SEEDS_NPART", 4000))
NCDF_S2 = 230      # 1150 d: covers the strict set (latest 1056 d)


def base_pairs():
    g = M.load_gdp()
    wind = M.wind_clim()
    out = {}
    for name, (cls, a) in CLASSES.items():
        cs, ce, ids = M.pairs(g, cls, None, a, None, wind if a > 0 else None, return_ids=True)
        out[name] = (cs, ce, ids)
    return out, np.unique(g['drifter_id'])


def matrices(bp, mult, ocean, coastal):
    """mult: dict drifter_id -> multiplicity (None = all 1). Returns {name: {None: P, 0: PA, 1: PB}}."""
    mats = {}
    for name, (cs, ce, ids) in bp.items():
        w = np.ones(len(cs)) if mult is None else mult(ids)
        mats[name] = {}
        for half in (None, 0, 1):
            ww = w if half is None else w * ((ids % 2) == half)
            mats[name][half], _ = M.build_matrix(cs, ce, ocean, coastal, weights=ww)
    return mats


def s2_strict(P, starts, coastal, finds, cache):
    ll = 0.0; llc = 0.0
    for _, r in finds.iterrows():
        key = (round(r['_lat'], 4), round(r['_lon'], 4))
        if key not in cache:
            cache[key] = np.cumsum(M.first_passage(P, starts, M.target_near(r['_lat'], r['_lon'], coastal), NCDF_S2), 1)
        F = cache[key]
        ll = ll + np.log(np.maximum(C.EPS, C.window_prob(F, r['_t'])))
        llc = llc + np.log(np.maximum(C.EPS, C.cum_prob(F, r['_t'])))
    return ll, llc


def controls_one(PA, PB, starts, wio, coastal, lats, n, rng):
    """C1 (gen half B, infer half A, same class) and C2 mixture null at N=n."""
    gen = []
    for s in starts:
        hk, hc = C.simulate(PB, s, NPART, C.NSTEP, wio, rng)
        ok = hk >= 0
        gen.append((hk[ok], hc[ok]))
    cells = sorted({int(c) for _, hc in gen for c in hc})
    bank = C.cdf_bank(PA, starts, cells, coastal)
    reach = [len(a[0]) / NPART for a in gen]

    def draw(li, k):
        hk, hc = gen[li]
        if len(hk) == 0:
            return None
        q = rng.integers(0, len(hk), k)
        return [(int(hc[j]), M.DT_DAYS * (hk[j] + 1) + rng.uniform(0, 180)) for j in q]

    err = np.full((len(lats), NREP), np.nan); cov = np.full((len(lats), NREP), np.nan)
    for li in range(len(lats)):
        for r in range(NREP):
            f = draw(li, n)
            if f is None:
                continue
            ll = C.loglik(bank, f)
            err[li, r] = lats[np.argmax(ll)] - lats[li]
            nn, ss = C.support(ll, lats)
            cov[li, r] = float(ss <= lats[li] <= nn)
    Rs = []
    for r in range(NREP):
        f = []
        for _ in range(n):
            d = draw(rng.integers(0, len(lats)), 1)
            if d:
                f += d
        if not f:
            continue
        ll = C.loglik(bank, f); Rs.append(float(ll.max() - ll.min()))
    return {'C1_median_abs_err': float(np.nanmedian(np.abs(err))) if np.isfinite(err).any() else None,
            'C1_coverage': float(np.nanmean(cov)) if np.isfinite(cov).any() else None,
            'C1_n_planted_lats_with_arrivals': int(sum(len(a[0]) > 0 for a in gen)),
            'C1_median_abs_err_by_lat': np.nanmedian(np.abs(err), 1).tolist() if np.isfinite(err).any() else None,
            'C1_coverage_by_lat': np.nanmean(cov, 1).tolist() if np.isfinite(cov).any() else None,
            'null_R_p95': float(np.percentile(Rs, 95)) if Rs else None, 'null_R_p50': float(np.median(Rs)) if Rs else None,
            'null_n_sets': len(Rs), 'reach_wio_frac_halfB': reach}


def run_seed(tag, bp, all_ids, ocean, coastal, lats, starts, finds, tgt, wio):
    f = os.path.join(OUT, f'seed_{tag}.json')
    if os.path.exists(f):
        print('skip', f); return
    t0 = time.time()
    if tag == 'base':
        mult = None; crng = np.random.default_rng(2000)
    else:
        s = int(tag)
        rng = np.random.default_rng(s)
        pick = rng.choice(all_ids, size=len(all_ids), replace=True)
        u, c = np.unique(pick, return_counts=True)
        mult = lambda ids, u=u, c=c: _vec_mult(ids, u, c)
        crng = np.random.default_rng(1000 + s)
    mats = matrices(bp, mult, ocean, coastal)
    n = len(finds)
    res = {'seed': tag, 'n_finds': n, 'lats': lats.tolist(), 'classes': {}}
    for name in CLASSES:
        P = mats[name][None]
        f1 = M.first_passage(P, starts, tgt['Reunion_Mauritius'], 180)
        f2 = M.first_passage(P, starts, tgt['Mozambique_Tanzania'], 180)
        days = M.DT_DAYS * (np.arange(180) + 1)
        pRM = np.cumsum(f1, 1)[:, np.searchsorted(days, 508) - 1]
        pMT = np.cumsum(f2, 1)[:, np.searchsorted(days, 730) - 1]
        ll, llc = s2_strict(P, starts, coastal, finds, {})
        nn, ss = C.support(ll, lats); nc, sc = C.support(llc, lats)
        ctl = controls_one(mats[name][0], mats[name][1], starts, wio, coastal, lats, n, crng)
        res['classes'][name] = {
            'S1_P_RM_508': pRM.tolist(), 'S1_P_MT_730': pMT.tolist(),
            'S2_logL': ll.tolist(), 'S2_best': float(lats[np.argmax(ll)]), 'S2_support_N_S': [nn, ss],
            'S2_R': float(ll.max() - ll.min()),
            'S2_logL_cum': llc.tolist(), 'S2_best_cum': float(lats[np.argmax(llc)]), 'S2_support_cum_N_S': [nc, sc],
            'S2_R_cum': float(llc.max() - llc.min()), 'controls': ctl}
        print(tag, name, 'best', res['classes'][name]['S2_best'], (nn, ss), 'R %.1f' % res['classes'][name]['S2_R'],
              '| cum', res['classes'][name]['S2_best_cum'], '| C1 err/cov', ctl['C1_median_abs_err'],
              None if ctl['C1_coverage'] is None else round(ctl['C1_coverage'], 3),
              '| null p95', None if ctl['null_R_p95'] is None else round(ctl['null_R_p95'], 1),
              '| %.0fs' % (time.time() - t0), flush=True)
    json.dump(res, open(f, 'w'), indent=0)


def _vec_mult(ids, u, c):
    j = np.searchsorted(u, ids)
    j = np.clip(j, 0, len(u) - 1)
    return np.where(u[j] == ids, c[j], 0).astype(float)


def verdicts(r):
    """Apply the frozen decision rule to one seed's result."""
    cu = r['classes']['U']['controls']
    c1_pass = (cu['C1_median_abs_err'] is not None and cu['C1_median_abs_err'] <= 3 and cu['C1_coverage'] >= 0.80)
    out = {}
    for name, x in r['classes'].items():
        p95 = x['controls']['null_R_p95']
        beats = p95 is not None and x['S2_R'] > p95
        beats_cum = p95 is not None and x['S2_R_cum'] > p95
        out[name] = {'C1_U_pass': bool(c1_pass), 'R_gt_null_p95': bool(beats), 'Rcum_gt_null_p95': bool(beats_cum),
                     'verdict': 'latitude claim' if (c1_pass and beats) else 'inconclusive'}
    return out


def summary():
    import glob
    files = sorted(glob.glob(os.path.join(OUT, 'seed_*.json')))
    runs = {json.load(open(f))['seed']: json.load(open(f)) for f in files}
    seeds = [k for k in runs if k != 'base']
    lats = np.array(runs[seeds[0]]['lats'])
    out = {'n_seeds': len(seeds), 'seeds': seeds, 'base': {}, 'spread': {}}

    def stats(v):
        v = np.array([x for x in v if x is not None], float)
        return {'median': float(np.median(v)), 'min': float(v.min()), 'max': float(v.max()), 'n': int(len(v))}

    for name in CLASSES:
        rows = []
        for k in seeds:
            x = runs[k]['classes'][name]; c = x['controls']; v = verdicts(runs[k])[name]
            pRM = np.array(x['S1_P_RM_508']); pMT = np.array(x['S1_P_MT_730'])
            rows.append({'best': x['S2_best'], 'sup_N': x['S2_support_N_S'][0], 'sup_S': x['S2_support_N_S'][1],
                         'R': x['S2_R'], 'p95': c['null_R_p95'], 'best_cum': x['S2_best_cum'], 'R_cum': x['S2_R_cum'],
                         'sup_cum_N': x['S2_support_cum_N_S'][0], 'sup_cum_S': x['S2_support_cum_N_S'][1],
                         'C1_err': c['C1_median_abs_err'], 'C1_cov': c['C1_coverage'],
                         'S1_RM_argmax': float(lats[np.argmax(pRM)]), 'S1_RM_max': float(pRM.max()),
                         'S1_MT_argmax': float(lats[np.argmax(pMT)]), 'S1_MT_max': float(pMT.max()),
                         'S1_RM_n_lats_ge5pct': int((pRM >= 0.05).sum()),
                         **v})
        sp = {k: stats([r[k] for r in rows]) for k in ('best', 'sup_N', 'sup_S', 'R', 'p95', 'best_cum', 'R_cum',
                                                       'sup_cum_N', 'sup_cum_S', 'C1_err', 'C1_cov',
                                                       'S1_RM_argmax', 'S1_RM_max', 'S1_MT_argmax', 'S1_MT_max',
                                                       'S1_RM_n_lats_ge5pct')
              if any(r[k] is not None for r in rows)}
        sp['frac_R_gt_null_p95'] = float(np.mean([r['R_gt_null_p95'] for r in rows]))
        sp['frac_Rcum_gt_null_p95'] = float(np.mean([r['Rcum_gt_null_p95'] for r in rows]))
        sp['frac_C1_U_pass'] = float(np.mean([r['C1_U_pass'] for r in rows]))
        sp['frac_verdict_latitude_claim'] = float(np.mean([r['verdict'] == 'latitude claim' for r in rows]))
        sp['best_lat_counts'] = {str(b): sum(r['best'] == b for r in rows) for b in sorted({r['best'] for r in rows})}
        sp['best_cum_lat_counts'] = {str(b): sum(r['best_cum'] == b for r in rows) for b in sorted({r['best_cum'] for r in rows})}
        sp['per_seed'] = rows
        out['spread'][name] = sp
        if 'base' in runs:
            x = runs['base']['classes'][name]; c = x['controls']
            out['base'][name] = {'best': x['S2_best'], 'support_N_S': x['S2_support_N_S'], 'R': x['S2_R'],
                                 'null_p95': c['null_R_p95'], 'best_cum': x['S2_best_cum'], 'R_cum': x['S2_R_cum'],
                                 'support_cum_N_S': x['S2_support_cum_N_S'],
                                 'C1_err': c['C1_median_abs_err'], 'C1_cov': c['C1_coverage'],
                                 **verdicts(runs['base'])[name]}
    json.dump(out, open(os.path.join(M.LEAD, 'results', 'seed_spread.json'), 'w'), indent=1)
    for name, sp in out['spread'].items():
        print(name, 'best', sp['best'], 'R', sp['R'], 'p95', sp.get('p95'), 'cum', sp['best_cum'],
              'C1cov', sp.get('C1_cov'), 'fracR>p95', sp['frac_R_gt_null_p95'], 'claim', sp['frac_verdict_latitude_claim'])
    return out


def main(tags):
    os.makedirs(OUT, exist_ok=True)
    ocean, coastal, _ = M.masks()
    lats, lons, starts = M.arc_starts()
    finds, _ = S.load_finds(True)
    tgt = T.targets(coastal)
    _, clo = M.centre(np.arange(M.N))
    wio = coastal & (clo < 60)
    todo = [t for t in tags if not os.path.exists(os.path.join(OUT, f'seed_{t}.json'))]
    if not todo:
        return
    bp, all_ids = base_pairs()
    for t in todo:
        run_seed(t, bp, all_ids, ocean, coastal, lats, starts, finds, tgt, wio)


if __name__ == '__main__':
    if sys.argv[1:] == ['--summary']:
        summary()
    else:
        main(sys.argv[1:])
