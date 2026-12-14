import json, numpy as np
from common import *
import base, effort, control_planted as CP
A = base.arrivals()
E = effort.to_steps(effort.effort_daily())
Es = {"B+6mo": effort.to_steps(effort.effort_daily(), 182), "B-6mo": effort.to_steps(effort.effort_daily(), -182)}
res = CP.planted(A, E, 30, nseed=200, E_shift=Es)
json.dump(res, open(RES + "/control3_planted_prelim_awareness_only_n30.json", "w"), indent=1)
for m in ["B", "C", "N", "B+6mo", "B-6mo"]:
    r = res[m]; print(m, {k: r[k] for k in ["median_abs_err", "mean_abs_err", "mean_bias_deg_northward", "coverage_LR95"]})
    print("   bias per bin", r["per_bin_mean_err_northward"])
print(res["dll_B_minus_C"], res["dll_B_minus_B+6mo"], res["dll_B_minus_B-6mo"])
