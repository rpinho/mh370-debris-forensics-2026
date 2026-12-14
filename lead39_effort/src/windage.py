"""Extra windage sensitivity: after each drifter-matrix step, shift mass by alpha * ASCAT monthly wind * 5 days."""
import numpy as np
import scipy.sparse as sp
import xarray as xr
from common import *
import grid

LANDFRAC, _, _ = grid.build()


def monthly_wind_1deg(path=None):
    ds = xr.open_dataset(path or ASCAT_NC)
    u = ds["x_wind"].isel(altitude=0); v = ds["y_wind"].isel(altitude=0)
    lat_edges = np.arange(LAT0, LAT1 + 1); lon_edges = np.arange(LON0, LON1 + 1)
    U = u.groupby_bins("latitude", lat_edges).mean().groupby_bins("longitude", lon_edges).mean()
    V = v.groupby_bins("latitude", lat_edges).mean().groupby_bins("longitude", lon_edges).mean()
    months = ds["time"].values.astype("datetime64[M]")
    U = np.nan_to_num(U.transpose("time", "latitude_bins", "longitude_bins").values)
    V = np.nan_to_num(V.transpose("time", "latitude_bins", "longitude_bins").values)
    return months, U, V


def ocean_coverage(U, V):
    """Fraction of 1-deg ocean cells (land fraction < 0.999) with non-zero wind, per month."""
    ocean = (LANDFRAC.reshape(NLAT, NLON) < 0.999)
    nz = (np.abs(U) + np.abs(V)) > 0
    return nz[:, ocean].mean(1)


def _op(U, V, alpha):
    la, lo = cell_centre(np.arange(NCELL))
    sec = STEP_DAYS * 86400
    dy = alpha * V.ravel() * sec / 111e3
    dx = alpha * U.ravel() * sec / (111e3 * np.cos(np.radians(la)))
    rows, cols, vals = [], [], []
    i0 = np.arange(NCELL) // NLON; j0 = np.arange(NCELL) % NLON
    fi, fj = np.floor(dy).astype(int), np.floor(dx).astype(int)
    wy, wx = dy - fi, dx - fj
    for di, wi in ((0, 1 - wy), (1, wy)):
        for dj, wj in ((0, 1 - wx), (1, wx)):
            ii = i0 + fi + di; jj = j0 + fj + dj
            ok = (ii >= 0) & (ii < NLAT) & (jj >= 0) & (jj < NLON)
            dst = np.where(ok, ii * NLON + jj, np.arange(NCELL))
            land = LANDFRAC[np.clip(dst, 0, NCELL - 1)] >= 0.999
            dst = np.where(ok & ~land, dst, np.arange(NCELL))  # blocked -> stay
            rows.append(dst); cols.append(np.arange(NCELL)); vals.append(wi * wj)
    return sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(NCELL, NCELL)).tocsr()


def shift_operator_factory(alpha):
    months, U, V = monthly_wind_1deg()
    cov = ocean_coverage(U, V)
    if cov.min() < 0.95:  # A4 guard: a month with no wind silently became zero windage before 2026-12-14
        raise ValueError(f"wind coverage too low in {months[cov < 0.95]}: {cov[cov < 0.95]}")
    ops = {m: _op(U[k], V[k], alpha) for k, m in enumerate(months)}
    moy = months.astype(int) % 12
    clim = {mm: _op(U[moy == mm].mean(0), V[moy == mm].mean(0), alpha) for mm in range(12)}

    def f(date):
        m = np.datetime64(date, "M")
        return ops[m] if m in ops else clim[int(m.astype(int) % 12)]
    return f
