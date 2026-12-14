"""Figure: model arrival timing (median and 10th percentile of beaching date) vs start latitude, three coasts."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import *
import base
A = base.arrivals(); dates = step_dates()
cols = {"REU": "#257de0", "MDG": "#f47230", "MOZ": "#00b894"}
fig, ax = plt.subplots(figsize=(7, 4.2))
for c, col in cols.items():
    i = COASTS.index(c)
    cum = np.cumsum(A[:, i], 1) / A[:, i].sum(1, keepdims=True)
    med = np.array([dates[np.searchsorted(r, 0.5)] for r in cum])
    p10 = np.array([dates[np.searchsorted(r, 0.1)] for r in cum])
    ax.plot(-BIN_CENTRES, med.astype("datetime64[D]").astype(float), color=col, lw=2, label=f"{c} median")
    ax.plot(-BIN_CENTRES, p10.astype("datetime64[D]").astype(float), color=col, lw=2, ls="--", label=f"{c} 10th pct")
ax.axhline(FLAPERON.astype(float), color="#666666", lw=1); ax.text(39.5, FLAPERON.astype(float) + 15, "flaperon find 2015-07-29", ha="right", color="#191919", fontsize=8)
yt = np.array(["2014-07-01", "2015-01-01", "2015-07-01", "2016-01-01", "2016-07-01", "2017-01-01"], dtype="datetime64[D]")
ax.set_yticks(yt.astype(float)); ax.set_yticklabels([str(y)[:7] for y in yt])
ax.set_xlabel("start latitude on 7th arc (deg S)"); ax.set_ylabel("model beaching date")
ax.set_title("Markov model (undrogued GDP, 1 deg, 5 d): arrival timing vs start latitude", fontsize=10)
ax.grid(alpha=0.2); ax.legend(fontsize=7, ncol=3, frameon=False)
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(FIG + "/arrival_timing_vs_latitude.png", dpi=150)
