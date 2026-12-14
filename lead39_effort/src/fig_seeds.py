"""Figure: profile likelihoods of N and B across drifter-bootstrap seeds (primary and +1% windage, repaired wind)."""
import glob, json, os
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import *
runs = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(RES, "seeds", "seed_*.json")))]
single = json.load(open(os.path.join(RES, "seeds", "single_run.json")))
col = {"N": "#f47230", "C": "#00b894", "B": "#257de0"}
fig, axs = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, var, title in zip(axs, ("primary", "wind1pct"), ("undrogued (primary)", "undrogued + 1% windage (repaired wind)")):
    for m in ("N", "B"):
        for r in runs:
            ll = np.array(r[var][f"ll_{m}"]); ax.plot(-BIN_CENTRES, ll - ll.max(), color=col[m], lw=0.6, alpha=0.15)
        ll = np.array(single[var][f"ll_{m}"])
        ax.plot(-BIN_CENTRES, ll - ll.max(), color=col[m], lw=2.2, label=f"{m} single run" + (" (stock x effort)" if m == "B" else " (naive)"))
    ax.axhline(-1.92, color="#666666", lw=1, ls=":")
    ax.set_title(f"{title}: {len(runs)} drifter-bootstrap seeds", fontsize=9)
    ax.set_xlabel("start latitude on 7th arc (deg S)"); ax.set_ylim(-14, 1); ax.grid(alpha=0.2)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
axs[0].set_ylabel("log-likelihood minus max"); axs[0].legend(frameon=False, fontsize=8, loc="lower left")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "seed_spread_profiles.png"), dpi=150)
print("wrote", os.path.join(FIG, "seed_spread_profiles.png"))
