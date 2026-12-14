"""C4 unit tests. Run: python src/test_model.py"""
import os, sys, json
import numpy as np, scipy.sparse as sp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M, controls as C

def test_rows():
    Ps = M.get_matrices([('U', None, 0.0, None), ('D', None, 0.0, None)])
    for P in Ps.values():
        assert np.allclose(np.asarray(P.sum(1)).ravel(), 1.0)

def test_fp_analytic():
    # chain: a -> a w.p. 0.8, a -> b w.p. 0.2; first passage to b is geometric
    a, b = 100, 101
    rows = [a, a] + list(range(M.N + 1)); cols = [a, b] + list(range(M.N + 1))
    vals = [0.8, 0.2] + [1.0] * (M.N + 1)
    keep = [i for i in range(len(rows)) if not (i >= 2 and rows[i] == a)]
    P = sp.csr_matrix((np.array(vals)[keep], (np.array(rows)[keep], np.array(cols)[keep])), shape=(M.N + 1, M.N + 1))
    tg = np.zeros(M.N, bool); tg[b] = True
    f = M.first_passage(P, np.array([a]), tg, 20)[0]
    k = np.arange(20)
    assert np.allclose(f, 0.2 * 0.8 ** k), f[:4]
    # particle simulator agrees
    rng = np.random.default_rng(0)
    hk, hc = C.simulate(P, a, 20000, 20, tg, rng)
    pk = 0.2 * 0.8 ** k; tmean = (pk * k).sum() / pk.sum()   # mean of the geometric law truncated at 20 steps
    assert abs((hk == 0).mean() - 0.2) < 0.01 and abs(np.mean(hk[hk >= 0]) - tmean) < 0.1

def test_cdf_monotone():
    P = M.get_matrices([('U', None, 0.0, None)])[('U', None, 0.0, None)]
    ocean, coastal, _ = M.masks()
    lats, lons, starts = M.arc_starts()
    F = np.cumsum(M.first_passage(P, starts, M.target_near(-21.1, 55.5, coastal), 180), 1)
    assert (np.diff(F, axis=1) >= -1e-12).all() and F.max() <= 1 + 1e-9

def test_arc():
    a = json.load(open(os.path.join(M.LEAD, 'results/arc7_points.json')))
    d = [p['gc_from_subsat_nmi_sphere'] for p in a['points']]
    assert 2655 < min(d) and max(d) < 2667

def test_window():
    F = np.tile(np.linspace(0, 1, 180), (2, 1))
    p = C.window_prob(F, 500.0)
    assert np.allclose(p, F[0, 99] - F[0, 63])

def test_horizon_guard():
    # bug 5: finds later than the CDF horizon were silently clipped to the last step
    F = np.tile(np.linspace(0, 1, 180), (2, 1))
    for f in (C.window_prob, C.cum_prob):
        try:
            f(F, 1056.0); raise AssertionError('no error past horizon')
        except ValueError:
            pass
    assert C.NCDF * 5 >= 1056 + 5 and C.NCDF * 5 >= 900 + 180

def _wind_ocean(ds):
    # ocean = cells finite in every month except 2014-04/05 (the repaired months), as in shared/src/fill_ascat.py
    u = ds['x_wind'].isel(altitude=0).values
    m = ds.time.values.astype('datetime64[M]').astype(str)
    oth = [k for k, x in enumerate(m) if x not in ('2014-04', '2014-05')]
    return np.isfinite(u[oth]).all(0), u, m


def test_wind_filled():
    # A3: the raw ASCAT file had 0 valid cells in 2014-05 and corrupt 2014-04; the model must read the filled copy,
    # its 2014-05 month must be finite on every ocean cell, and every calendar month of the climatology must use
    # all available years on every ocean cell (no NaN-skipping fallback to fewer years).
    import xarray as xr
    assert os.path.abspath(M.ASCAT).endswith('ascat_wind_2014_2016_filled.nc'), M.ASCAT
    ds = xr.open_dataset(M.ASCAT)
    ocean, u, m = _wind_ocean(ds)
    assert ocean.sum() > 80000
    k = list(m).index('2014-05')
    assert np.isfinite(u[k][ocean]).all() and np.isfinite(ds['y_wind'].isel(altitude=0).values[k][ocean]).all()
    mon = ds.time.dt.month.values
    for var in ('x_wind', 'y_wind'):
        a = ds[var].isel(altitude=0).values
        for c in range(1, 13):
            sel = a[mon == c][:, ocean]
            assert np.isfinite(sel).all(), (var, c, int((~np.isfinite(sel)).sum()))
    U, V, wla, wlo = M.wind_clim()
    assert U.shape[0] == 12 and np.isfinite(U).all() and np.isfinite(V).all()
    for c in range(12):
        assert (np.abs(U[c][ocean]) + np.abs(V[c][ocean]) > 0).all(), c   # no ocean cell zeroed by nan_to_num


def test_wind_raw_was_broken():
    # documents why A3 was needed: the raw file fails the same coverage check in May 2014
    import xarray as xr
    if not os.path.exists(M.ASCAT_RAW):
        print('SKIP test_wind_raw_was_broken: original ASCAT file absent (not shipped; see data/PROVENANCE.md)')
        return
    ds = xr.open_dataset(M.ASCAT_RAW)
    ocean, u, m = _wind_ocean(ds)
    assert np.isfinite(u[list(m).index('2014-05')][ocean]).sum() == 0


def test_score_horizon():
    # bug 6: a sensitivity-set find at 1621 d (D30, 2018) raised past the 1300-d CDF horizon; score uses its own horizon
    import score as S
    d, _ = S.load_finds(False)
    assert S.NCDF_SCORE * 5 >= d['_t'].max() + 5


def test_weighted_matrix():
    # bootstrap by drifter multiplicity == duplicating the pairs
    ocean, coastal, _ = M.masks()
    oc = np.nonzero(ocean & ~coastal)[0][:3]
    cs = np.array([oc[0]] * 6 + [oc[1]] * 6); ce = np.array([oc[1]] * 3 + [oc[2]] * 3 + [oc[0]] * 6)
    w = np.array([2] * 3 + [1] * 3 + [1] * 6)
    P1, _ = M.build_matrix(cs, ce, ocean, coastal, weights=w)
    P2, _ = M.build_matrix(np.r_[cs, cs[:3]], np.r_[ce, ce[:3]], ocean, coastal)
    assert abs(P1[oc[0], oc[1]] - 2 / 3) < 1e-12 and (abs(P1 - P2)).max() < 1e-12


def test_cell_roundtrip():
    c = M.cell_of(-21.1, 55.5); la, lo = M.centre(c)
    assert abs(la + 21.5) < 1e-9 and abs(lo - 55.5) < 1e-9

if __name__ == '__main__':
    for k, f in list(globals().items()):
        if k.startswith('test_'):
            f(); print('PASS', k)
