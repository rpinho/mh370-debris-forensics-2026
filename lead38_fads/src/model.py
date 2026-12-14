"""Grid, land mask, GDP Markov chains (drogued / undrogued / extra windage) and first-passage tools. See FREEZE.md."""
import os, json
import numpy as np
import scipy.sparse as sp

HERE = os.path.dirname(os.path.abspath(__file__))
LEAD = os.path.dirname(HERE)
REPO = os.path.dirname(LEAD)
DATA = os.environ.get('MH370_DATA', os.path.join(REPO, 'data'))   # release: data dir, default <repo>/data
GDP = os.path.join(DATA, 'gdp_tracks_io_2005_2024.npz')
# A3 (2026-12-14, post-outcome data repair): the original ASCAT monthly file has no valid cells in 2014-05 and corrupt
# 2014-04 cells. Use the shared gap-filled copy (shared/src/fill_ascat.py, report shared/ascat_fill_report.json).
ASCAT = os.path.join(DATA, 'ascat_wind_2014_2016_filled.nc')
ASCAT_RAW = os.path.join(DATA, 'ascat_wind_2014_2016.nc')   # optional (not shipped); only test_wind_raw_was_broken reads it
WIND_TAG = 'windfilled'      # cache key for windage matrices built from the filled file
NE = os.path.join(LEAD, 'data_raw/ne/ne_50m_land.shp')
CACHE = os.path.join(LEAD, 'results/cache')

LON0, LON1, LAT0, LAT1 = 15.0, 120.0, -50.0, 5.0
NX, NY = int(LON1 - LON0), int(LAT1 - LAT0)
N = NX * NY
LOST = N                     # absorbing "lost" state
DT_DAYS = 5
STEP = DT_DAYS * 86400
T0_MH370 = np.datetime64('2014-03-08')


def cell_of(lat, lon):
    lat = np.asarray(lat, float); lon = np.asarray(lon, float)
    j = np.floor(lon - LON0).astype(int); i = np.floor(lat - LAT0).astype(int)
    ok = (j >= 0) & (j < NX) & (i >= 0) & (i < NY)
    c = np.where(ok, i * NX + j, LOST)
    return c


def centre(c):
    c = np.asarray(c)
    return LAT0 + (c // NX) + 0.5, LON0 + (c % NX) + 0.5


def haversine_km(la1, lo1, la2, lo2):
    p1, p2 = np.radians(la1), np.radians(la2)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lo2 - lo1) / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def land_fraction():
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, 'landfrac.npy')
    if os.path.exists(f):
        return np.load(f)
    import shapefile, shapely
    from shapely.geometry import shape
    r = shapefile.Reader(NE)
    geoms = [shape(s.__geo_interface__) for s in r.shapes()]
    box = shapely.box(LON0 - 1, LAT0 - 1, LON1 + 1, LAT1 + 1)
    land = shapely.union_all([g.intersection(box) for g in geoms if g.intersects(box)])
    shapely.prepare(land)
    k = 10
    off = (np.arange(k) + 0.5) / k
    fr = np.zeros(N)
    for c in range(N):
        la, lo = centre(c)
        X, Y = np.meshgrid(lo - 0.5 + off, la - 0.5 + off)
        fr[c] = shapely.contains_xy(land, X.ravel(), Y.ravel()).mean()
    np.save(f, fr)
    return fr


def masks():
    fr = land_fraction()
    landc = fr >= 0.5
    ocean = ~landc
    L = landc.reshape(NY, NX)
    nb = np.zeros_like(L)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            nb |= np.roll(np.roll(L, di, 0), dj, 1)
    coastal = ocean & ((fr > 0) | nb.ravel())
    return ocean, coastal, fr


def load_gdp():
    d = np.load(GDP)
    return {k: d[k] for k in d.files}


def wind_clim(path=None):
    """Calendar-month 10 m wind climatology (2014-2016) as (12, lat, lon) arrays + axes. Land cells -> 0."""
    import xarray as xr
    ds = xr.open_dataset(path or ASCAT)
    u = ds['x_wind'].isel(altitude=0).groupby('time.month').mean('time')
    v = ds['y_wind'].isel(altitude=0).groupby('time.month').mean('time')
    return (np.nan_to_num(u.values), np.nan_to_num(v.values), ds['latitude'].values, ds['longitude'].values)


