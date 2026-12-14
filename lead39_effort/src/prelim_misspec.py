import json, numpy as np
from common import *
import base, effort, control_planted as CP
A = base.arrivals()
E = effort.to_steps(effort.effort_daily())
d = effort.DAYS; dd = (d - FLAPERON).astype(int)
alt = np.where(dd < 0, 0.1, 0.5 + 0.5 * np.exp(-np.maximum(dd, 0) / 30.0))
Ealt = effort.to_steps(np.tile(alt, (len(COASTS), 1)))
out = {}
for name, kw in {"truth_awareness_fast_decay_floor0.1": dict(E_truth=Ealt), "truth_tau60": dict(tau_truth=60.0),
                 "truth_tau365": dict(tau_truth=365.0)}.items():
    r = CP.planted(A, E, 30, nseed=100, **kw)
    out[name] = {m: {k: r[m][k] for k in ["median_abs_err", "mean_bias_deg_northward", "coverage_LR95"]} for m in ["B", "C", "N"]}
    print(name, out[name])
json.dump(out, open(RES + "/control3_planted_prelim_misspecified.json", "w"), indent=1)
