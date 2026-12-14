"""Figures: profile log-likelihood by model; effort series with find dates."""
import json, os
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import *
m = json.load(open(os.path.join(RES, "main.json")))
col = {"N": "#f47230", "C": "#00b894", "B": "#257de0"}
lab = {"N": "N naive (find date = arrival)", "C": "C beach stock, constant effort", "B": "B stock x effort (primary)"}
fig, ax = plt.subplots(figsize=(7, 4))
for k in ("N", "C", "B"):
    ll = np.array(m["primary_joint"][k]["ll"]); ax.plot(-BIN_CENTRES, ll - ll.max(), color=col[k], lw=2, marker="o", ms=4, label=lab[k])
ax.axhline(-1.92, color="#666666", lw=1, ls=":"); ax.text(39.8, -1.6, "95% LR cut", ha="right", fontsize=8, color="#191919")
ax.set_ylim(-14, 1); ax.set_xlabel("start latitude on 7th arc (deg S)"); ax.set_ylabel("log-likelihood minus max")
ax.set_title(f"Profile likelihood, {len(m['finds_primary'])} finds (joint coast+date)", fontsize=10)
ax.legend(frameon=False, fontsize=8, loc="lower left"); ax.grid(alpha=0.2)
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "profile_likelihood.png"), dpi=150)

E = np.load(os.path.join(CACHE, "E_primary.npy")); d = step_dates()
show = ["REU", "MUS", "MDG", "MOZ", "ZAF"]
fig, axs = plt.subplots(len(show), 1, figsize=(7, 6.5), sharex=True)
for ax, c in zip(axs, show):
    i = COASTS.index(c)
    ax.fill_between(d.astype("datetime64[D]").astype("O"), E[i], color="#257de0", alpha=0.35, lw=0)
    for f in m["finds_primary"]:
        if f["coast"] == c:
            ax.axvline(np.datetime64(f["date"]).astype("O"), color="#191919", lw=1)
    ax.set_ylabel(c, rotation=0, ha="right", va="center"); ax.set_ylim(0, 6.5)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
axs[0].set_title("Frozen effort E_c(t) (shaded) and primary find dates (black lines)", fontsize=10)
import matplotlib.dates as mdates; axs[-1].xaxis.set_major_locator(mdates.YearLocator()); axs[-1].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
axs[-1].set_xlim(np.datetime64("2014-03-01").astype("O"), np.datetime64("2019-01-01").astype("O"))
fig.tight_layout(); fig.savefig(os.path.join(FIG, "effort_and_finds.png"), dpi=150)
