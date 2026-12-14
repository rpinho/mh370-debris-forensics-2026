"""Post-outcome checks (labelled POSTHOC in FREEZE_AMENDMENTS): attack the primary result."""
import json, os
import numpy as np, pandas as pd
from common import *
import base, effort, covariates, finds, fit, likelihood as L

media = covariates.media(); trips = covariates.trips()
E = effort.to_steps(effort.effort_daily(media, trips))
A = base.arrivals()
df, ci, ki, _ = finds.load("primary")
raw = pd.read_csv(os.path.join(SHARED, "debris_finds.csv")).set_index("item_id")
out = {}

def prof(A_, E_, c, k, tau=L.TAU):
    p = fit.profile(fit.models(A_, E_, tau=tau), c, k)
    return {m: dict(best=p[m]["best_lat"], lr95=p[m]["lr95_lat"], maxll=round(p[m]["max_ll"], 2)) for m in ("N", "C", "B")}

# 1. drop items found by Gibson himself, and use effort without trips (removes the find->effort circularity)
keep = ~df["item"].map(lambda i: raw.loc[i, "finder_type"] == "Gibson").values
E_nt = effort.to_steps(effort.effort_daily(media, []))
out["no_gibson_items_no_trips"] = dict(n=int(keep.sum()), fit=prof(A, E_nt, ci[keep], ki[keep]))
out["no_gibson_items_frozen_effort"] = dict(n=int(keep.sum()), fit=prof(A, E, ci[keep], ki[keep]))
# 2. year-long 'network' rows capped: only trips <= 60 days (any searcher)
tr60 = [t for t in trips if t[2] is None or (np.datetime64(t[2]) - np.datetime64(t[1])).astype(int) <= 60]
out["trips_le60d_any_searcher"] = prof(A, effort.to_steps(effort.effort_daily(media, tr60)), ci, ki)
# 3. leave-one-find-out on B and N
lofo = []
for i in range(len(df)):
    m = np.arange(len(df)) != i
    p = fit.profile(fit.models(A, E), ci[m], ki[m])
    lofo.append(dict(item=df["item"].iloc[i], B=p["B"]["best_lat"], N=p["N"]["best_lat"]))
out["leave_one_find_out"] = lofo
# 4. Kosi Bay (D20) to ZAF instead of MOZ
c2 = ci.copy(); c2[df["item"].values == "D20"] = COASTS.index("ZAF")
out["D20_as_ZAF"] = prof(A, E, c2, ki)
# 5. windage grid (B and N) to show the speed-latitude degeneracy
out["windage_grid"] = {}
for w in (0.0, 0.0025, 0.005, 0.01):
    out["windage_grid"][str(w)] = prof(base.arrivals(windage=w), E, ci, ki)
# 6. tau grid
out["tau_grid"] = {str(t): prof(A, E, ci, ki, tau=t) for t in (30.0, 60.0, 120.0, 180.0, 365.0, 730.0)}
json.dump(out, open(os.path.join(RES, "posthoc.json"), "w"), indent=1, default=float)
print(json.dumps({k: v for k, v in out.items() if k != "leave_one_find_out"}, indent=0)[:6000])
lb = np.array([r["B"] for r in lofo]); ln = np.array([r["N"] for r in lofo])
print("LOFO B range", lb.min(), lb.max(), "N range", ln.min(), ln.max(), "D range", (lb - ln).min(), (lb - ln).max())
print([ (r["item"], r["B"]) for r in lofo if r["B"] != -20.5])
