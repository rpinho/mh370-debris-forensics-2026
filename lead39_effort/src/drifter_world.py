"""Amendment A5 (post-outcome, 2026-12-14), referee R1 finding 7: does the chain's held-out-drifter bias (control ii)
leak into the headline shift D = B - N?

Held-out GDP drifters of control (ii) (89 that pass the arc at 20-40S and later reach a frozen coast) are turned into
pseudo-finds with a known start latitude: each drifter's real arrival (coast c, step a = travel_days // 5, counted from
its own start) is delayed by beach residence and thinned by a synthetic effort, i.e. its find step k >= a is drawn with
probability proportional to exp(-(k - a) 5 d / 180 d) * E_c(k), which is exactly the generative model B assumes.
E is indexed by steps since release, so a drifter's "calendar" is the debris calendar (release 2014-03-08).
Each drifter is fitted with its own leave-one-drifter-out chain started on its own start date (as control ii), with
N, C and B (B uses the same E). Log-likelihoods are pooled by 4-degree true-start band (as control 2b); per band we
record the best N, C, B latitude and D = B - N. 200 thinning draws (rng 39 + 90).
Reference ("chain world"): the same drifters and chains, but the pseudo-find (coast and step) is drawn from the chain's
own model B at the drifter's true bin, so the chain is correct by construction. D_drifter - D_chain is the part of D
that comes from the chain's mismatch with real drifters.
Synthetic efforts: "shipped" (the real covariates) and "awareness" (frozen awareness step only, no media or trips).
"""
import json, os
import numpy as np
from common import *
import transitions, chain, effort, covariates as CV, likelihood as L, control_gdp, gdp_testset

NDRAW = 200
NBIN = len(BIN_CENTRES)
NCF = len(COASTS)


