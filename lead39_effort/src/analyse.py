"""Main analysis on the real finds (run after FREEZE + controls)."""
import json, os
import numpy as np
from common import *
import base, effort, covariates, finds, fit, likelihood as L, control_planted as CP

out = {}
media = covariates.media(); trips = covariates.trips()
Ed = effort.effort_daily(media, trips)
E = effort.to_steps(Ed)
Esh = {"B+6mo": effort.to_steps(Ed, 182), "B-6mo": effort.to_steps(Ed, -182)}
np.save(os.path.join(CACHE, "E_primary.npy"), E)
A = base.arrivals()
df, ci, ki, dropped = finds.load("primary")
n = len(df)
out["finds_primary"] = df.to_dict("records"); out["dropped"] = dropped

# --- planted recovery with real effort and real n (control 3 + 4 on planted data)
out["control3_planted_real_effort"] = CP.planted(A, E, n, nseed=200, E_shift=Esh)
out["control3_planted_real_effort_time_only"] = CP.planted(A, E, n, nseed=200, joint=False)

# --- primary fits
P = fit.models(A, E, extra=Esh)
out["primary_joint"] = fit.profile(P, ci, ki)
out["primary_joint_bootstrap"] = fit.bootstrap({k: P[k] for k in ("N", "C", "B")}, ci, ki)
Pt = fit.models(A, E, joint=False, extra=Esh)
out["time_only"] = fit.profile(Pt, ci, ki)
out["time_only_bootstrap"] = fit.bootstrap({k: Pt[k] for k in ("N", "C", "B")}, ci, ki)

# --- control 1: effort term
pj = out["primary_joint"]
bestC = int(np.argmax(pj["C"]["ll"]))
nullBC = fit.parametric_null_BC(A, E, n, bestC, nsim=500)
real_dBC = pj["B"]["max_ll"] - pj["C"]["max_ll"]
out["control1_effort_vs_constant"] = dict(real_dll_BC=real_dBC, null_p95=float(np.percentile(nullBC, 95)),
                                          null_median=float(np.median(nullBC)), p=float((nullBC >= real_dBC).mean()))
out["control1_shuffle_across_coasts"] = fit.shuffle_across_coasts(P, ci, ki)
out["control4_wrong_effort_real"] = {k: pj["B"]["max_ll"] - pj[k]["max_ll"] for k in Esh}

# --- naive variant N2: first find per coast only
first = df.sort_values("k").groupby("coast").head(1)
c1 = np.array([COASTS.index(c) for c in first["coast"]]); k1 = first["k"].values
out["naive_first_find_per_coast"] = fit.profile({"N": P["N"], "B": P["B"]}, c1, k1)

# --- sensitivities (pre-specified)
sens = {}
for tau in (60.0, 365.0):
    sens[f"tau{int(tau)}"] = fit.profile(fit.models(A, E, tau=tau), ci, ki)
for name, kw in {"beta0.05": dict(beta=0.05), "beta0.5": dict(beta=0.5), "drogued": dict(mode="drog"),
                 "annual_matrix": dict(seasonal=False), "windage+1pct": dict(windage=0.01)}.items():
    sens[name] = fit.profile(fit.models(base.arrivals(**kw), E), ci, ki)
sens["no_media"] = fit.profile(fit.models(A, effort.to_steps(effort.effort_daily(media, trips, use_media=False))), ci, ki)
for tier in ("top_tier", "confirmed_almost_certain", "with_unknown"):
    d2, c2, k2, _ = finds.load(tier)
    sens[f"finds_{tier}"] = fit.profile(P, c2, k2)
# post-hoc (labelled): trip rows restricted to Gibson trips <= 60 days; no trips at all
sens["POSTHOC_trips_gibson_short"] = fit.profile(fit.models(A, effort.to_steps(effort.effort_daily(media, covariates.trips("gibson_short")))), ci, ki)
sens["POSTHOC_no_trips"] = fit.profile(fit.models(A, effort.to_steps(effort.effort_daily(media, []))), ci, ki)
out["sensitivities"] = {k: {m: dict(best_lat=v[m]["best_lat"], lr95_lat=v[m]["lr95_lat"], max_ll=v[m]["max_ll"]) for m in v} for k, v in sens.items()}

json.dump(out, open(os.path.join(RES, "main.json"), "w"), indent=1, default=float)

# ---- print summary
print("n finds", n)
for m in ("N", "C", "B", "B+6mo", "B-6mo"):
    print(m, "best", pj[m]["best_lat"], "LR95", pj[m]["lr95_lat"], "maxll", round(pj[m]["max_ll"], 2))
print("bootstrap", json.dumps(out["primary_joint_bootstrap"]))
print("time-only", {m: (out["time_only"][m]["best_lat"], out["time_only"][m]["lr95_lat"]) for m in ("N", "C", "B")})
print("time-only boot", json.dumps(out["time_only_bootstrap"]))
print("control1", out["control1_effort_vs_constant"], out["control1_shuffle_across_coasts"])
print("control4", out["control4_wrong_effort_real"])
pl = out["control3_planted_real_effort"]
print("planted", {m: {k: pl[m][k] for k in ("median_abs_err", "mean_bias_deg_northward", "coverage_LR95")} for m in ("B", "C", "N", "B+6mo", "B-6mo")})
plt_ = out["control3_planted_real_effort_time_only"]
print("planted time-only", {m: {k: plt_[m][k] for k in ("median_abs_err", "mean_bias_deg_northward", "coverage_LR95")} for m in ("B", "C", "N")})
print("first-find", {m: (out["naive_first_find_per_coast"][m]["best_lat"], out["naive_first_find_per_coast"][m]["lr95_lat"]) for m in ("N", "B")})
for k, v in out["sensitivities"].items():
    print(k, {m: (v[m]["best_lat"], v[m]["lr95_lat"]) for m in ("N", "C", "B")})
