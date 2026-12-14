"""Land mask and coast assignment on the 1-deg grid (Natural Earth 10 m land + minor islands)."""
import os
import numpy as np
import shapefile
from shapely.geometry import shape, box
from shapely.strtree import STRtree
from common import *

CACHE_F = os.path.join(CACHE, "grid.npz")


def _load_polys():
    polys = []
    for f in ("ne_land/ne_10m_land.shp", "ne_islands/ne_10m_minor_islands.shp"):
        r = shapefile.Reader(os.path.join(RAW, f))
        dom = box(LON0 - 1, LAT0 - 1, LON1 + 1, LAT1 + 1)
        for s in r.shapes():
            g = shape(s.__geo_interface__)
            if g.intersects(dom):
                g = g.intersection(dom)
                if not g.is_empty:
                    polys.append(g)
    return polys


def build():
    if os.path.exists(CACHE_F):
        z = np.load(CACHE_F, allow_pickle=True)
        return z["landfrac"], z["coastal"], z["coast_id"]
    polys = _load_polys()
    tree = STRtree(polys)
    landfrac = np.zeros(NCELL)
    for c in range(NCELL):
        la, lo = cell_centre(c)
        b = box(lo - 0.5, la - 0.5, lo + 0.5, la + 0.5)
        idx = tree.query(b)
        a = sum(polys[k].intersection(b).area for k in idx)
        landfrac[c] = min(a, 1.0)
    coastal = (landfrac > 0) & (landfrac < 0.999)  # amendment A1: exclude all-land cells
    # coast id: index into COASTS, len(COASTS) = OTHER, -1 = not coastal
    coast_id = np.full(NCELL, -1)
    la, lo = cell_centre(np.arange(NCELL))
    for c in np.where(coastal)[0]:
        coast_id[c] = len(COASTS)
        # amendment A1: Comoros/Mayotte cells (centre in COM box) take precedence over MDG
        x0, x1, y0, y1 = COAST_BOX["COM"]
        if x0 <= lo[c] <= x1 and y0 <= la[c] <= y1:
            coast_id[c] = COASTS.index("COM")
            continue
        for k, name in enumerate(COASTS):
            x0, x1, y0, y1 = COAST_BOX[name]
            # cell overlaps box
            if (lo[c] + 0.5 > x0) and (lo[c] - 0.5 < x1) and (la[c] + 0.5 > y0) and (la[c] - 0.5 < y1):
                coast_id[c] = k
                break
    np.savez(CACHE_F, landfrac=landfrac, coastal=coastal, coast_id=coast_id)
    return landfrac, coastal, coast_id


if __name__ == "__main__":
    lf, co, cid = build()
    print("coastal cells", co.sum(), "full land", (lf > 0.999).sum())
    for k, n in enumerate(COASTS + ["OTHER"]):
        cs = np.where(cid == k)[0]
        print(n, len(cs), [tuple(np.round(x, 1) for x in cell_centre(c)) for c in cs][:12])
