"""7th arc as a WGS84 small circle (see FREEZE.md)."""
import numpy as np
from pyproj import Geod
SUBSAT = (64.47, 1.57)   # lon, lat of Inmarsat-3F1 sub-satellite point ~00:19 UTC 8 Mar 2014 (approx)
ANCHOR = (92.8, -35.6)   # CSIRO 2017 point on the 7th arc
G = Geod(ellps="WGS84")
RADIUS_M = G.inv(SUBSAT[0], SUBSAT[1], ANCHOR[0], ANCHOR[1])[2]


def arc_points(daz=0.01):
    az = np.arange(100.0, 175.0, daz)
    lon, lat, _ = G.fwd(np.full_like(az, SUBSAT[0]), np.full_like(az, SUBSAT[1]), az, np.full_like(az, RADIUS_M))
    return np.asarray(lat), np.asarray(lon)


def lon_at_lat(lat_q):
    lat, lon = arc_points()
    o = np.argsort(lat)
    return np.interp(lat_q, lat[o], lon[o])


def bin_start_points(bin_centre, dlat=0.05):
    """Points every 0.05 deg lat along the arc within the 1-deg bin."""
    lats = np.arange(bin_centre - 0.5 + dlat / 2, bin_centre + 0.5, dlat)
    return lats, lon_at_lat(lats)


def dist_to_arc_km(lat, lon):
    """Distance (km) from points to the arc circle = |d(subsat, p) - R|."""
    lat = np.asarray(lat, float); lon = np.asarray(lon, float)
    d = G.inv(np.full(lat.shape, SUBSAT[0]), np.full(lat.shape, SUBSAT[1]), lon, lat)[2]
    return np.abs(d - RADIUS_M) / 1e3


if __name__ == "__main__":
    print("radius km", RADIUS_M / 1e3)
    for la in (-20, -25, -30, -35, -35.6, -38, -40):
        print(la, round(float(lon_at_lat(la)), 2))
