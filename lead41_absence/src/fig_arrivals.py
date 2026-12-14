"""Figures: arrival fraction by start bin and coast; time profiles for WA and the find coasts."""
import os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import model, coasts as C, arrivals

R = arrivals.load()
a = R["main"]; boot = R["boot"]
lat = np.array([(lo + hi) / 2 for lo, hi in model.BINS])
fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
for c in C.FIND + C.ABS_PRIMARY:
    k = C.REGIONS.index(c)
    y = a[:, :, k].sum(1); yb = boot[:, :, :, k].sum(2)
    lo, hi = np.percentile(yb, [5, 95], axis=0)
    axx = ax[0] if c in C.FIND else ax[1]
    l, = axx.semilogy(lat, y, "o-", label=c)
    axx.fill_between(lat, np.maximum(lo, 1e-6), np.maximum(hi, 1e-6), color=l.get_color(), alpha=0.15)
for axx, t in zip(ax, ["find coasts", "absent coasts (primary)"]):
    axx.set_xlabel("start latitude on 7th arc (bin centre)"); axx.set_ylabel("fraction beached 2014-03..2017-12")
    axx.set_title(t + " (undrogued GDP chain; 90% drifter bootstrap)"); axx.legend(fontsize=8, ncol=2)
plt.tight_layout(); plt.savefig(os.path.join(model.ROOT, "figures/arrival_fractions.png"), dpi=130)

fig, ax = plt.subplots(1, 2, figsize=(12, 4.5), sharex=True)
d = np.array(model.STEP_DAYS, dtype="datetime64[D]")
W = [C.REGIONS.index(c) for c in C.FIND]
for k, l in enumerate(model.BIN_LABELS):
    ax[0].plot(d, a[k, :, C.REGIONS.index("WA")].cumsum(), label=l)
    ax[1].plot(d, a[k][:, W].sum(1).cumsum(), label=l)
ax[0].set_title("cumulative beached on WA"); ax[1].set_title("cumulative beached on find coasts")
ax[1].axvline(np.datetime64("2015-07-29"), color="k", ls=":")
ax[0].legend(fontsize=7, ncol=2)
plt.tight_layout(); plt.savefig(os.path.join(model.ROOT, "figures/arrival_time_profiles.png"), dpi=130)
print("ok")
