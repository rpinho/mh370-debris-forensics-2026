"""1-degree grid, land fraction, distance-to-land helper, and coast-region assignment."""
import json, os
import numpy as np
import shapely
from shapely.geometry import shape
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LON0, LON1, LAT0, LAT1, DX = 15.0, 130.0, -50.0, 30.0, 1.0
NX, NY = int((LON1 - LON0) / DX), int((LAT1 - LAT0) / DX)

FIND = ["REU", "MUS", "MDG", "MOZ", "TZA", "ZAF"]
ABS_PRIMARY = ["WA", "SUM", "JAV", "SRL", "MDV", "SOM"]
ABS_SECONDARY = ["KEN", "SYC", "CHG", "CCX", "IND", "OMY"]
REGIONS = FIND + ABS_PRIMARY + ABS_SECONDARY + ["OTH"]


def _sum_west(lat, lon):
    # west Sumatra: west of the line (95.3E,5.6N)-(105.8E,5.9S) + 0.8 deg (keeps Nias/Mentawai, drops Malacca side)
    lc = 95.3 + (5.6 - lat) * (105.8 - 95.3) / 11.5
    return (-6.5 <= lat <= 6.0) and (lon <= lc + 0.8) and lon >= 93.0


# ordered list: first match wins. Each entry: code, predicate(lat_center, lon_center)
BOXES = [
    ("REU", lambda a, o: -22 <= a <= -20.5 and 54.9 <= o <= 56.1),
    ("MUS", lambda a, o: (-21 <= a <= -19 and 57 <= o <= 58.1) or (-20.6 <= a <= -19 and 62.9 <= o <= 64.1)),
    ("CCX", lambda a, o: (-12.6 <= a <= -11.5 and 96.4 <= o <= 97.6) or (-11 <= a <= -10 and 105 <= o <= 106.1)),
    ("OTH", lambda a, o: -13.1 <= a <= -11.2 and 43 <= o <= 45.6),  # Comoros/Mayotte
    ("MDG", lambda a, o: -26.5 <= a <= -11.5 and 43 <= o <= 51),
    ("TZA", lambda a, o: -10.6 <= a <= -4.6 and 38 <= o <= 41),
    ("MOZ", lambda a, o: -27 <= a <= -10.5 and 32 <= o <= 42),
    ("ZAF", lambda a, o: -35.5 <= a <= -26.5 and 19.5 <= o <= 33.5),
    ("KEN", lambda a, o: -4.6 < a <= -1.6 and 39 <= o <= 42.5),
    ("SOM", lambda a, o: -1.6 < a <= 12.0 and 41 <= o <= 52.5),
    ("SYC", lambda a, o: -10.6 <= a <= -3.0 and 45.5 <= o <= 57),
    ("CHG", lambda a, o: -8.0 <= a <= -4.5 and 70 <= o <= 73),
    ("MDV", lambda a, o: -1.0 <= a <= 7.6 and 72 <= o <= 74),
    ("SRL", lambda a, o: 5.4 <= a <= 10.0 and 79.4 <= o <= 82.6),
    ("IND", lambda a, o: (8 <= a <= 23 and 68 <= o <= 77.6) or (7.5 <= a <= 16.5 and 77.6 <= o <= 81.5)),
    ("OMY", lambda a, o: 11 <= a <= 23.5 and 43.5 <= o <= 60.5),
    ("WA", lambda a, o: -35.6 <= a <= -21.5 and 108 <= o <= 116.6),
    ("SUM", _sum_west),
    ("JAV", lambda a, o: -11.6 <= a <= -7.5 and 105.5 <= o <= 125),
]


# Small islands missing from NE-50m (amendment A3): approximate centres (lat, lon) from standard atlases.
GAZETTEER = [
    (7.0, 72.9), (6.0, 73.2), (5.0, 73.0), (4.2, 73.5), (3.5, 72.8), (2.9, 73.0), (2.0, 73.4), (1.0, 73.4),
    (0.5, 73.2), (-0.3, 73.4), (-0.65, 73.15),                      # Maldives atolls
    (-19.7, 63.4),                                                   # Rodrigues
    (-12.15, 96.85), (-10.45, 105.65),                               # Cocos (Keeling), Christmas I.
    (-7.3, 72.4), (-5.3, 71.9), (-5.3, 72.2), (-6.5, 71.5),          # Chagos
    (-4.65, 55.48), (-9.4, 46.35), (-10.1, 51.1), (-5.5, 53.3), (-3.7, 55.2),  # Seychelles group
    (-15.9, 54.5), (-16.5, 59.6), (-10.4, 56.6),                     # Tromelin, St Brandon, Agalega (-> OTH/SYC)
]


