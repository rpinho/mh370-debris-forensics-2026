"""Attack: direct-trajectory (non-Markov) estimate. Undrogued drifters passing near each arc bin; where do they ground
within 1394 days (the 2014-03..2017-12 window)? Groundings only (non-grounding deaths are censored)."""
import os, json
import numpy as np
import pandas as pd
import model, coasts as C, data, arc

fx, dr = data.build()
fx = fx.sort_values(["did", "t"])
g = C.build(); rc = g["region"].ravel(); coastal = g["coastal"].ravel()
last = fx.groupby("did").tail(1).set_index("did"); drm = dr.set_index("did")
out = {}
for (lo, hi), lab in zip(model.BINS, model.BIN_LABELS):
    lats = np.arange(lo, hi + 0.01, 0.25); lons = np.array([arc.arc_lon(x) for x in lats])
    m = (fx.und.values == 1) & (fx.lat.values >= lo) & (fx.lat.values < hi)
    sub = fx[m]
    al = np.interp(sub.lat.values, lats, lons)
    sub = sub[np.abs(sub.lon.values - al) <= 1.5]
    first = sub.groupby("did").head(1)
    cnt = {}
    for _, r in first.iterrows():
        e = last.loc[r.did]
        if drm.loc[r.did, "grounded"] and e.t - r.t <= 1394:
            c = int(C.cell_of(e.lat, e.lon)); j0, i0 = divmod(c, C.NX)
            reg = "OTH"
            for dj in (0, -1, 1):
                for di in (0, -1, 1):
                    k = (j0 + dj) * C.NX + i0 + di
                    if 0 <= k < len(rc) and coastal[k] and reg == "OTH" and rc[k] != "":
                        reg = rc[k]
            cnt[reg] = cnt.get(reg, 0) + 1
    out[lab] = dict(n_drifters=int(len(first)), groundings=cnt,
                    WA=cnt.get("WA", 0), west=sum(cnt.get(c, 0) for c in C.FIND),
                    north_absent=sum(cnt.get(c, 0) for c in ["SUM", "JAV", "SRL", "MDV", "SOM"]))
json.dump(out, open(os.path.join(model.ROOT, "results/direct_trajectories.json"), "w"), indent=1)
for k, v in out.items():
    print(k, v["n_drifters"], "WA", v["WA"], "west", v["west"], "N-absent", v["north_absent"], v["groundings"])
