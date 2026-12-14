"""Control 2 test set: GDP drifters passing within 100 km of the arc (20-40S) that later enter a frozen coast's cell."""
import os, json
import numpy as np
from common import *
import arc, grid
from transitions import load_gdp

OUT = os.path.join(CACHE, "gdp_testset.json")


def build():
    ids, t, lat, lon, und = load_gdp()
    _, didx = np.unique(ids, return_inverse=True)
    _, coastal, coast_id = grid.build()
    near = (lat < -19.5) & (lat > -40.5) & (lon > 80) & (lon < 110)
    dist = np.full(len(lat), np.inf)
    dist[near] = arc.dist_to_arc_km(lat[near], lon[near])
    cells = cell_of(lat, lon)
    cid = np.where(cells >= 0, coast_id[np.maximum(cells, 0)], -1)
    starts = np.r_[0, np.where(np.diff(didx))[0] + 1, len(didx)]
    out = []
    for a, b in zip(starts[:-1], starts[1:]):
        d = dist[a:b]
        if not np.isfinite(d).any() or d.min() > 100:
            continue
        # first passage within 100 km whose latitude is in 20-40S; use closest point of that passage
        w = np.where((d <= 100) & (lat[a:b] <= -20) & (lat[a:b] >= -40))[0]
        if len(w) == 0:
            continue
        # passage = contiguous run starting at w[0]
        run_end = w[0]
        while run_end + 1 < b - a and d[run_end + 1] <= 100:
            run_end += 1
        seg = np.arange(w[0], run_end + 1)
        i0 = seg[np.argmin(d[seg])]
        later = np.where((cid[a + i0:b] >= 0) & (cid[a + i0:b] < len(COASTS)))[0]
        if len(later) == 0:
            continue
        j = a + i0 + later[0]
        out.append(dict(drifter=int(didx[a]), start_t=int(t[a + i0]), start_lat=float(lat[a + i0]),
                        start_lon=float(lon[a + i0]), und_at_start=bool(und[a + i0]), und_frac=float(und[a + i0:j + 1].mean()),
                        coast=COASTS[cid[j]], arr_t=int(t[j]), last_t=int(t[b - 1]), travel_days=int((t[j] - t[a + i0]) // 86400)))
    json.dump(out, open(OUT, "w"), indent=1)
    return out


if __name__ == "__main__":
    o = build()
    print(len(o))
    for r in o:
        print(r["drifter"], str(np.datetime64(r["start_t"], "s"))[:10], round(r["start_lat"], 1), r["coast"], r["travel_days"], round(r["und_frac"], 2))
