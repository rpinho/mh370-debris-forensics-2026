"""Compute and cache all arrival arrays a[L, step, region] used downstream (no target data involved)."""
import os, json, time
import numpy as np
import model, markov as M, coasts as C

OUT = os.path.join(model.ROOT, "results/arrivals.npz")
NBOOT = 50


def main():
    t0 = time.time()
    g, pr = model.setup(1)
    res = {}
    res["main"], info = model.arrivals(pr)
    hz = {r: dict(G=float(info["G"][k]), S=float(info["S"][k]), b=float(info["bc"][k])) for k, r in enumerate(C.REGIONS)}
    res["landfrac"], _ = model.arrivals(pr, hazard="landfrac")
    # 2014-2017 drifters only (weather-specific years)
    res["y2014_2017"], _ = model.arrivals(pr, year_ok=lambda y: (y >= 2014) & (y <= 2017))
    # random drifter halves (planted control)
    rng = np.random.default_rng(41)
    half = rng.random(pr["ndrift"]) < 0.5
    res["halfA"], _ = model.arrivals(pr, w=half.astype(float))
    res["halfB"], _ = model.arrivals(pr, w=(~half).astype(float))
    # null transport: destinations shuffled (independently for A and B)
    res["shufA"], _ = model.arrivals(pr, w=half.astype(float), shuffle_rng=np.random.default_rng(1))
    res["shufB"], _ = model.arrivals(pr, w=(~half).astype(float), shuffle_rng=np.random.default_rng(2))
    # even/odd years (transport holdout)
    res["even"], _ = model.arrivals(pr, year_ok=lambda y: y % 2 == 0)
    # bootstrap over drifters
    rngb = np.random.default_rng(2024)
    boots = []
    for bI in range(NBOOT):
        w = rngb.multinomial(pr["ndrift"], np.ones(pr["ndrift"]) / pr["ndrift"]).astype(float)
        boots.append(model.arrivals(pr, w=w)[0])
    res["boot"] = np.array(boots)
    # drogued sensitivity
    g, prd = model.setup(0)
    res["drogued"] = model.arrivals_mixed(prd, pr)
    np.savez_compressed(OUT, **res)
    meta = dict(hazard_undrogued=hz, n_transitions=int(len(pr["tr_i"])), n_groundings=int(len(pr["g_d"])),
                n_transitions_drogued=int(len(prd["tr_i"])), n_groundings_drogued=int(len(prd["g_d"])),
                ndrift=int(pr["ndrift"]), nboot=NBOOT, seconds=round(time.time() - t0, 1))
    json.dump(meta, open(os.path.join(model.ROOT, "results/arrivals_meta.json"), "w"), indent=1)
    print(json.dumps(meta)[:2000])


def load():
    z = np.load(OUT)
    return {k: z[k] for k in z.files}


if __name__ == "__main__":
    main()
