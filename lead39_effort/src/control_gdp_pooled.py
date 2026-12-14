"""Supplementary control 2b (amendment A2, pre-outcome): pool held-out GDP drifters by true start band (4 deg) and ask
whether the pooled likelihood peaks inside the band. Each drifter keeps its own start date."""
import json, os
import numpy as np
from common import *
z = json.load(open(os.path.join(RES, "control2_gdp_und.json")))["rows"]
out = {}
for key in ("ll_joint", "ll_time", "ll_joint_trunc", "ll_time_trunc"):
    LL = np.array([r[key] for r in z]); tb = np.array([r["true_bin"] for r in z])
    rows = []
    for g in range(5):
        m = (tb // 4) == g
        s = LL[m].sum(0); est = int(s.argmax())
        lr = np.where(s >= s.max() - 1.92)[0]
        rows.append(dict(band=f"{20+4*g}-{24+4*g}S", n=int(m.sum()), true_mean_lat=float(-(20.5 + tb[m].mean())),
                         est_lat=float(BIN_CENTRES[est]), lr95=[float(BIN_CENTRES[lr.min()]), float(BIN_CENTRES[lr.max()])],
                         est_in_band=bool(est // 4 == g)))
    out[key] = rows
json.dump(out, open(os.path.join(RES, "control2b_gdp_pooled.json"), "w"), indent=1)
for k, v in out.items():
    print(k)
    for r in v: print("  ", r)
