"""Shared paths and constants for lead 39."""
import os
import numpy as np
LEAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANE = os.path.dirname(LEAD)
SHARED = os.path.join(LANE, "shared")
DATA = os.environ.get("MH370_DATA", os.path.join(LANE, "data"))  # release: data dir, default <repo>/data
GDP_NPZ = os.path.join(DATA, "gdp_tracks_io_2005_2024.npz")
ASCAT_NC_RAW = os.path.join(DATA, "ascat_wind_2014_2016.nc")  # optional, not shipped  # pre-2026-12-14: May 2014 empty, April 2014 corrupt
# Amendment A4 (2026-12-14): repaired file, Apr+May 2014 from calibrated NCEP/NCAR R1 (shared/src/fill_ascat.py)
ASCAT_NC = os.path.join(DATA, "ascat_wind_2014_2016_filled.nc")
WIND_TAG = "ascatfill"  # cache key for windage arrays, so stale pre-fix caches are never reused
RAW = os.path.join(LEAD, "data_raw")
CACHE = os.path.join(LEAD, "cache")
RES = os.path.join(LEAD, "results")
FIG = os.path.join(LEAD, "figures")
for d in (CACHE, RES, FIG):
    os.makedirs(d, exist_ok=True)

LAT0, LAT1, LON0, LON1 = -50.0, 5.0, 15.0, 120.0
NLAT, NLON = int(LAT1 - LAT0), int(LON1 - LON0)
NCELL = NLAT * NLON
STEP_DAYS = 5
T0 = np.datetime64("2014-03-08")
T_END = np.datetime64("2019-12-31")
NSTEP = int((T_END - T0).astype(int) // STEP_DAYS) + 1
BIN_CENTRES = -(np.arange(20, 40) + 0.5)  # 20.5S ... 39.5S (signed)
FLAPERON = np.datetime64("2015-07-29")

COASTS = ["REU", "MUS", "ROD", "MDG", "COM", "MOZ", "ZAF", "TZA"]
# (lon0, lon1, lat0, lat1)
COAST_BOX = {
    "REU": (54.5, 56.5, -22.0, -20.5),
    "MUS": (57.0, 58.5, -20.8, -19.8),
    "ROD": (63.0, 64.0, -20.0, -19.4),
    "MDG": (43.0, 51.0, -26.0, -11.5),
    "COM": (43.0, 45.5, -13.2, -11.2),
    "MOZ": (32.0, 41.0, -27.0, -10.5),
    "ZAF": (20.0, 33.0, -35.0, -26.8),
    "TZA": (38.5, 42.0, -10.5, -1.0),
}


def cell_of(lat, lon):
    """Cell index for lat/lon arrays; -1 outside domain."""
    lat = np.asarray(lat, float); lon = np.asarray(lon, float)
    i = np.floor(lat - LAT0).astype(int); j = np.floor(lon - LON0).astype(int)
    ok = (i >= 0) & (i < NLAT) & (j >= 0) & (j < NLON)
    return np.where(ok, i * NLON + j, -1)


def cell_centre(c):
    c = np.asarray(c)
    return LAT0 + c // NLON + 0.5, LON0 + c % NLON + 0.5


def step_dates():
    return T0 + np.arange(NSTEP) * STEP_DAYS
