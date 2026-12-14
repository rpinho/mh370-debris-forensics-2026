import os, json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import model

d = json.load(open(os.path.join(model.ROOT, "results/analysis.json")))
lat = np.array([(lo + hi) / 2 for lo, hi in model.BINS])
fig, ax = plt.subplots(figsize=(8, 4.8))
for k, lab in [("main|none", "no detection model (p=1)"), ("main|median", "detection prior medians"),
               ("main|marginal", "detection marginalised (headline)"), ("main|none|full_multinomial", "full multinomial, p=1"),
               ("y2014_2017|marginal", "2014-17 drifters only, marginal"), ("landfrac|marginal", "land-fraction beaching, marginal")]:
    ax.semilogy(lat, d["likelihood"][k]["ratio_to_best"], "o-", label=lab)
ax.axhline(1 / 20, color="r", ls="--", label="exclusion threshold 1/20")
ax.set_ylim(1e-3, 1.5); ax.set_xlabel("start latitude bin centre (7th arc)"); ax.set_ylabel("likelihood / best bin")
ax.set_title("Absence of finds on WA/Sumatra/Java/Sri Lanka/Maldives/Somalia, n = 21 western finds")
ax.legend(fontsize=7); plt.tight_layout()
plt.savefig(os.path.join(model.ROOT, "figures/likelihood_ratio_by_bin.png"), dpi=130)
print("ok")