def per_drifter_models():
    ts = json.load(open(gdp_testset.OUT)) if os.path.exists(gdp_testset.OUT) else gdp_testset.build()
    pairs = transitions.build_pairs(); V = chain.start_vectors()
    rows = []
    for r in ts:
        Ms = transitions.matrices(pairs, mode="und", exclude_drifter=r["drifter"])
        A = chain.run(Ms, V, start_date=np.datetime64(r["start_t"], "s").astype("datetime64[D]"))
        rows.append(dict(tb=control_gdp.true_bin(r["start_lat"]), c=COASTS.index(r["coast"]),
                         a=min(r["travel_days"] // STEP_DAYS, NSTEP - 1), S=L.intensity(A, "C"), a_arr=L.intensity(A, "N")))
    return rows


def run(rows, E, rng):
    r_ = np.exp(-STEP_DAYS / L.TAU)
    K = NSTEP
    models = []
    for d in rows:
        PN = L.normalise(d["a_arr"]); PC = L.normalise(d["S"]); PB = L.normalise(d["S"] * E[None])
        truthB = L.normalise(d["S"] * E[None], eps=0.0)
        models.append((PN, PC, PB, truthB))
    bands = np.array([d["tb"] // 4 for d in rows])
    res = {w: {m: np.zeros((NDRAW, 5)) for m in ("N", "C", "B")} for w in ("drifter", "chain")}
    for it in range(NDRAW):
        ll = {w: {m: np.zeros((5, NBIN)) for m in ("N", "C", "B")} for w in ("drifter", "chain")}
        for d, (PN, PC, PB, truthB), g in zip(rows, models, bands):
            # drifter world: real arrival, residence + effort thinning
            k = np.arange(d["a"], K); w = r_ ** (k - d["a"]) * E[d["c"], k]
            kf = rng.choice(k, p=w / w.sum()); cf = d["c"]
            # chain world: (coast, step) drawn from the chain's own B at the true bin
            cc, kc = L.sample_finds(truthB, d["tb"], 1, rng)
            for wname, c_, k_ in (("drifter", cf, kf), ("chain", cc[0], kc[0])):
                for m, P in (("N", PN), ("C", PC), ("B", PB)):
                    ll[wname][m][g] += np.log(P[:, c_, k_])
        for wname in ll:
            for m in ll[wname]:
                res[wname][m][it] = BIN_CENTRES[ll[wname][m].argmax(1)]
    return res


def main():
    rows = per_drifter_models()
    bands = np.array([d["tb"] // 4 for d in rows])
    tb = np.array([d["tb"] for d in rows])
    Es = {"shipped": effort.to_steps(effort.effort_daily(CV.media(), CV.trips())),
          "awareness": effort.to_steps(effort.effort_daily([], []))}
    # N on raw arrivals, pooled by band (= control 2b, untruncated joint form)
    raw = np.zeros((5, NBIN))
    for d, g in zip(rows, bands):
        raw[g] += np.log(L.normalise(d["a_arr"])[:, d["c"], d["a"]])
    out = dict(definition=__doc__, ndraw=NDRAW,
               bands=[dict(band=f"{20 + 4 * g}-{24 + 4 * g}S", n=int((bands == g).sum()), true_mean_lat=float(-(20.5 + tb[bands == g].mean())),
                           N_on_raw_arrivals=float(BIN_CENTRES[raw[g].argmax()])) for g in range(5)])
    rng = np.random.default_rng(39 + 90)
    for ename, E in Es.items():
        res = run(rows, E, rng)
        o = {}
        for w in res:
            D = res[w]["B"] - res[w]["N"]
            o[w] = dict(N_median=np.median(res[w]["N"], 0).tolist(), C_median=np.median(res[w]["C"], 0).tolist(),
                        B_median=np.median(res[w]["B"], 0).tolist(), D_median=np.median(D, 0).tolist(),
                        D_q05=np.percentile(D, 5, 0).tolist(), D_q95=np.percentile(D, 95, 0).tolist(),
                        D_mean_over_bands_median=float(np.median(D.mean(1))),
                        N_err_northward_median=(np.median(res[w]["N"], 0) - np.array([b["true_mean_lat"] for b in out["bands"]])).tolist(),
                        B_err_northward_median=(np.median(res[w]["B"], 0) - np.array([b["true_mean_lat"] for b in out["bands"]])).tolist())
        dd = (res["drifter"]["B"] - res["drifter"]["N"]) - (res["chain"]["B"] - res["chain"]["N"])
        o["D_drifter_minus_D_chain_median"] = np.median(dd, 0).tolist()
        o["D_drifter_minus_D_chain_mean_over_bands_median"] = float(np.median(dd.mean(1)))
        out[f"effort_{ename}"] = o
        print(f"\n## synthetic effort = {ename}")
        print("| band | n | true mean | N raw arrivals | drifter world N / B / D (5-95%) | chain world N / B / D (5-95%) |")
        print("|---|---|---|---|---|---|")
        for g, b in enumerate(out["bands"]):
            x, y = o["drifter"], o["chain"]
            print(f"| {b['band']} | {b['n']} | {-b['true_mean_lat']:.1f}S | {-b['N_on_raw_arrivals']:.1f}S | "
                  f"{-x['N_median'][g]:.1f}S / {-x['B_median'][g]:.1f}S / {x['D_median'][g]:+.0f} ({x['D_q05'][g]:+.0f},{x['D_q95'][g]:+.0f}) | "
                  f"{-y['N_median'][g]:.1f}S / {-y['B_median'][g]:.1f}S / {y['D_median'][g]:+.0f} ({y['D_q05'][g]:+.0f},{y['D_q95'][g]:+.0f}) |")
        print("mean-over-bands D: drifter", o["drifter"]["D_mean_over_bands_median"], "chain", o["chain"]["D_mean_over_bands_median"],
              "difference", o["D_drifter_minus_D_chain_mean_over_bands_median"])
    json.dump(out, open(os.path.join(RES, "drifter_world.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
