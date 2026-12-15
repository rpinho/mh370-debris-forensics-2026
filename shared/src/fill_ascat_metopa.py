"""Sensitivity (amendment A7, 2026-12-14, post-outcome): same-sensor fill of the All-Metop ASCAT gap.

The All-Metop daily product (ERDDAP erdQMwind1day) has no data from 2014-04-03 to 2014-06-14 (15 Jun partial), so the monthly
file erdQMwindmday is a 2-day composite for April, empty for May and a 15-30 Jun composite for June.
The Metop-A-only monthly product (erdQAwindmday, same 0.25 deg grid) is complete for those months.
This script takes the shipped NCEP-filled file and replaces April, May and June 2014 with Metop-A on every cell where both have data
(fill_flag 3). Nothing is calibrated: Metop-A is the same sensor family as All-Metop.

Input : data/ascat_wind_2014_2016_filled.nc and data/erdQAwindmday_2014_2016.nc (release layout)
Output: <same dir as input>/ascat_wind_2014_2016_metopa.nc, shared/ascat_metopa_report.json
Query : https://coastwatch.pfeg.noaa.gov/erddap/griddap/erdQAwindmday.nc?x_wind[(2014-03-16T00:00:00Z):1:(2016-12-16T00:00:00Z)][(10.0):1:(10.0)][(-52.0):1:(10.0)][(10.0):1:(125.0)],y_wind[same]
"""
import json, os, sys
import numpy as np, xarray as xr
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cands = [os.path.join(S, 'ascat_wind_2014_2016_filled.nc'), os.path.join(S, '..', 'data', 'ascat_wind_2014_2016_filled.nc')]
FILLED = next(p for p in cands if os.path.exists(p))
QA = next(p for p in [os.path.join(S, 'data_raw', 'metopa', 'erdQAwindmday_2014_2016.nc'),
                     os.path.join(S, '..', 'data', 'erdQAwindmday_2014_2016.nc')] if os.path.exists(p))
OUT = os.path.join(os.path.dirname(FILLED), 'ascat_wind_2014_2016_metopa.nc')
f = xr.open_dataset(FILLED).load(); qa = xr.open_dataset(QA).load()
assert np.allclose(f.latitude, qa.latitude) and np.allclose(f.longitude, qa.longitude)
fm = f.time.values.astype('datetime64[M]'); qm = qa.time.values.astype('datetime64[M]')
assert (fm == qm).all()
U = f.x_wind.values.copy(); V = f.y_wind.values.copy(); flag = f.fill_flag.values.copy()
ocean = np.isfinite(U[:, 0]).all(0)
rep = {'source': 'erdQAwindmday (Wind, Metop-A ASCAT, 0.25 deg, monthly)', 'months': {}}
for k, m in enumerate(fm):
    qu, qv = qa.x_wind.values[k, 0], qa.y_wind.values[k, 0]
    ok = ocean & np.isfinite(qu)
    r = dict(qa_ocean_coverage=float(ok.sum() / ocean.sum()),
             r_u_vs_shipped=float(np.corrcoef(qu[ok], U[k, 0][ok])[0, 1]),
             r_v_vs_shipped=float(np.corrcoef(qv[ok], V[k, 0][ok])[0, 1]),
             rms_vs_shipped=float(np.sqrt(np.mean((qu[ok] - U[k, 0][ok]) ** 2 + (qv[ok] - V[k, 0][ok]) ** 2))))
    if str(m) in ('2014-04', '2014-05', '2014-06'):
        # replace where both have data; keep the shipped value where Metop-A is NaN (coast/ice edge) and keep NaN cells NaN
        rep_cells = np.isfinite(qu) & np.isfinite(qv) & np.isfinite(U[k, 0]) & np.isfinite(V[k, 0])  # same land/ice mask as shipped
        U[k, 0][rep_cells] = qu[rep_cells]; V[k, 0][rep_cells] = qv[rep_cells]; flag[k][rep_cells] = 3
        r['replaced_cells'] = int(rep_cells.sum()); r['ocean_cells_not_replaced'] = int((ocean & ~rep_cells).sum())
        rep['months'][str(m)] = r
    else:  # every other month, 2014-03 to 2016-12 (agreement check)
        rep['months'][str(m)] = r
out = f.copy(); out['x_wind'].values[:] = U; out['y_wind'].values[:] = V; out['fill_flag'].values[:] = flag
out['fill_flag'].attrs['flag_meanings'] = '0 ASCAT All-Metop; 1 NCEP-filled NaN cell; 2 NCEP-replaced month; 3 Metop-A-replaced month (A7)'
out.attrs['history'] = out.attrs.get('history', '') + '\n2026-12-14 A7: Apr-Jun 2014 replaced from erdQAwindmday (Metop-A).'
out.to_netcdf(OUT)
json.dump(rep, open(os.path.join(S, 'ascat_metopa_report.json'), 'w'), indent=1)
print(json.dumps(rep, indent=1)); print('wrote', OUT)
