"""Fill the ASCAT monthly wind gaps of 2014 (May: 0 valid cells; April: partial) from NCEP/NCAR Reanalysis 1 10 m winds.

Input : $MH370_DATA/ascat_wind_2014_2016.nc (original NOAA CoastWatch erdQMwindmday extract; not shipped, see data/PROVENANCE.md)
        shared/data_raw/ncep/{u,v}wnd.10m.gauss.2014.nc  (PSL, 6-hourly, T62 Gaussian grid)
Output: $MH370_DATA/ascat_wind_2014_2016_filled.nc (same grid/vars + fill_flag) and shared/ascat_fill_report.json

NCEP 6-hourly surface_gauss values are short-range forecasts: the time label is offset from the valid time by +6 h.
We shift every label by +6 h before forming calendar-month means (one sample of ~120 per month moves; documented).
Ocean mask = cells valid in ASCAT in every other month. A per-component linear calibration ASCAT ~ a + b*NCEP
is fitted on all 2014 months where both exist (Mar, Jun-Dec, valid cells) and applied to the filled cells.
Rule (fixed before any drift rerun): a 2014 month whose valid ASCAT cells correlate with NCEP at r < 0.8 in either
component is treated as corrupt and replaced on every ocean cell (fill_flag 2); otherwise only NaN ocean cells are
filled (fill_flag 1). Checked months: Mar, Jun-Dec 2014 have r = 0.90-0.99; April 2014 has r = 0.66 (u), 0.28 (v),
so all of April 2014 is replaced. May 2014 has no valid cells and is filled entirely.
"""
import json, os
import numpy as np, xarray as xr
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.dirname(H)
DATA = os.environ.get('MH370_DATA', os.path.join(os.path.dirname(S), 'data'))   # default <repo>/data
ASC = os.path.join(DATA, 'ascat_wind_2014_2016.nc')
NC = os.path.join(S, 'data_raw', 'ncep')
for _f in [ASC] + [os.path.join(NC, f'{v}.10m.gauss.2014.nc') for v in ('uwnd', 'vwnd')]:
    if not os.path.exists(_f):
        raise SystemExit(f'fill_ascat.py: missing input {os.path.relpath(_f)}; see data/PROVENANCE.md. '
                         'The filled output data/ascat_wind_2014_2016_filled.nc is shipped, so this step is optional.')

a = xr.open_dataset(ASC)
lat, lon = a.latitude, a.longitude
def ncep_month(var):
    d = xr.open_dataset(os.path.join(NC, f'{var}.10m.gauss.2014.nc'))[var]
    d = d.assign_coords(time=d.time + np.timedelta64(6, 'h'))
    d = d.sel(time=slice('2014-01-01', '2014-12-31T23:59')).resample(time='MS').mean()
    d = d.sortby('lat')
    return d.interp(lat=lat, lon=lon)            # bilinear to the 0.25 deg ASCAT grid
nu, nv = ncep_month('uwnd'), ncep_month('vwnd')

out = a.copy(deep=True)
U = out['x_wind'].values; V = out['y_wind'].values          # (t, alt, lat, lon)
months = a.time.values.astype('datetime64[M]')
valid = np.isfinite(U[:, 0]) & np.isfinite(V[:, 0])
others = [k for k, m in enumerate(months) if str(m) not in ('2014-04', '2014-05')]
ocean = valid[others].all(0)
rep = {'ocean_cells': int(ocean.sum()), 'months': {}}

def nidx(m):
    return int(np.nonzero(nu.time.values.astype('datetime64[M]') == m)[0][0])
# calibration on overlap months of 2014
cal = {}
for comp, A, N in (('u', U, nu), ('v', V, nv)):
    xs, ys = [], []
    for k, m in enumerate(months):
        if str(m)[:4] != '2014' or str(m) in ('2014-04', '2014-05'): continue
        x = N.values[nidx(m)]; y = A[k, 0]; ok = np.isfinite(x) & np.isfinite(y) & ocean
        xs.append(x[ok]); ys.append(y[ok])
    x = np.concatenate(xs); y = np.concatenate(ys)
    b, a0 = np.polyfit(x, y, 1)
    r = float(np.corrcoef(x, y)[0, 1]); rms_raw = float(np.sqrt(np.mean((y - x) ** 2)))
    rms_cal = float(np.sqrt(np.mean((y - (a0 + b * x)) ** 2)))
    cal[comp] = (a0, b)
    rep[f'cal_{comp}'] = dict(offset=float(a0), slope=float(b), r=r, rms_raw=rms_raw, rms_cal=rms_cal, n=int(x.size))

flag = np.zeros(U[:, 0].shape, dtype=np.int8)
for k, m in enumerate(months):
    if str(m) not in ('2014-04', '2014-05'): continue
    i = nidx(m)
    rr = {}
    for comp, A, N in (('u', U, nu), ('v', V, nv)):
        ok = ocean & valid[k]
        rr[comp] = float(np.corrcoef(A[k, 0][ok], N.values[i][ok])[0, 1]) if ok.sum() > 10 else None
    corrupt = any(r is not None and r < 0.8 for r in rr.values())
    before = valid[k].copy()
    for comp, A, N in (('u', U, nu), ('v', V, nv)):
        a0, b = cal[comp]
        fill = ocean & (np.ones_like(ocean) if corrupt else ~np.isfinite(A[k, 0]))
        A[k, 0][fill] = a0 + b * N.values[i][fill]
    flag[k][ocean & ~before] = 1
    if corrupt: flag[k][ocean & before] = 2
    f = ocean & ~before
    # agreement check on April's valid cells (held-out style)
    ok = ocean & valid[k]
    d = {'r_ascat_vs_ncep_before': rr, 'replaced_whole_month': bool(corrupt),
         'valid_before': float(valid[k][ocean].mean()), 'filled_cells': int(f.sum()),
         'valid_after': float((np.isfinite(U[k, 0]) & np.isfinite(V[k, 0]))[ocean].mean())}
    if ok.any() and not corrupt:
        pu = cal['u'][0] + cal['u'][1] * nu.values[i][ok]; pv = cal['v'][0] + cal['v'][1] * nv.values[i][ok]
        d['check_on_valid_cells_rms_u'] = float(np.sqrt(np.mean((U[k, 0][ok] - pu) ** 2)))
        d['check_on_valid_cells_rms_v'] = float(np.sqrt(np.mean((V[k, 0][ok] - pv) ** 2)))
    rep['months'][str(m)] = d
out['x_wind'].values[:] = U; out['y_wind'].values[:] = V
out['fill_flag'] = (('time', 'latitude', 'longitude'), flag)
out['fill_flag'].attrs['comment'] = '1 = filled from calibrated NCEP/NCAR R1 10 m wind (labels +6 h), see shared/src/fill_ascat.py'
out.attrs['history'] = 'Gaps of 2014-04/2014-05 filled from NCEP R1 (2026-12-14, lane amendment)'
out.to_netcdf(os.path.join(DATA, 'ascat_wind_2014_2016_filled.nc'))
# sanity: no month may now have a coverage hole relative to the ocean mask
for k, m in enumerate(months):
    assert np.isfinite(out['x_wind'].values[k, 0])[ocean].all(), m
json.dump(rep, open(os.path.join(S, 'ascat_fill_report.json'), 'w'), indent=1)
print(json.dumps(rep, indent=1))
