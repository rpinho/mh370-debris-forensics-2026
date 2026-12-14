"""7th-arc geometry.

The 7th arc is the locus of points at a fixed slant range from Inmarsat-3F1 at 00:19:29 UTC. Published state
vectors were not retrievable, so we fit (satellite latitude, range) at fixed sub-satellite longitude 64.5E and
aircraft altitude 10 km so that the arc passes through the two published 7th-arc corner points of the 2014 ATSB
area of interest: 38.3S 88.0E and 33.5S 95.0E. Check: CSIRO's 35.6S 92.8E (described as on the arc) is ~0.5 deg
lon east of the fitted arc; this is well below the 1-deg grid used downstream.
"""
import numpy as np
import pyproj
from scipy.optimize import fsolve, brentq

_T = pyproj.Transformer.from_crs("EPSG:4979", "EPSG:4978", always_xy=True)
ANCHORS = [(-38.3, 88.0), (-33.5, 95.0)]
H_AC = 10000.0
SAT_LON = 64.5
R_GEO = 42164.0


def ecef(lat, lon, h=0.0):
    return np.array(_T.transform(lon, lat, h)) / 1000.0


def sat_pos(sat_lat):
    s = ecef(sat_lat, SAT_LON, 0.0)
    return s / np.linalg.norm(s) * R_GEO


def fit():
    f = lambda p: [np.linalg.norm(ecef(a, b, H_AC) - sat_pos(p[0])) - p[1] for a, b in ANCHORS]
    sl, R = fsolve(f, [1.0, 37800.0])
    return float(sl), float(R)


SAT_LAT, RANGE_KM = fit()


def arc_lon(lat):
    """Longitude of the 7th arc at a given (southern) latitude, on the eastern branch (80-115E)."""
    s = sat_pos(SAT_LAT)
    g = lambda lon: np.linalg.norm(ecef(lat, lon, H_AC) - s) - RANGE_KM
    return brentq(g, 75.0, 118.0)


def arc_points(lat0=-40.0, lat1=-20.0, dlat=0.05):
    lats = np.arange(lat0 + dlat / 2, lat1, dlat)
    return lats, np.array([arc_lon(l) for l in lats])


if __name__ == "__main__":
    print("sat_lat %.3f range %.1f km" % (SAT_LAT, RANGE_KM))
    for l in [-20, -25, -30, -33.5, -35.6, -38.3, -40]:
        print(l, round(arc_lon(l), 2))