def load_land():
    geoms = []
    for fn in ["ne_50m_land.geojson", "ne_10m_minor_islands.geojson"]:   # minor islands: amendment A3
        g = json.load(open(os.path.join(ROOT, "data_raw/naturalearth", fn)))
        geoms += [shape(f["geometry"]).buffer(0) for f in g["features"]]
    geoms += [shapely.Point(lo, la).buffer(0.05) for la, lo in GAZETTEER]
    box = shapely.box(LON0 - 2, LAT0 - 2, LON1 + 2, LAT1 + 2)
    geoms = [x.intersection(box) for x in geoms if x.intersects(box)]
    land = unary_union(geoms)
    shapely.prepare(land)
    return land


def land_fraction(land, sub=10):
    lf = np.zeros((NY, NX))
    island = np.zeros((NY, NX), bool)
    s = (np.arange(sub) + 0.5) / sub * DX
    for j in range(NY):
        la = LAT0 + j * DX + s
        for i in range(NX):
            lo = LON0 + i * DX + s
            X, Y = np.meshgrid(lo, la)
            lf[j, i] = shapely.contains_xy(land, X.ravel(), Y.ravel()).mean()
    # cells touched by a polygon that the sub-sampling missed (small islands)
    cells = [shapely.box(LON0 + i * DX, LAT0 + j * DX, LON0 + (i + 1) * DX, LAT0 + (j + 1) * DX)
             for j in range(NY) for i in range(NX)]
    hit = shapely.intersects(land, np.array(cells)).reshape(NY, NX)
    island = hit & (lf == 0)
    return lf, island


def build(cache=os.path.join(ROOT, "results/grid_coasts.npz")):
    if os.path.exists(cache):
        z = np.load(cache, allow_pickle=True)
        return dict(lf=z["lf"], coastal=z["coastal"], region=z["region"])
    land = load_land()
    lf, island = land_fraction(land)
    coastal = ((lf > 0) & (lf < 0.95)) | island
    region = np.full((NY, NX), "", dtype=object)
    for j in range(NY):
        for i in range(NX):
            if not coastal[j, i]:
                continue
            a, o = LAT0 + (j + 0.5) * DX, LON0 + (i + 0.5) * DX
            region[j, i] = "OTH"
            for code, f in BOXES:
                if f(a, o):
                    region[j, i] = code
                    break
    np.savez(cache, lf=lf, coastal=coastal, region=region.astype(str))
    return dict(lf=lf, coastal=coastal, region=region.astype(str))


def cell_of(lat, lon):
    i = np.floor((np.asarray(lon) - LON0) / DX).astype(int)
    j = np.floor((np.asarray(lat) - LAT0) / DX).astype(int)
    ok = (i >= 0) & (i < NX) & (j >= 0) & (j < NY)
    return np.where(ok, j * NX + i, -1)


class LandDistance:
    """Approximate distance (km) from points to NE-50m land, via a local equirectangular projection."""
    def __init__(self, land):
        self.land = land
        self.bnd = land.boundary
        shapely.prepare(self.bnd)

    def km(self, lat, lon):
        lat = np.asarray(lat, float); lon = np.asarray(lon, float)
        pts = shapely.points(lon, lat)
        inside = shapely.contains_xy(self.land, lon, lat)
        d_deg = shapely.distance(self.bnd, pts)  # degrees (planar)
        km = d_deg * 111.2 * np.sqrt(0.5 * (1 + np.cos(np.radians(lat)) ** 2))  # crude isotropic scale
        return np.where(inside, 0.0, km)


if __name__ == "__main__":
    g = build()
    r = g["region"]
    for c in REGIONS:
        print(c, int((r == c).sum()))