def pairs(g, cls, half=None, alpha=0.0, season=None, wind=None, return_ids=False):
    """Return (start_cell, end_cell) for 5-day pairs of one drift class.
    cls: 'D' drogued both ends, 'U' undrogued both ends. half: None, 0 or 1 (drifter-id parity).
    alpha: extra windage fraction applied to the end point. season: None, 'NDJFMA' or 'MJJASO'."""
    ids, t, la, lo, und = g['drifter_id'], g['time_sec'], g['lat'].astype(float), g['lon'].astype(float), g['undrogued']
    order = np.lexsort((t, ids))
    ids, t, la, lo, und = ids[order], t[order], la[order], lo[order], und[order]
    # find the fix exactly 5 days later of the same drifter, via a combined (id rank, time) sort key
    tgt = t + STEP
    _, idr = np.unique(ids, return_inverse=True)
    k1 = idr.astype(np.int64) * (10 ** 10) + (t - t.min())
    k2 = idr.astype(np.int64) * (10 ** 10) + (tgt - t.min())
    j = np.searchsorted(k1, k2)
    j = np.clip(j, 0, len(k1) - 1)
    ok = k1[j] == k2
    s = np.nonzero(ok)[0]; e = j[ok]
    if cls == 'D':
        keep = (~und[s]) & (~und[e])
    elif cls == 'U':
        keep = und[s] & und[e]
    else:
        raise ValueError(cls)
    if half is not None:
        keep &= (ids[s] % 2) == half
    if season is not None:
        mon = (t[s].astype('datetime64[s]').astype('datetime64[M]').astype(int) % 12) + 1
        inS = np.isin(mon, [11, 12, 1, 2, 3, 4])
        keep &= inS if season == 'NDJFMA' else ~inS
    s, e = s[keep], e[keep]
    la1, lo1 = la[e].copy(), lo[e].copy()
    if alpha > 0:
        U, V, wla, wlo = wind
        mon = (t[s].astype('datetime64[s]').astype('datetime64[M]').astype(int) % 12)
        ii = np.clip(np.round((la[s] - wla[0]) / (wla[1] - wla[0])).astype(int), 0, len(wla) - 1)
        jj = np.clip(np.round((lo[s] - wlo[0]) / (wlo[1] - wlo[0])).astype(int), 0, len(wlo) - 1)
        du = alpha * U[mon, ii, jj] * STEP / 1000.0   # km east
        dv = alpha * V[mon, ii, jj] * STEP / 1000.0   # km north
        la1 = la1 + dv / 111.2
        lo1 = lo1 + du / (111.2 * np.cos(np.radians(la[e])))
    if return_ids:
        return cell_of(la[s], lo[s]), cell_of(la1, lo1), ids[s]
    return cell_of(la[s], lo[s]), cell_of(la1, lo1)


def build_matrix(cs, ce, ocean, coastal, min_n=5, weights=None):
    """Row-stochastic (N+1)x(N+1) sparse matrix. Land end cells -> nearest coastal ocean cell. Sparse rows -> LOST."""
    cs = np.asarray(cs).copy(); ce = np.asarray(ce).copy()
    wts = np.ones(len(cs)) if weights is None else np.asarray(weights, float)
    keep = (cs != LOST) & (wts > 0)
    cs, ce, wts = cs[keep], ce[keep], wts[keep]
    # remap land end cells to nearest coastal ocean cell
    land_end = (ce != LOST) & (~np.append(ocean, True)[ce])
    if land_end.any():
        cc = np.nonzero(coastal)[0]
        cla, clo = centre(cc)
        for c in np.unique(ce[land_end]):
            la, lo = centre(c)
            ce[land_end & (ce == c)] = cc[np.argmin(haversine_km(la, lo, cla, clo))]
    # starts on land cells (rare: coastal fixes) also remapped
    land_st = ~ocean[cs]
    if land_st.any():
        cc = np.nonzero(coastal)[0]; cla, clo = centre(cc)
        for c in np.unique(cs[land_st]):
            la, lo = centre(c)
            cs[land_st & (cs == c)] = cc[np.argmin(haversine_km(la, lo, cla, clo))]
    M = sp.coo_matrix((wts, (cs, ce)), shape=(N + 1, N + 1)).tocsr()
    M.sum_duplicates()
    rs = np.asarray(M.sum(1)).ravel()
    thin = rs < min_n
    # thin rows -> lost
    M = M.tolil()
    for r in np.nonzero(thin)[0]:
        M.rows[r] = [LOST]; M.data[r] = [1.0]
    M = M.tocsr()
    rs = np.asarray(M.sum(1)).ravel()
    P = sp.diags(1.0 / rs) @ M
    return P.tocsr(), rs


def first_passage(P, starts, target, nsteps=180):
    """starts: array of start cells (one row each). target: boolean mask over N cells.
    Returns arrival probability per step, shape (len(starts), nsteps); step k = arrival at day 5*(k+1)."""
    tmask = np.append(np.asarray(target, bool), False)
    V = np.zeros((len(starts), N + 1))
    V[np.arange(len(starts)), starts] = 1.0
    # mass starting inside the target counts as arrival at step 0? -> we start outside by construction
    V[:, tmask] = 0.0
    PT = P.T.tocsr()
    out = np.zeros((len(starts), nsteps))
    for k in range(nsteps):
        V = (PT @ V.T).T
        out[:, k] = V[:, tmask].sum(1)
        V[:, tmask] = 0.0
        V[:, LOST] = 0.0
    return out


def first_passage_seasonal(Ps, starts, target, nsteps=180, t0=T0_MH370):
    """Ps: dict season->matrix; season chosen by calendar month of the step's start date."""
    tmask = np.append(np.asarray(target, bool), False)
    V = np.zeros((len(starts), N + 1)); V[np.arange(len(starts)), starts] = 1.0; V[:, tmask] = 0
    PTs = {k: v.T.tocsr() for k, v in Ps.items()}
    out = np.zeros((len(starts), nsteps))
    for k in range(nsteps):
        day = t0 + np.timedelta64(DT_DAYS * k, 'D')
        m = int(str(day)[5:7])
        PT = PTs['NDJFMA'] if m in (11, 12, 1, 2, 3, 4) else PTs['MJJASO']
        V = (PT @ V.T).T
        out[:, k] = V[:, tmask].sum(1); V[:, tmask] = 0; V[:, LOST] = 0
    return out


def arc_starts(lats=None):
    a = json.load(open(os.path.join(LEAD, 'results/arc7_points.json')))['points']
    al = np.array([p['lat'] for p in a]); ao = np.array([p['lon'] for p in a])
    if lats is None:
        lats = np.arange(-20, -41, -1.0)
    lons = np.interp(lats, al[::-1], ao[::-1])
    return np.asarray(lats), lons, cell_of(lats, lons)


def target_near(lat, lon, coastal, km=200.0):
    cc = np.nonzero(coastal)[0]
    cla, clo = centre(cc)
    d = haversine_km(lat, lon, cla, clo)
    m = np.zeros(N, bool)
    sel = cc[d <= km]
    if len(sel) == 0:
        sel = cc[[np.argmin(d)]]
    m[sel] = True
    return m


def get_matrices(spec_list, g=None, ocean=None, coastal=None):
    """spec: (cls, half, alpha, season). Cached as npz."""
    os.makedirs(CACHE, exist_ok=True)
    out = {}
    wind = None
    for spec in spec_list:
        cls, half, alpha, season = spec
        wt = f'_{WIND_TAG}' if alpha > 0 else ''
        f = os.path.join(CACHE, f'P_{cls}_{half}_{alpha}_{season}{wt}.npz')
        if os.path.exists(f):
            out[spec] = sp.load_npz(f).tocsr(); continue
        if g is None:
            g = load_gdp()
        if ocean is None:
            ocean, coastal, _ = masks()
        if alpha > 0 and wind is None:
            wind = wind_clim()
        cs, ce = pairs(g, cls, half, alpha, season, wind)
        P, _ = build_matrix(cs, ce, ocean, coastal)
        sp.save_npz(f, P)
        out[spec] = P
    return out
